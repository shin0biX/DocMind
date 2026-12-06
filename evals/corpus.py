"""Generate rich deterministic synthetic corpus documents for M6 retrieval,
decomposition, contradiction, cross-boundary, and multi-document evals.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

CORPUS_DIR = Path(__file__).resolve().parent / "corpus"


def _write_pdf(path: Path, pages: list[tuple[str, list[str]]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), pagesize=letter)
    for title, paragraphs in pages:
        y = 755
        c.setFont("Helvetica-Bold", 15)
        c.drawString(54, y, title)
        y -= 26
        c.setFont("Helvetica", 10)
        for para in paragraphs:
            words = para.split()
            line = ""
            for w in words:
                candidate = f"{line} {w}".strip()
                if len(candidate) > 92:
                    if y < 60:
                        c.showPage()
                        c.setFont("Helvetica", 10)
                        y = 755
                    c.drawString(54, y, line)
                    y -= 14
                    line = w
                else:
                    line = candidate
            if line:
                if y < 60:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = 755
                c.drawString(54, y, line)
                y -= 14
            y -= 8
        c.showPage()
    c.save()


def build_m6_corpus(out_dir: Path = CORPUS_DIR) -> dict[str, Path]:
    """Ensure all synthetic M6 evaluation files exist and return {filename: Path}."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. atlas_contract_v1.pdf (5 pages, long Section 4 splits Section 5 across chunk boundary)
    v1_path = out_dir / "atlas_contract_v1.pdf"
    long_compliance_filler = " ".join(
        f"Control requirement 4.{idx}: Operator shall maintain encrypted backups, quarterly access reviews, "
        f"immutable audit logs, and redundant regional failover across availability zones."
        for idx in range(1, 24)
    )
    pages_v1: list[tuple[str, list[str]]] = [
        (
            "Atlas Platform Master Services Agreement (v1.0)",
            [
                ("1. Parties and Effective Date. This Master Services Agreement is entered into on 2026-01-15 "
                "between Northwind Labs Inc. ('Provider') and Helios Financial Corp. ('Customer')."),
                ("2. Initial Term and Renewal. The initial term runs for 24 months from the effective date and "
                "renews automatically for successive 12-month periods unless either party delivers written non-renewal "
                "notice at least 45 days prior to expiration. Neither party may terminate this Agreement for convenience "
                "during the first 12 months of the initial term."),
                ("3. Governing Law and Venue. This Agreement is governed by the laws of the State of Delaware, and "
                "exclusive venue for disputes lies in state or federal courts located in Wilmington, Delaware."),
            ],
        ),
        (
            "Atlas Platform Master Services Agreement — Security & Liability (Page 2)",
            [
                "4. Security Architecture Overview. " + long_compliance_filler,
                ("5. Aggregate Liability Cap and Exceptions. Except for uncapped intellectual property indemnification "
                "obligations under Section 7, each party's aggregate cumulative liability under this Agreement is capped "
                "at USD 2,500,000 per contract year, and neither party shall be liable for indirect or consequential damages. "
                "For clarity on disaster recovery credits, all failover reimbursements remain subject to this same USD 2,500,000 "
                "annual limitation across all active Helios environments."),
            ],
        ),
        (
            "Atlas Platform Master Services Agreement — SLA & Billing (Page 3)",
            [
                ("6. Service Level Agreement and Incident Response. Provider guarantees 99.95% monthly platform uptime. "
                "For Severity-1 production outages, Provider must issue an initial incident acknowledgement within 4 hours "
                "and publish root-cause findings within 5 business days."),
                ("7. Invoicing and Payment Terms. Undisputed invoices are payable Net 30 days from invoice receipt date. "
                "Overdue undisputed balances accrue interest at 1.5% per month until settled in full."),
            ],
        ),
        (
            "Atlas Platform Master Services Agreement — Confidentiality & Audits (Page 4)",
            [
                ("8. Confidentiality Survival Period. Confidential information shared under this Agreement must remain strictly "
                "protected for 5 years following termination or expiration of the Agreement."),
                ("9. Compliance Audit Rights. Provider supplies an annual SOC 2 Type II report. Customer may conduct one "
                "security audit per calendar year upon providing 30 days prior written notice during normal business hours."),
            ],
        ),
    ]
    _write_pdf(v1_path, pages_v1)

    # 2. atlas_amendment_v2.pdf (2 pages; updates/contradicts v1 numbers + omits confidentiality duration)
    v2_path = out_dir / "atlas_amendment_v2.pdf"
    pages_v2: list[tuple[str, list[str]]] = [
        (
            "Amendment No. 1 to Atlas Platform Agreement (v2.0)",
            [
                ("1. Effective Amendment Date and Parties. Effective 2026-07-01, Northwind Labs Inc. and Helios Financial Corp. "
                "amend the Atlas Platform Master Services Agreement as follows."),
                ("2. Updated Liability Cap. Section 5 is revised so aggregate annual liability is capped at USD 4,000,000 per "
                "contract year for security incidents, replacing the prior USD 2,500,000 limit."),
                ("3. Updated SLA, Notice, and Billing. Monthly uptime SLA is adjusted to 99.90% for dedicated single-tenant clusters. "
                "Termination notice for convenience after year one is extended to 60 days written notice, and payment terms "
                "change from Net 30 days to Net 45 days."),
            ],
        ),
        (
            "Amendment No. 1 — Data Residency & Subprocessors (Page 2)",
            [
                ("4. EU Data Residency Mandate. Production financial ledgers for Helios European subsidiaries must reside strictly "
                "in the Frankfurt region (eu-central-1) using AES-256 encryption at rest and TLS 1.3 in transit."),
                ("5. Subprocessor Restriction. Provider may not engage any new third-party subprocessor handling Customer data "
                "without Customer's prior written consent at least 20 days before onboarding."),
            ],
        ),
    ]
    _write_pdf(v2_path, pages_v2)

    # 3. incident_postmortem.pdf (3 separate chunks across 3 pages with contradictory internal draft note)
    pm_path = out_dir / "incident_postmortem.pdf"
    ops_padding_p1 = " ".join(
        f"Telemetry segment {idx}: ingress shard {idx} recorded connection pool saturation while internal health checks "
        f"kept regional worker pods online without database corruption."
        for idx in range(1, 20)
    )
    ops_padding_p2 = " ".join(
        f"Audit trace {idx}: synthetic probe latency stabilized immediately following edge TLS secret reload across "
        f"edge POP cluster nodes in Ireland."
        for idx in range(1, 20)
    )
    pages_pm: list[tuple[str, list[str]]] = [
        (
            "Production Incident Postmortem — INC-2026-0912",
            [
                ("Executive Summary: On 2026-09-12, the Northwind eu-west-1 API gateway experienced a service outage lasting "
                "47 minutes from 14:10 UTC to 14:57 UTC, affecting 18,400 API requests at a peak error rate of 2.4%."),
                ("Root Cause: An expired TLS leaf certificate on the ingress edge proxy caused automated mutual-TLS handshakes "
                "with upstream payment partners to fail immediately after certificate rotation window closed."),
                ops_padding_p1,
            ],
        ),
        (
            "Incident Timeline and Draft Review Note (Page 2)",
            [
                ("Recovery Milestones: T+00m (14:10 UTC) gateway 502 spike detected (error rate 2.4%); T+15m (14:25 UTC) "
                "expired leaf certificate identified; T+47m (14:57 UTC) emergency certificate issued and traffic restored."),
                ("Reviewer Draft Note 2.2: Initial automated telemetry log flagged outage duration as 52 minutes before manual "
                "timestamp reconciliation narrowed total customer-facing impact."),
                ops_padding_p2,
            ],
        ),
        (
            "Corrective Action Items (Page 3)",
            [
                "Action Item A1: Automate cert-manager webhook renewal verification. Owner: SRE Lead. Due date: 2026-09-20.",
                ("Action Item A2: Deploy canary TLS expiry alerting 14 days before certificate expiry. Owner: Platform Security. "
                "Due date: 2026-09-25."),
            ],
        ),
    ]
    _write_pdf(pm_path, pages_pm)

    # 4. vendor_security_addendum.txt (3 virtual pages, cross-boundary conditional breach notice across chunks)
    txt_path = out_dir / "vendor_security_addendum.txt"
    padding = "\n".join(
        f"Control S{idx}: Automated dependency scanning, container signature verification, and least-privilege IAM "
        f"policy checks run on every production release pipeline stage without manual bypass exceptions."
        for idx in range(1, 22)
    )
    txt_body = (
        "Northwind Vendor Security Addendum\n\n"
        "Penetration Testing and ISO Certification: Independent external penetration tests are performed semi-annually "
        "by accredited assessors. Northwind holds ISO 27001 certification ID ISO-99412-NW. Hardware biometric "
        "authentication is not required for standard web portal logins.\n\n"
        "Bug Bounty Triage SLA: Critical severity vulnerability reports must be triaged within 24 hours of submission, "
        "and high severity vulnerabilities within 5 business days.\n\n"
        f"{padding}\n\n"
        "Conditional Breach Notification Rule: If unencrypted customer personally identifiable information (PII) is exposed, "
        "Northwind must notify affected enterprise customers within 24 hours of confirmation. Conversely, if only anonymized "
        "operational telemetry is affected without PII exposure, written notification within 7 business days is sufficient.\n"
    )
    txt_path.write_text(txt_body, encoding="utf-8")

    return {
        "atlas_contract_v1.pdf": v1_path,
        "atlas_amendment_v2.pdf": v2_path,
        "incident_postmortem.pdf": pm_path,
        "vendor_security_addendum.txt": txt_path,
    }


if __name__ == "__main__":
    built = build_m6_corpus()
    for name, path in built.items():
        print(f"{name}: {path} ({path.stat().st_size} bytes)")
