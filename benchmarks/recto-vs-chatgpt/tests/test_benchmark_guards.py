"""Regression tests for the benchmark fail-loud guards.

Commit ``b1c9059`` added two guards after a real incident (see
``docs/m12-6-validation.md`` §9 and ``DECISIONS.md``): ``grade_m12.py``
must refuse a file-like ``--out`` instead of creating a directory named
``*.json``/``*.md``, and ``acceptance_report.py`` must refuse to report
"not measured" for a run that was never graded instead of silently
reading a missing ``analysis/failure_matrix.json`` as ``{}``.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
PY = sys.executable


def _run_grade(out: Path) -> subprocess.CompletedProcess[str]:
    answers = SCRIPTS.parent / "results" / "ablation-m12-6" / "flash-flash" / "answers.json"
    return subprocess.run(
        [PY, str(SCRIPTS / "grade_m12.py"), "--answers", str(answers), "--out", str(out)],
        check=False, capture_output=True, text=True, timeout=120,
    )


def test_grade_refuses_file_like_out(tmp_path: Path) -> None:
    bad = tmp_path / "graded.json"
    result = _run_grade(bad)
    assert result.returncode != 0
    assert "looks like a file" in (result.stdout + result.stderr)
    assert not bad.exists()


def test_grade_accepts_directory_out(tmp_path: Path) -> None:
    out = tmp_path / "analysis"
    result = _run_grade(out)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (out / "failure_matrix.json").exists()
    assert (out / "failure_matrix.md").exists()


def test_acceptance_refuses_ungraded_run(tmp_path: Path) -> None:
    run = tmp_path / "run"
    run.mkdir()
    (run / "answers.json").write_text(json.dumps({"shared_conversation": {"questions": []}}))
    result = subprocess.run(
        [PY, str(SCRIPTS / "acceptance_report.py"), "--run", str(run),
         "--out", str(tmp_path / "acc.md")],
        check=False, capture_output=True, text=True, timeout=120,
    )
    assert result.returncode != 0
    assert "failure matrix not found" in (result.stdout + result.stderr)
    assert not (tmp_path / "acc.md").exists()


def test_acceptance_accepts_graded_run(tmp_path: Path) -> None:
    run = SCRIPTS.parent / "results" / "ablation-m12-6" / "flash-flash"
    out = tmp_path / "acc.md"
    result = subprocess.run(
        [PY, str(SCRIPTS / "acceptance_report.py"), "--run", str(run), "--out", str(out)],
        check=False, capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    text = out.read_text()
    assert "Factual accuracy" in text
    assert "37.5%" in text


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
