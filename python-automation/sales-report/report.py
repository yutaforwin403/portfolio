"""
Excel → PDF Sales Report Generator
----------------------------------
Reads a sales spreadsheet (date, product, region, quantity, unit_price)
and creates a one-click PDF report with totals, top products, a
regional breakdown and a monthly revenue chart.

Usage:
    python report.py sample_data/sales_2026.xlsx
    python report.py sales.csv -o monthly_report.pdf --title "Q4 Sales"
"""

import argparse
import sys
import tempfile
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no window needed
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.platypus import (  # noqa: E402
    Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

REQUIRED = ["date", "product", "region", "quantity", "unit_price"]


def load_sales(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path)
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    df["date"] = pd.to_datetime(df["date"])
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)
    df["revenue"] = df["quantity"] * df["unit_price"]
    return df


def summarize(df: pd.DataFrame) -> dict:
    by_month = df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
    return {
        "total_revenue": df["revenue"].sum(),
        "total_units": int(df["quantity"].sum()),
        "orders": len(df),
        "avg_order": df["revenue"].mean() if len(df) else 0,
        "period": f"{df['date'].min():%d %b %Y} – {df['date'].max():%d %b %Y}",
        "top_products": (df.groupby("product")[["quantity", "revenue"]].sum()
                         .sort_values("revenue", ascending=False).head(5)),
        "by_region": df.groupby("region")["revenue"].sum().sort_values(ascending=False),
        "by_month": by_month,
    }


def money(x: float) -> str:
    return f"${x:,.2f}"


def make_chart(by_month: pd.Series, out_png: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 3))
    labels = [p.strftime("%b") for p in by_month.index]
    ax.bar(labels, by_month.values, color="#2E6BD8")
    ax.set_title("Monthly revenue")
    ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:.0f}k")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def table(data, col_widths):
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E6BD8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F5FB")]),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#C8D0E0")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def build_pdf(s: dict, out_pdf: Path, title: str) -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out_pdf), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.5 * cm)
    story = [
        Paragraph(title, styles["Title"]),
        Paragraph(f"Period: {s['period']} · Generated {date.today():%d %b %Y}", styles["Normal"]),
        Spacer(1, 0.5 * cm),
        table([["Total revenue", "Units sold", "Orders", "Avg. order"],
               [money(s["total_revenue"]), f"{s['total_units']:,}",
                f"{s['orders']:,}", money(s["avg_order"])]],
              [4.25 * cm] * 4),
        Spacer(1, 0.5 * cm),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "chart.png"
        make_chart(s["by_month"], png)
        story.append(Image(str(png), width=17 * cm, height=7.3 * cm))
        story.append(Spacer(1, 0.4 * cm))

        story.append(Paragraph("Top 5 products", styles["Heading2"]))
        rows = [["Product", "Units", "Revenue"]]
        rows += [[p, f"{int(r.quantity):,}", money(r.revenue)]
                 for p, r in s["top_products"].iterrows()]
        story.append(table(rows, [9 * cm, 3 * cm, 5 * cm]))

        story.append(Paragraph("Revenue by region", styles["Heading2"]))
        total = s["total_revenue"] or 1
        rows = [["Region", "Share", "Revenue"]]
        rows += [[reg, f"{rev / total:.0%}", money(rev)] for reg, rev in s["by_region"].items()]
        story.append(table(rows, [9 * cm, 3 * cm, 5 * cm]))

        doc.build(story)  # must run while the chart file still exists


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Create a PDF sales report from Excel/CSV.")
    ap.add_argument("input", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--title", default="Sales Report")
    args = ap.parse_args(argv)
    if not args.input.exists():
        print(f"File not found: {args.input}")
        return 1
    out = args.output or args.input.with_suffix(".pdf")
    summary = summarize(load_sales(args.input))
    build_pdf(summary, out, args.title)
    print(f"Report saved to {out}")
    print(f"  Revenue: {money(summary['total_revenue'])} from {summary['orders']} orders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
