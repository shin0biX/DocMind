"""Generate rich deterministic synthetic corpus documents for M6 retrieval,
decomposition, contradiction, cross-boundary, and multi-document evals.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document as DocxDocument
from openpyxl import Workbook
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle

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


def _write_scanned_pdf(path: Path, pages_lines: list[list[str]]) -> None:
    """Create a genuine image-only PDF (no extractable text layer) for OCR testing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_imgs: list[Path] = []
    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        bold_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34)
    except Exception:
        font = ImageFont.load_default(size=24)
        bold_font = ImageFont.load_default(size=28)

    try:
        for idx, lines in enumerate(pages_lines):
            img = Image.new("RGB", (1400, 1800), (255, 255, 255))
            draw = ImageDraw.Draw(img)
            y = 110
            for line_no, line in enumerate(lines):
                draw.text((90, y), line, fill=(15, 15, 15), font=bold_font if line_no == 0 else font)
                y += 62 if line_no == 0 else 48
            img_path = path.parent / f"._{path.stem}_p{idx + 1}.png"
            img.save(img_path, format="PNG")
            tmp_imgs.append(img_path)
            c.drawImage(str(img_path), 0, 0, width=width, height=height)
            c.showPage()
        c.save()
    finally:
        for tmp in tmp_imgs:
            tmp.unlink(missing_ok=True)


def _write_bordered_table_page(
    c: canvas.Canvas,
    title: str,
    intro: str,
    rows: list[list[str]],
    col_widths: list[int],
    after_paragraphs: list[str] | None = None,
) -> None:
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, title)
    c.setFont("Helvetica", 10)
    c.drawString(54, 730, intro)
    tbl = Table(rows, colWidths=col_widths)
    tbl.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.75, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    _w, h = tbl.wrapOn(c, 500, 500)
    top_y = 710 - h
    tbl.drawOn(c, 54, top_y)
    y = top_y - 24
    for para in after_paragraphs or []:
        c.drawString(54, y, para)
        y -= 16
    c.showPage()


