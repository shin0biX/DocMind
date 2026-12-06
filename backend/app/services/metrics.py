"""Process-local operational metrics in Prometheus text format.

Deliberately dependency free: a counter dict and a fixed histogram bucket set
are enough for the questions an operator actually asks (is it failing, how slow,
is the queue growing, is ingest progressing). Labels are kept low-cardinality —
route *templates*, never raw paths or user ids — so the endpoint cannot be used
to inflate memory.

The endpoint is per process. With more than one API or worker replica, scrape
each one (Prometheus does this by default) instead of assuming a global view.
"""

from __future__ import annotations

import math
import threading
import time

_BUCKETS = (0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0)

_lock = threading.Lock()
_counters: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {}
_gauges: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {}
_histograms: dict[tuple[str, tuple[tuple[str, str], ...]], list] = {}
_in_flight = 0


def _key(name: str, labels: dict[str, str]) -> tuple[str, tuple[tuple[str, str], ...]]:
    return name, tuple(sorted((str(k), str(v)) for k, v in labels.items()))


def inc(name: str, amount: float = 1.0, **labels: str) -> None:
    key = _key(name, labels)
    with _lock:
        _counters[key] = _counters.get(key, 0.0) + amount


def gauge(name: str, value: float, **labels: str) -> None:
    with _lock:
        _gauges[_key(name, labels)] = float(value)


def observe(name: str, value: float, **labels: str) -> None:
    """Record one observation in a histogram with the shared bucket set."""
    key = _key(name, labels)
    with _lock:
        entry = _histograms.get(key)
        if entry is None:
            entry = [[0] * len(_BUCKETS), 0.0, 0]
            _histograms[key] = entry
        if math.isfinite(value):
            for index, bound in enumerate(_BUCKETS):
                if value <= bound:
                    entry[0][index] += 1
            entry[1] += value
            entry[2] += 1


def inflight(delta: int) -> None:
    global _in_flight
    with _lock:
        _in_flight = max(0, _in_flight + delta)


def reset() -> None:
    """Test helper: drop every series."""
    global _in_flight
    with _lock:
        _counters.clear()
        _gauges.clear()
        _histograms.clear()
        _in_flight = 0


def _fmt_labels(labels: tuple[tuple[str, str], ...], extra: str = "") -> str:
    parts = [f'{k}="{v.replace(chr(92), chr(92) * 2).replace(chr(34), chr(92) + chr(34))}"' for k, v in labels]
    if extra:
        parts.append(extra)
    return "{" + ",".join(parts) + "}" if parts else ""


def render(extra_lines: list[str] | None = None) -> str:
    lines: list[str] = []
    with _lock:
        counters = dict(_counters)
        gauges = dict(_gauges)
        histograms: dict[tuple[str, tuple[tuple[str, str], ...]], tuple[list[int], float, int]] = {}
        for hist_key, hist_value in _histograms.items():
            buckets, total, count = hist_value
            histograms[hist_key] = (list(buckets), total, count)
        current_in_flight = _in_flight

    for (name, labels), value in sorted(counters.items()):
        lines.append(f"{name}{_fmt_labels(labels)} {value:g}")
    for (name, labels), value in sorted(gauges.items()):
        lines.append(f"{name}{_fmt_labels(labels)} {value:g}")
    lines.append(f"recto_http_requests_in_flight {current_in_flight}")
    for (name, labels), (buckets, total, count) in sorted(histograms.items()):
        cumulative = 0
        for bound, bucket in zip(_BUCKETS, buckets, strict=True):
            cumulative += bucket
            lines.append(f"{name}_bucket{_fmt_labels(labels, f'le=\"{bound:g}\"')} {cumulative}")
        lines.append(f"{name}_bucket{_fmt_labels(labels, 'le=\"+Inf\"')} {count}")
        lines.append(f"{name}_count{_fmt_labels(labels)} {count}")
        lines.append(f"{name}_sum{_fmt_labels(labels)} {total:g}")
    if extra_lines:
        lines.extend(extra_lines)
    return "\n".join(lines) + "\n"


def timed(name: str, started: float, **labels: str) -> float:
    """Convenience for the common `observe(name, monotonic() - started)` pattern."""
    elapsed = time.monotonic() - started
    observe(name, elapsed, **labels)
    return elapsed
