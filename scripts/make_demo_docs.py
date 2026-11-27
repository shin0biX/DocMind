"""Generate three synthetic demo PDFs (no real/copyrighted data)."""
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parents[1] / "data" / "demo"
OUT.mkdir(parents=True, exist_ok=True)


def make_invoice():
    c = canvas.Canvas(str(OUT / "invoice.pdf"), pagesize=letter)
    for page in range(2):
        c.setFont("Helvetica-Bold", 20)
        c.drawString(72, 750, "ACME Supplies — Invoice")
        c.setFont("Helvetica", 12)
        lines = [
            "Vendor: ACME Supplies Ltd",
            "Invoice Number: INV-2026-0417",
            "Issue Date: 2026-04-01",
            "Due Date: 2026-04-30",
            "Currency: USD",
            "Subtotal: $9,500.00",
            "Tax: $855.00",
            "Total: $10,355.00",
            "Line items: 10 × Widget A @ $950.00",
        ]
        for i, line in enumerate(lines):
            c.drawString(72, 700 - i * 28, line + (" (cont.)" if page else ""))
        c.showPage()
    c.save()


def make_contract():
    c = canvas.Canvas(str(OUT / "msa.pdf"), pagesize=letter)
    for page in range(12):
        c.setFont("Helvetica-Bold", 18)
        c.drawString(72, 750, "Master Services Agreement")
        c.setFont("Helvetica", 11)
        for i in range(30):
            c.drawString(72, 710 - i * 22,
                         f"Section {page+1}.{i+1}: The parties agree to the terms set out herein. "
                         f"This clause relates to services, payment and confidentiality (page {page+1}).")
        if page == 5:
            c.setFont("Helvetica-Bold", 12)
            c.drawString(72, 100, "Termination notice period: 30 days written notice.")
        c.showPage()
    c.save()


def make_report():
    c = canvas.Canvas(str(OUT / "report.pdf"), pagesize=letter)
    for page in range(14):
        c.setFont("Helvetica-Bold", 18)
        c.drawString(72, 750, "Technical Report 2026")
        c.setFont("Helvetica", 11)
        for i in range(28):
            c.drawString(72, 710 - i * 22,
                         f"Finding {page+1}.{i+1}: throughput measured at {100 + page * 7} req/s "
                         f"with p95 latency {20 + page} ms under test conditions.")
        c.showPage()
    c.save()


if __name__ == "__main__":
    make_invoice()
    make_contract()
    make_report()
    print(f"Wrote demo PDFs to {OUT}")
