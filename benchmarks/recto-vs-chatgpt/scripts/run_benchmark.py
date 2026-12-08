#!/usr/bin/env python
"""M12 benchmark execution harness (recovered and made reproducible).

Drives the real HTTP API of a running Recto deployment through the frozen M12
protocol: the same ten documents, the same 35 questions in the same order, the
same appended protocol note, one shared conversation and one fresh conversation
per question. It writes results in the shape ``grade_m12.py`` grades, so the
execution step never touches the answer key.

    From the repository root, with the stack running:
        PYTHONPATH=backend .venv/bin/python benchmarks/recto-vs-chatgpt/scripts/run_benchmark.py \
            --base http://127.0.0.1:8000 --arm both --tag m12-5

    Bounded experiment for an ablation (first 12 questions, no shared arm):
        ... run_benchmark.py --arm fresh --limit 12 --chat-model deepseek-v4.1-flash \
            --tag ablation-deepseek-flash --max-tokens 60000

The corpus hashes are verified against the frozen ``corpus_manifest.json``
before anything is uploaded; a mismatch aborts the run. Nothing under
``private/`` is read here — grading is a separate step.

Flags:
  --arm shared|fresh|both   which arms to execute (default both)
  --limit N                 first N questions only (subsets are labelled in the manifest)
  --ids Q01,Q04             explicit question ids
  --chat-model / --fast-model
                            per-run model settings for the isolated account
  --max-tokens N            hard spending cap: stop before the next question once
                            reported usage exceeds N tokens (default 250000)
  --timeout S               per-question stream timeout (default 420)
  --out DIR                 output directory (default results/recovery/<stamp>-<tag>)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
MANIFEST = ROOT / "corpus_manifest.json"
QUESTIONS = ROOT / "questions.json"
PROTOCOL = (
    "Note: Benchmark protocol: answer independently using only the supplied documents "
    "without relying on previous answers in this conversation or any outside knowledge, "
    "cite the document and page, slide, sheet, or clause with an exact supporting quote "
    "for every claim, show calculations where requested, explain any conflicting "
    "versions while stating which governs, and explicitly say if the documents do not "
    "contain the answer."
)
PASSWORD = "m12-benchmark-password-123"
STAGE_ORDER = ["rewriting", "decomposing", "retrieving", "generating", "verifying"]


# --------------------------------------------------------------------------- utils
def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_frozen_dataset(corpus: Path, manifest_path: Path) -> dict:
    manifest = json.loads(manifest_path.read_text())
    rows = []
    ok = True
    for doc in manifest["documents"]:
        path = corpus / doc["filename"]
        actual_bytes = path.stat().st_size if path.exists() else None
        actual_hash = sha256_file(path) if path.exists() else None
        matched = actual_hash == doc["sha256"] and actual_bytes == doc["bytes"]
        ok = ok and matched
        rows.append(
            {
                "filename": doc["filename"],
                "expected_bytes": doc["bytes"],
                "actual_bytes": actual_bytes,
                "expected_sha256": doc["sha256"],
                "actual_sha256": actual_hash,
                "matched": matched,
            }
        )
    return {
        "all_verified": ok,
        "dataset_version": manifest.get("dataset_version"),
        "generation_seed": manifest.get("generation_seed"),
        "corpus_combined_sha256": manifest.get("combined_sha256"),
        "corpus_documents": rows,
    }


def git_identity() -> dict:
    def run(*args: str) -> str:
        try:
            return subprocess.run(
                args, cwd=ROOT.parents[1], capture_output=True, text=True, check=False
            ).stdout.strip()
        except OSError:
            return ""

    return {
        "commit_sha": run("git", "rev-parse", "HEAD"),
        "commit_short": run("git", "rev-parse", "--short", "HEAD"),
        "dirty_paths": run("git", "status", "--porcelain").splitlines()[:20],
    }


METRIC_COLUMNS = [
    "arm", "question_id", "category", "difficulty", "conversation_id",
    "answer_status", "fully_grounded", "abstained", "partial_answer",
    "has_unsupported_claims", "citations_count", "retrieved_chunks_count",
    "claims_supported", "claims_partial", "claims_unsupported", "claims_error",
    "claims_total", "total_wall_ms", "server_total_ms", "rewrite_ms",
    "decompose_ms", "retrieval_ms", "generation_ms", "verification_ms",
    "generation_prompt_tokens", "generation_completion_tokens",
    "generation_model", "generation_cost_usd", "generation_cost_status",
    "has_error", "timed_out", "errors",
]


def write_metrics(answers: dict, out_dir: Path) -> None:
    rows = []
    for arm in ("shared_conversation", "fresh_conversation"):
        for record in (answers.get(arm) or {}).get("questions") or []:
            if record.get("skipped"):
                continue
            statuses: dict[str, int] = {}
            for claim in record.get("claims") or []:
                status = str((claim or {}).get("status") or "unknown")
                statuses[status] = statuses.get(status, 0) + 1
            tokens = record.get("tokens") or {}
            cost = record.get("cost") or {}
            rows.append(
                {
                    "arm": arm,
                    "question_id": record.get("question_id"),
                    "category": record.get("category"),
                    "difficulty": record.get("difficulty"),
                    "conversation_id": record.get("conversation_id"),
                    "answer_status": record.get("answer_status"),
                    "fully_grounded": record.get("fully_grounded"),
                    "abstained": record.get("abstained"),
                    "partial_answer": record.get("partial_answer"),
                    "has_unsupported_claims": record.get("has_unsupported_claims"),
                    "citations_count": len(record.get("citations") or []),
                    "retrieved_chunks_count": record.get("retrieved_chunks_count"),
                    "claims_supported": statuses.get("supported", 0),
                    "claims_partial": statuses.get("partial", 0),
                    "claims_unsupported": statuses.get("unsupported", 0),
                    "claims_error": statuses.get("error", 0),
                    "claims_total": sum(statuses.values()),
                    "total_wall_ms": record.get("total_wall_ms"),
                    "server_total_ms": record.get("server_total_ms"),
                    "rewrite_ms": record.get("rewrite_ms"),
                    "decompose_ms": record.get("decompose_ms"),
                    "retrieval_ms": record.get("retrieval_ms"),
                    "generation_ms": record.get("generation_ms"),
                    "verification_ms": record.get("verification_ms"),
                    "generation_prompt_tokens": tokens.get("prompt_tokens"),
                    "generation_completion_tokens": tokens.get("completion_tokens"),
                    "generation_model": tokens.get("model"),
                    "generation_cost_usd": cost.get("generation_cost_usd"),
                    "generation_cost_status": (
                        "known_free_tier" if cost.get("generation_cost_usd") == 0 else "unknown"
                    ),
                    "has_error": record.get("has_error"),
                    "timed_out": record.get("timed_out"),
                    "errors": " | ".join(record.get("errors") or []),
                }
            )
    with (out_dir / "metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=METRIC_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def parse_sse(text: str) -> list[tuple[str, dict]]:
    events: list[tuple[str, dict]] = []
    for block in re.split(r"\r?\n\r?\n", text):
        name = "message"
        data_lines = []
        for line in block.splitlines():
            if line.startswith("event:"):
                name = line[6:].strip()
            elif line.startswith("data:"):
                data_lines.append(line[5:].strip())
            elif line.startswith(":") or not line.strip():
                continue
        if not data_lines:
            continue
        try:
            payload = json.loads("\n".join(data_lines))
        except json.JSONDecodeError:
            continue
        events.append((name, payload))
    return events


# --------------------------------------------------------------------------- api
class Api:
    def __init__(self, base: str, timeout: float):
        self.client = httpx.Client(base_url=base, timeout=timeout)
        self.headers: dict[str, str] = {}
        self._email: str | None = None
        self._issued_at = 0.0

    def close(self) -> None:
        self.client.close()

    def login(self) -> None:
        if not self._email:
            raise RuntimeError("no benchmark account")
        response = self.client.post(
            "/api/v1/auth/login", json={"email": self._email, "password": PASSWORD}
        )
        response.raise_for_status()
        self.headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
        self._issued_at = time.monotonic()

    def ensure_auth(self) -> None:
        """Re-login before the 15-minute access token expires.

        The first full run of this harness lost 50 of 70 questions to
        ``401 Invalid token`` because the shared arm outlived one token; the
        harness now renews on a timer and once more on a 401 response.
        """
        if self._email and time.monotonic() - self._issued_at > 540:
            self.login()

    def register(self) -> dict:
        email = f"m12-5-{uuid.uuid4().hex[:12]}@example.com"
        response = self.client.post(
            "/api/v1/auth/register", json={"email": email, "password": PASSWORD}
        )
        response.raise_for_status()
        self._email = email
        self.login()
        return {"email": email}

    def apply_models(self, provider: str, chat_model: str, fast_model: str) -> dict:
        if not chat_model:
            return {"applied": False, "reason": "server defaults"}
        payload = {
            "provider": provider,
            "chat_model": chat_model,
            "fast_model": fast_model or chat_model,
            "vision_model": chat_model,
        }
        response = self.client.put(
            "/api/v1/models/settings", headers=self.headers, json=payload
        )
        return {
            "applied": response.status_code == 200,
            "status": response.status_code,
            "requested": payload,
            "body": response.text[:400] if response.status_code != 200 else "ok",
        }

    def upload(self, path: Path) -> dict:
        with path.open("rb") as handle:
            response = self.client.post(
                "/api/v1/documents",
                headers=self.headers,
                files={"files": (path.name, handle, "application/octet-stream")},
            )
        if response.status_code != 200:
            return {"error": response.text[:300], "status_code": response.status_code}
        return response.json()[0]

    def wait_ready(self, doc_id: str, timeout: float) -> dict:
        deadline = time.time() + timeout
        last: dict = {}
        while time.time() < deadline:
            response = self.client.get(f"/api/v1/documents/{doc_id}", headers=self.headers)
            if response.status_code == 200:
                last = response.json()
                if last.get("status") in {"ready", "failed"}:
                    return last
            time.sleep(1.0)
        return last or {"status": "timeout"}

    def ask(self, document_ids: list[str], question: str, conversation_id: str | None) -> dict:
        """POST /chat and read the SSE stream as it arrives.

        Events are timestamped while they are received, which is the only way to
        observe stage latency the API does not otherwise report.
        """
        body: dict = {"document_ids": document_ids, "question": question}
        if conversation_id:
            body["conversation_id"] = conversation_id
        self.ensure_auth()
        started = time.monotonic()
        events: list[tuple[str, dict, float]] = []
        buffer = ""
        status_code = 0
        with self.client.stream(
            "POST", "/api/v1/chat", headers=self.headers, json=body
        ) as response:
            status_code = response.status_code
            if status_code == 401:
                response.read()
                self.login()
                return self.ask(document_ids, question, conversation_id)
            if status_code != 200:
                body_text = response.read().decode("utf-8", "replace")
                return {
                    "status_code": status_code,
                    "events": [],
                    "error_body": body_text[:600],
                    "elapsed_ms": round((time.monotonic() - started) * 1000, 2),
                }
            for chunk in response.iter_text():
                buffer += chunk
                while "\n\n" in buffer:
                    block, buffer = buffer.split("\n\n", 1)
                    for name, payload in parse_sse(block + "\n\n"):
                        events.append((name, payload, time.monotonic() - started))
        return {
            "status_code": status_code,
            "events": events,
            "elapsed_ms": round((time.monotonic() - started) * 1000, 2),
        }


# --------------------------------------------------------------------------- answers
def build_record(
    *,
    order_index: int,
    question: dict,
    submitted_prompt: str,
    events: list[tuple[str, dict, float]],
    elapsed_ms: float,
    conversation_id: str | None,
    response_status: int,
    request_error: str = "",
) -> dict:
    answer_parts: list[str] = []
    citations_payload: dict = {}
    usage: dict = {}
    sources: list = []
    errors: list[str] = []
    done: dict = {}
    stage_started: dict[str, float] = {}
    stage_ms: dict[str, float] = {}
    heat: dict = {}
    first_token_at: float | None = None
    last_token_at: float | None = None
    for name, payload, at in events:
        if name == "status":
            stage = str(payload.get("stage") or "")
            if stage in STAGE_ORDER:
                stage_started[stage] = at
                for previous in STAGE_ORDER:
                    if (
                        previous in stage_started
                        and previous not in stage_ms
                        and STAGE_ORDER.index(previous) < STAGE_ORDER.index(stage)
                    ):
                        stage_ms[previous] = round((at - stage_started[previous]) * 1000, 2)
        elif name == "sources":
            sources = payload.get("sources") or payload.get("chunks") or []
            for previous in ("rewriting", "decomposing", "retrieving"):
                if previous in stage_started and previous not in stage_ms:
                    stage_ms[previous] = round((at - stage_started[previous]) * 1000, 2)
            stage_ms.setdefault("generation_start", round(at * 1000, 2))
        elif name == "token":
            text = payload.get("text") or payload.get("token") or ""
            if text:
                answer_parts.append(str(text))
                if first_token_at is None:
                    first_token_at = at
                last_token_at = at
        elif name == "citations":
            citations_payload = payload
            for previous in STAGE_ORDER:
                if previous in stage_started and previous not in stage_ms and previous != "verifying":
                    stage_ms[previous] = round((at - stage_started[previous]) * 1000, 2)
        elif name == "usage":
            usage = payload
        elif name == "heat":
            heat = payload.get("page_heat") or payload
        elif name == "error":
            errors.append(str(payload.get("message") or payload.get("code") or payload))
        elif name == "done":
            done = payload

    if "verifying" in stage_started and "verifying" not in stage_ms:
        stage_ms["verifying"] = round((elapsed_ms / 1000 - stage_started["verifying"]) * 1000, 2)
    generation_start = stage_ms.pop("generation_start", None)
    raw_response = "".join(answer_parts).strip()
    headline = None
    match = re.match(r"\s*HEADLINE:\s*(.+)", raw_response)
    if match:
        headline = match.group(1).strip()

    claims = citations_payload.get("claims") or []
    grounding = citations_payload.get("grounding") or {"supported": 0, "total": 0}
    citations = citations_payload.get("citations") or []
    components = citations_payload.get("components") or []
    return {
        "order_index": order_index,
        "question_id": question["id"],
        "category": question.get("category"),
        "difficulty": question.get("difficulty"),
        "raw_question": question["question"],
        "conversation_id": conversation_id,
        "submitted_prompt": submitted_prompt,
        "raw_response": raw_response,
        "headline": headline,
        "abstained": raw_response.strip().upper().startswith("NOT FOUND"),
        "general_mode": bool(done.get("general")),
        "answer_status": citations_payload.get("answer_status")
        or ("error" if errors else "unknown"),
        "fully_grounded": bool(citations_payload.get("fully_grounded")),
        "partial_answer": bool(citations_payload.get("partial_answer")),
        "has_unsupported_claims": any(
            (claim or {}).get("status") in {"unsupported", "error"} for claim in claims
        ),
        "grounding": grounding,
        "claims": claims,
        "components": components,
        "decomposition": citations_payload.get("decomposition"),
        "contradictions": citations_payload.get("contradictions") or [],
        "citations": citations,
        "sources": [
            {
                "document_name": (source or {}).get("document_name")
                or (source or {}).get("document")
                or (source or {}).get("name"),
                "page": (source or {}).get("page"),
                "chunk_id": (source or {}).get("id"),
            }
            for source in sources
            if isinstance(source, dict)
        ],
        "retrieved_chunks": len(sources),
        "retrieved_chunks_count": len(sources),
        "page_heat": heat,
        "tokens": usage,
        "cost": {
            "generation_cost_usd": usage.get("cost_usd"),
            "verification_cost_usd": (citations_payload.get("verification") or {}).get(
                "cost_usd"
            ),
        },
        "latency_ms": round(elapsed_ms, 2),
        "total_wall_ms": round(elapsed_ms, 2),
        "server_total_ms": usage.get("latency_ms"),
        "ttft_ms": round(first_token_at * 1000, 2) if first_token_at is not None else None,
        "generation_ms": (
            round((last_token_at - first_token_at) * 1000, 2)
            if first_token_at is not None and last_token_at is not None
            else 0.0
        ),
        "pre_generation_ms": generation_start,
        "rewrite_ms": stage_ms.get("rewriting", 0.0),
        "decompose_ms": stage_ms.get("decomposing", 0.0),
        "retrieval_ms": stage_ms.get("retrieving", 0.0),
        "verification_ms": stage_ms.get("verifying", 0.0),
        "stage_timing_source": "client-observed from SSE status events",
        "verification": citations_payload.get("verification") or {},
        "errors": errors + ([request_error] if request_error else []),
        "has_error": bool(errors) or response_status != 200,
        "timed_out": any("timeout" in error.lower() for error in errors),
        "response_status": response_status,
        "done": done,
    }


# --------------------------------------------------------------------------- main
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--arm", choices=["shared", "fresh", "both"], default="both")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--ids", default="")
    parser.add_argument("--tag", default="run")
    parser.add_argument("--out", default="")
    parser.add_argument("--provider", default="opencode-go")
    parser.add_argument("--chat-model", default="")
    parser.add_argument("--fast-model", default="")
    parser.add_argument("--max-tokens", type=int, default=250_000)
    parser.add_argument("--timeout", type=float, default=420.0)
    parser.add_argument("--ingest-timeout", type=float, default=300.0)
    parser.add_argument("--corpus-dir", default=str(CORPUS))
    parser.add_argument("--questions-file", default=str(QUESTIONS))
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--dataset-label", default="m12-frozen")
    args = parser.parse_args()

    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    out_dir = Path(args.out) if args.out else ROOT / "results" / "recovery" / f"{stamp}-{args.tag}"
    out_dir.mkdir(parents=True, exist_ok=True)

    corpus = Path(args.corpus_dir)
    verification = verify_frozen_dataset(corpus, Path(args.manifest))
    if not verification["all_verified"]:
        print(json.dumps({"error": "frozen dataset hash mismatch", "verification": verification}, indent=2))
        return 2

    questions = json.loads(Path(args.questions_file).read_text())["questions"]
    if args.ids:
        wanted = {item.strip() for item in args.ids.split(",") if item.strip()}
        questions = [q for q in questions if q["id"] in wanted]
    if args.limit:
        questions = questions[: args.limit]

    api = Api(args.base, args.timeout)
    report: dict = {
        "milestone": "M12.5",
        "executed_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "harness": "benchmarks/recto-vs-chatgpt/scripts/run_benchmark.py",
        "base_url": args.base,
        "tag": args.tag,
        "dataset_label": args.dataset_label,
        "frozen_dataset_verification": verification,
        "question_order": [q["id"] for q in questions],
        "arms_executed": [],
        "protocol_note": PROTOCOL,
        "spending_cap_tokens": args.max_tokens,
        "git": git_identity(),
        "models_requested": {
            "chat": args.chat_model or "server default",
            "fast": args.fast_model or args.chat_model or "server default",
        },
    }
    tokens_used = 0
    try:
        ready = api.client.get("/readyz")
        health = api.client.get("/healthz")
        report["readiness"] = {"status": ready.status_code, "body": ready.text[:400]}
        report["liveness"] = health.status_code
        if ready.status_code != 200:
            print(json.dumps({"error": "deployment not ready", "body": ready.text[:400]}))
            return 3

        account = api.register()
        report["isolated_account"] = account
        report["model_settings"] = api.apply_models(
            args.provider, args.chat_model, args.fast_model
        )

        documents: list[dict] = []
        doc_ids: list[str] = []
        for path in sorted(corpus.iterdir()):
            if path.suffix.lower() not in {".pdf", ".docx", ".pptx", ".xlsx"}:
                continue
            started = time.time()
            uploaded = api.upload(path)
            if uploaded.get("error"):
                documents.append({"name": path.name, "error": uploaded["error"]})
                continue
            final = api.wait_ready(uploaded["id"], args.ingest_timeout)
            doc_ids.append(uploaded["id"])
            documents.append(
                {
                    "name": path.name,
                    "id": uploaded["id"],
                    "status": final.get("status"),
                    "error": final.get("error"),
                    "pages": final.get("page_count"),
                    "chunks": final.get("chunk_count"),
                    "ingest_seconds": round(time.time() - started, 2),
                }
            )
        report["ingestion"] = documents
        (out_dir / "ingestion_report.json").write_text(json.dumps(documents, indent=2))
        failed = [d for d in documents if d.get("status") != "ready"]
        if failed:
            report["fatal"] = f"{len(failed)} documents did not reach ready"
            (out_dir / "run_manifest.json").write_text(json.dumps(report, indent=2))
            print(json.dumps({"error": report["fatal"], "documents": failed}, indent=2))
            return 4

        answers: dict = {"manifest_ref": "run_manifest.json", "primary_arm": None}

        def run_arm(name: str) -> dict:
            nonlocal tokens_used
            arm_rows: list[dict] = []
            conversation_id = None
            for index, question in enumerate(questions, start=1):
                if tokens_used >= args.max_tokens:
                    arm_rows.append(
                        {
                            "order_index": index,
                            "question_id": question["id"],
                            "skipped": "spending cap reached",
                        }
                    )
                    continue
                submitted = f"{question['question']}\n\n{PROTOCOL}"
                response = api.ask(doc_ids, submitted, conversation_id)
                events = response.get("events") or []
                for event_name, payload, _ in events:
                    if event_name == "conversation":
                        conversation_id = payload.get("conversation_id") or conversation_id
                record = build_record(
                    order_index=index,
                    question=question,
                    submitted_prompt=submitted,
                    events=events,
                    elapsed_ms=response["elapsed_ms"],
                    conversation_id=conversation_id,
                    response_status=response["status_code"],
                    request_error=response.get("error_body") or "",
                )
                used = (record.get("tokens") or {}).get("tokens")
                tokens_used += int(used or 0)
                arm_rows.append(record)
                print(
                    f"[{name}] {question['id']} status={record['answer_status']} "
                    f"grounded={record['grounding'].get('supported')}/{record['grounding'].get('total')} "
                    f"wall={record['total_wall_ms']}ms tokens={used}",
                    file=sys.stderr,
                )
            return {"conversation_id": conversation_id, "questions": arm_rows}

        if args.arm in {"shared", "both"}:
            answers["shared_conversation"] = run_arm("shared")
            answers["primary_arm"] = "shared_conversation"
            report["arms_executed"].append("shared_conversation")
        if args.arm in {"fresh", "both"}:
            answers["fresh_conversation"] = {"questions": []}
            rows = []
            for index, question in enumerate(questions, start=1):
                if tokens_used >= args.max_tokens:
                    rows.append(
                        {
                            "order_index": index,
                            "question_id": question["id"],
                            "skipped": "spending cap reached",
                        }
                    )
                    continue
                submitted = f"{question['question']}\n\n{PROTOCOL}"
                response = api.ask(doc_ids, submitted, None)
                events = response.get("events") or []
                conversation_id = None
                for event_name, payload, _ in events:
                    if event_name == "conversation":
                        conversation_id = payload.get("conversation_id")
                record = build_record(
                    order_index=index,
                    question=question,
                    submitted_prompt=submitted,
                    events=events,
                    elapsed_ms=response["elapsed_ms"],
                    conversation_id=conversation_id,
                    response_status=response["status_code"],
                    request_error=response.get("error_body") or "",
                )
                used = (record.get("tokens") or {}).get("tokens")
                tokens_used += int(used or 0)
                rows.append(record)
                print(
                    f"[fresh] {question['id']} status={record['answer_status']} "
                    f"grounded={record['grounding'].get('supported')}/{record['grounding'].get('total')} "
                    f"wall={record['total_wall_ms']}ms tokens={used}",
                    file=sys.stderr,
                )
            answers["fresh_conversation"] = {"questions": rows}
            report["arms_executed"].append("fresh_conversation")
            if answers["primary_arm"] is None:
                answers["primary_arm"] = "fresh_conversation"

        answers["spending"] = {"tokens_used": tokens_used, "cap": args.max_tokens}
        report["spending"] = answers["spending"]
        report["completed_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        (out_dir / "answers.json").write_text(json.dumps(answers, indent=2))
        write_metrics(answers, out_dir)
        (out_dir / "run_manifest.json").write_text(json.dumps(report, indent=2))
        print(json.dumps({"out_dir": str(out_dir), "tokens_used": tokens_used}))
        return 0
    finally:
        api.close()


if __name__ == "__main__":
    raise SystemExit(main())
