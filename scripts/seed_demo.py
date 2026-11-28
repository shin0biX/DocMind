"""Ingest the generated demo PDFs as is_demo documents (run against a live API)."""
import os
from pathlib import Path

import httpx

BASE = os.environ.get("DOCMIND_API", "http://localhost:8000/api/v1")
DEMO = Path(__file__).resolve().parents[1] / "data" / "demo"


def main():
    token = os.environ.get("DOCMIND_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    for pdf in sorted(DEMO.glob("*.pdf")):
        with pdf.open("rb") as f:
            res = httpx.post(f"{BASE}/documents", headers=headers, files={"files": (pdf.name, f, "application/pdf")})
        print(pdf.name, res.status_code, res.text[:160])


if __name__ == "__main__":
    main()