def build_m7_corpus(out_dir: Path = CORPUS_DIR) -> dict[str, Path]:
    """Ensure deterministic multi-format M7 corpus files exist (scanned PDF, DOCX, XLSX, PPTX, long PDF)."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. scanned_field_audit.pdf (2 image-only pages for real OCR)
    scanned_path = out_dir / "scanned_field_audit.pdf"
    _write_scanned_pdf(
        scanned_path,
        [
            [
                "FACILITY AUDIT NOTICE - SITE SV-409",
                "Inspector: Elena Ward",
                "Inspection Date: 2026-10-08",
                "Cooling unit standby runtime: 18 hours verified.",
                "Generator load transfer limit: 420 kW maximum.",
                "Fire suppression pressure: Verified OK green tag.",
                "Loading dock gate B-3 must not be propped open.",
            ],
            [
                "CORRECTIVE FOLLOW-UP - SITE SV-409",
                "Backup battery replacement scheduled for 2026-11-12.",
                "Emergency fuel reserve: 1500 liters diesel on site.",
                "Minimum diesel reserve floor: 900 liters required.",
                "External fence camera 4 offline pending bracket mount.",
            ],
        ],
    )

    # 2. security_policy_guide.docx
    docx_path = out_dir / "security_policy_guide.docx"
    doc = DocxDocument()
    doc.add_heading("1. Endpoint and Removable Media Policy", level=1)
    doc.add_paragraph(
        "Standard engineering workstations must enable FileVault full-disk encryption and automatic "
        "screen lock after 5 minutes of inactivity."
    )
    doc.add_paragraph(
        "Employees shall not export customer databases onto unencrypted USB drives under any circumstances. "
        "Temporary encrypted transfer tokens expire after 12 hours and require CISO written approval."
    )
    doc.add_heading("2. Access Review Cadence and Environments", level=1)
    doc.add_paragraph(
        "Production workforce access reviews execute quarterly (every 90 days) across all Tier-1 workforce systems."
    )
    tbl = doc.add_table(rows=4, cols=4)
    docx_rows = [
        ["Environment", "Review Cadence", "Authentication", "Session TTL"],
        ["Production", "Quarterly (90 days)", "Hardware MFA key required", "4 hours"],
        ["Staging", "Semi-annual", "SSO and OTP allowed", "12 hours"],
        ["Sandbox", "Annual", "Synthetic data only", "24 hours"],
    ]
    for r_i, row_vals in enumerate(docx_rows):
        for c_i, val in enumerate(row_vals):
            tbl.rows[r_i].cells[c_i].text = val
    doc.add_heading("3. Legacy Lab Exceptions", level=1)
    doc.add_paragraph(
        "Legacy lab instruments isolated on VLAN-99 are exempt from FileVault only when physically "
        "disconnected from corporate internet routing."
    )
    doc.save(str(docx_path))

    # 3. quarterly_ops_budget.xlsx
    xlsx_path = out_dir / "quarterly_ops_budget.xlsx"
    wb = Workbook()
    ws1 = wb.active
    assert ws1 is not None
    ws1.title = "Q3_Spend"
    ws1.append(["Cost Center", "Planned USD", "Actual USD", "Variance USD", "Owner"])
    ws1.append(["Cloud Compute", 145000, 158400, 13400, "M. Patel"])
    ws1.append(["Observability", 32000, 29500, -2500, "S. Nair"])
    ws1.append(["Incident Response", 18000, 26400, 8400, "E. Torres"])
    ws1.append(["Compliance Audits", 40000, 40000, 0, "R. Lin"])
    ws2 = wb.create_sheet("SLA_Credits")
    ws2.append(["Tier", "Monthly Uptime Target", "Credit Percentage", "Max Cap"])
    ws2.append(["Enterprise Platinum", "99.99%", "25% of monthly fee", "$15,000"])
    ws2.append(["Enterprise Standard", "99.95%", "10% of monthly fee", "$5,000"])
    ws2.append(["Growth", "99.90%", "5% of monthly fee", "$1,000"])
    wb.save(str(xlsx_path))

    # 4. architecture_briefing.pptx
    pptx_path = out_dir / "architecture_briefing.pptx"
    prs = Presentation()
    blank = prs.slide_layouts[1]
    slide_specs = [
        (
            "Atlas Query Router and Indexing Architecture",
            ["Platform Architecture Briefing Q4 2026", "Supersedes legacy XML v1 deck"],
            "Deck owner: Platform Architecture Team; supersedes v1 deck.",
        ),
        (
            "Hybrid Search Stage",
            [
                "HNSW vector index runs with ef_search=200 using cosine similarity.",
                "PostgreSQL full-text search uses websearch_to_tsquery fused via RRF k=60.",
            ],
            "Dense index rebuild takes 14 minutes for 100k chunks.",
        ),
        (
            "Disaster Recovery and Regional Topology",
            [
                "Primary production ledger region: Frankfurt (eu-central-1).",
                "Cold standby DR replica region: Dublin (eu-west-1).",
                "Target recovery time objective (RTO): 35 minutes; recovery point objective (RPO): 5 minutes.",
            ],
            "Validated during October failover game day.",
        ),
        (
            "Importer Deprecation Notice",
            [
                "Legacy XML-RPC importer reached end-of-life on 2026-06-30.",
                "All tenants must use JSONL or multipart document ingestion.",
            ],
            "XML-RPC endpoints removed in v2.",
        ),
    ]
    for stitle, bullets, note in slide_specs:
        sl = prs.slides.add_slide(blank)
        sl.shapes.title.text = stitle
        tf = sl.placeholders[1].text_frame
        tf.text = bullets[0]
        for b in bullets[1:]:
            p = tf.add_paragraph()
            p.text = b
            p.font.size = Pt(16)
        sl.notes_slide.notes_text_frame.text = note

    # Slide 5: table slide
    tbl_slide = prs.slides.add_slide(prs.slide_layouts[5])
    tbl_slide.shapes.title.text = "Service Latency SLOs"
    shape = tbl_slide.shapes.add_table(4, 3, Inches(0.8), Inches(1.8), Inches(8.2), Inches(2.6))
    t_rows = [
        ["Pipeline Stage", "Target p95 Latency", "Hard Bound"],
        ["Ingest Queue", "8500 ms", "Max retries: 3"],
        ["Query Retrieval", "180 ms", "RERANK_TOP_N: 6"],
        ["Verification Batch", "2400 ms", "Claim cap: 12"],
    ]
    for ri, rvals in enumerate(t_rows):
        for ci, val in enumerate(rvals):
            shape.table.cell(ri, ci).text = val
    prs.save(str(pptx_path))

    # 5. enterprise_ops_manual.pdf (10-page manual with tables, boilerplate, cross-chunk clauses & similar entities)
    manual_path = out_dir / "enterprise_ops_manual.pdf"
    c = canvas.Canvas(str(manual_path), pagesize=letter)
    # Pages 1-2: Standard compliance boilerplate + unrelated 45-day archival log rule (adversarial trap)
    for pno in (1, 2):
        c.setFont("Helvetica-Bold", 15)
        c.drawString(54, 755, f"Enterprise Operations Manual — Compliance Notice (Page {pno})")
        c.setFont("Helvetica", 10)
        y = 720
        for idx in range(1, 14):
            line = (
                f"Standard Operational Notice {pno}.{idx}: Operators must review runbooks monthly and retain "
                f"archival support ticket #4500 logs for 45 days in bucket logs-archive-east before pruning."
            )
            c.drawString(54, y, line)
            y -= 26
        c.drawString(54, y - 10, "Document baseline classification: Internal Operations Standard v3.4.")
        c.showPage()

    # Page 3: Bordered escalation matrix table (conflicts with DOCX quarterly review: states 60 days!)
    _write_bordered_table_page(
        c,
        "Environment Escalation Matrix (Page 3)",
        "Table 1: Tiered response targets and manual access review cadences.",
        [
            ["Environment", "Severity Ack", "Access Review", "Primary Lead"],
            ["Tier-1 Production", "10 minutes", "Every 60 days", "A. Gomez"],
            ["Tier-2 Staging", "2 hours", "Every 180 days", "K. Zhao"],
            ["Tier-3 QA", "1 business day", "Annual", "P. Mehta"],
        ],
        [135, 100, 125, 110],
        after_paragraphs=["Note: Tier-1 Production emergency override codes rotate after each Sev-1 page."],
    )

    # Page 4: Boilerplate padding page + unrelated numeric constants trap
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Operational Runtime Parameters (Page 4)")
    c.setFont("Helvetica", 10)
    c.drawString(54, 725, "Worker pool baseline: 42 concurrent workers, internal TLS listener port 8443, batch cap 64.")
    y = 695
    for idx in range(1, 13):
        c.drawString(
            54,
            y,
            f"Routine Check 4.{idx}: Verify worker heartbeats and queue depth alarms stay green during off-peak.",
        )
        y -= 24
    c.showPage()

    # Pages 5-6: Long Maintenance Window vs Zero-Downtime rule spanning page boundary (P.5 -> P.6)
    filler_p5 = [
        f"Procedure 5.{idx}: Drain regional queue connections cleanly and verify read replica lag stays below 250 ms."
        for idx in range(1, 21)
    ]
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Change Management & Upgrade Policy (Page 5)")
    c.setFont("Helvetica", 10)
    y = 725
    for line in filler_p5:
        c.drawString(54, y, line)
        y -= 28
    c.drawString(
        54,
        y - 10,
        "5.25 Rolling Upgrades: Standard zero-downtime rolling upgrades apply to stateless API pods only;",
    )
    c.showPage()

    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Change Management & Upgrade Policy — Continued (Page 6)")
    c.setFont("Helvetica", 10)
    c.drawString(
        54,
        725,
        "database schema migrations requiring exclusive table locks execute strictly inside the Sunday",
    )
    c.drawString(
        54,
        709,
        "02:00-04:00 UTC maintenance window and require at least 72 hours advance customer notice.",
    )
    c.drawString(
        54,
        680,
        "Unplanned schema locks outside maintenance hours are prohibited without VP Engineering sign-off.",
    )
    c.showPage()

    # Pages 7-8: Similar entity settlement traps (Helios North America vs Helios European Subsidiaries)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Regional Billing & Settlement Schedules (Page 7)")
    c.setFont("Helvetica", 10)
    c.drawString(
        54,
        725,
        "Helios North America entities settle wire invoices Net 20 days with a 1.25% late-settlement surcharge.",
    )
    c.drawString(
        54,
        705,
        "Helios European Subsidiaries settle SEPA invoices Net 35 days with a 1.75% late-settlement surcharge.",
    )
    c.showPage()

    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Data Residency & Key Escrow Cross-Reference (Page 8)")
    c.setFont("Helvetica", 10)
    c.drawString(
        54,
        725,
        "European financial ledger backups stay inside eu-central-1 using KMS keys scoped solely to Frankfurt.",
    )
    c.drawString(
        54,
        705,
        "North American customer billing exports reside in us-east-1 with quarterly dual-control escrow rotation.",
    )
    c.showPage()

    # Page 9: Bordered Table 2 — Retention schedule
    _write_bordered_table_page(
        c,
        "Annual Data Retention Schedule (Page 9)",
        "Table 2: Mandatory minimum retention periods before purge eligibility.",
        [
            ["Data Class", "Retention Period", "Disposal Method"],
            ["Financial Ledgers", "7 years", "Cryptographic erase + log"],
            ["Telemetry Traces", "90 days", "Rolling lifecycle expiry"],
            ["Debug Crash Dumps", "14 days", "Automatic purge job"],
        ],
        [150, 130, 190],
    )

    # Page 10: Hardware decommissioning & Two-Person Integrity closing rule
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 755, "Hardware Decommissioning & Sign-Off (Page 10)")
    c.setFont("Helvetica", 10)
    c.drawString(
        54,
        725,
        "Section 9 Decommissioning: Retired hardware HSM units require a degauss and crush certificate signed by a",
    )
    c.drawString(
        54,
        709,
        "Two-Person Integrity officer within 15 business days of rack removal.",
    )
    c.showPage()
    c.save()

    return {
        "scanned_field_audit.pdf": scanned_path,
        "security_policy_guide.docx": docx_path,
        "quarterly_ops_budget.xlsx": xlsx_path,
        "architecture_briefing.pptx": pptx_path,
        "enterprise_ops_manual.pdf": manual_path,
    }


def build_all_eval_corpus(out_dir: Path = CORPUS_DIR) -> dict[str, Path]:
    """Ensure both M6 and M7 synthetic corpus fixtures exist."""
    return {**build_m6_corpus(out_dir), **build_m7_corpus(out_dir)}


if __name__ == "__main__":
    built = build_all_eval_corpus()
    for name, path in built.items():
        print(f"{name}: {path} ({path.stat().st_size} bytes)")
