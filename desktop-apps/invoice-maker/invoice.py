"""Invoice model and PDF rendering for Invoice Maker (no window code, easy to test)."""

from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


@dataclass
class Item:
    description: str
    quantity: float
    unit_price: float

    @property
    def total(self) -> float:
        return round(self.quantity * self.unit_price, 2)


@dataclass
class Invoice:
    number: str
    seller: str
    client: str
    items: list[Item] = field(default_factory=list)
    tax_rate: float = 0.0          # percent, e.g. 20 for 20%
    discount: float = 0.0          # fixed amount
    currency: str = "$"
    issue_date: date = field(default_factory=date.today)
    due_days: int = 14
    notes: str = ""

    def add_item(self, description: str, quantity, unit_price) -> Item:
        description = description.strip()
        if not description:
            raise ValueError("Item description is empty")
        q = float(str(quantity).replace(",", "."))
        p = float(str(unit_price).replace(",", "."))
        if q <= 0 or p < 0:
            raise ValueError("Quantity must be > 0 and price cannot be negative")
        item = Item(description, q, p)
        self.items.append(item)
        return item

    @property
    def subtotal(self) -> float:
        return round(sum(i.total for i in self.items), 2)

    @property
    def tax(self) -> float:
        return round((self.subtotal - self.discount) * self.tax_rate / 100, 2)

    @property
    def total(self) -> float:
        return round(self.subtotal - self.discount + self.tax, 2)

    @property
    def due_date(self) -> date:
        return self.issue_date + timedelta(days=self.due_days)

    def money(self, x: float) -> str:
        return f"{self.currency}{x:,.2f}"


def next_number(last: str | None, year: int | None = None) -> str:
    """INV-2026-001 -> INV-2026-002; new year restarts at 001."""
    year = year or date.today().year
    if last and last.startswith(f"INV-{year}-"):
        return f"INV-{year}-{int(last.rsplit('-', 1)[1]) + 1:03d}"
    return f"INV-{year}-001"


def render_pdf(inv: Invoice, output: str | Path) -> Path:
    if not inv.items:
        raise ValueError("Add at least one item before saving")
    styles = getSampleStyleSheet()
    accent = colors.HexColor("#2E6BD8")
    doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, title=f"Invoice {inv.number}")

    def para(text, style="Normal"):
        return Paragraph(text.replace("\n", "<br/>"), styles[style])

    first, _, rest = inv.seller.partition("\n")
    right = styles["Normal"].clone("right", alignment=2)
    header = Table([[para(f"<font size=12><b>{first}</b></font><br/>{rest}"),
                     Paragraph(f"<font size=20 color='#2E6BD8'><b>INVOICE</b></font><br/><br/>"
                               f"{inv.number}<br/>Issued: {inv.issue_date:%d %b %Y}<br/>"
                               f"Due: {inv.due_date:%d %b %Y}", right)]],
                   colWidths=[9 * cm, 8 * cm])
    header.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))

    rows = [["Description", "Qty", "Unit price", "Amount"]]
    rows += [[para(i.description), f"{i.quantity:g}", inv.money(i.unit_price), inv.money(i.total)]
             for i in inv.items]
    items = Table(rows, colWidths=[9 * cm, 2 * cm, 3 * cm, 3 * cm], repeatRows=1)
    items.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#C8D0E0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    totals = [["Subtotal", inv.money(inv.subtotal)]]
    if inv.discount:
        totals.append(["Discount", "-" + inv.money(inv.discount)])
    if inv.tax_rate:
        totals.append([f"Tax ({inv.tax_rate:g}%)", inv.money(inv.tax)])
    totals.append(["Total due", inv.money(inv.total)])
    tot = Table(totals, colWidths=[4 * cm, 3 * cm], hAlign="RIGHT")
    tot.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, accent),
        ("TEXTCOLOR", (0, -1), (-1, -1), accent),
    ]))

    story = [header, Spacer(1, 0.8 * cm), para("<b>Bill to</b>"), para(inv.client),
             Spacer(1, 0.6 * cm), items, Spacer(1, 0.4 * cm), tot]
    if inv.notes:
        story += [Spacer(1, 0.8 * cm), para("<b>Notes</b>"), para(inv.notes)]
    doc.build(story)
    return Path(output)
