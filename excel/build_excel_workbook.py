import csv
import re
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "excel" / "ecommerce_business_intelligence.xlsx"

reports = [
    ("Overall KPIs", "reports/sql/overall_kpis.csv"),
    ("Monthly Sales", "reports/sql/monthly_sales.csv"),
    ("Category Performance", "reports/sql/category_performance.csv"),
    ("Customer Repeat", "reports/sql/customer_repeat_purchase.csv"),
    ("Payment Analysis", "reports/sql/payment_method_analysis.csv"),
    ("Delivery Performance", "reports/sql/delivery_performance.csv"),
    ("Revenue Growth", "reports/sql/monthly_revenue_growth.csv"),
    ("Order Summary", "reports/sql/order_summary.csv"),
    ("KPI Validation", "reports/kpi_validation/overall_kpi_validation.csv"),
    ("Monthly KPI Check", "reports/kpi_validation/monthly_revenue_validation.csv"),
    ("Order Status Check", "reports/kpi_validation/order_status_validation.csv"),
]

wb = Workbook()
guide = wb.active
guide.title = "Workbook Guide"

# Workbook guide
guide["A1"] = "E-COMMERCE BUSINESS INTELLIGENCE"
guide["A1"].font = Font(size=18, bold=True, color="FFFFFF")
guide["A1"].fill = PatternFill("solid", fgColor="17365D")
guide.merge_cells("A1:C1")

guide["A3"] = "Purpose"
guide["B3"] = "Business analysis and KPI validation using SQL-generated reports."
guide["A4"] = "Project"
guide["B4"] = "E-commerce Business Intelligence & Customer Analytics"
guide["A6"] = "Worksheet"
guide["B6"] = "Source CSV"
guide["C6"] = "What it contains"

descriptions = {
    "Overall KPIs": "High-level business performance metrics",
    "Monthly Sales": "Monthly sales and order performance",
    "Category Performance": "Product category performance",
    "Customer Repeat": "One-time and repeat customer analysis",
    "Payment Analysis": "Payment method performance",
    "Delivery Performance": "Delivery and lateness metrics",
    "Revenue Growth": "Month-over-month revenue trends",
    "Order Summary": "Order-level business summary",
    "KPI Validation": "Overall KPI reconciliation",
    "Monthly KPI Check": "Monthly revenue validation",
    "Order Status Check": "Order status validation",
}

for cell in guide[6]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E78")

loaded = []

for sheet_name, relative_path in reports:
    source = ROOT / relative_path
    if not source.exists():
        print(f"SKIPPED - source not found: {relative_path}")
        continue

    with source.open("r", newline="", encoding="utf-8-sig") as file:
        rows = list(csv.reader(file))

    if not rows:
        print(f"SKIPPED - empty CSV: {relative_path}")
        continue

    ws = wb.create_sheet(sheet_name)
    ws["A1"] = sheet_name.upper()
    ws["A1"].font = Font(size=15, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor="17365D")
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(1, len(rows[0])))

    ws["A2"] = f"Source: {relative_path}"
    ws["A2"].font = Font(italic=True, color="666666")

    for row in rows:
        ws.append(row)

    header_row = 3
    for cell in ws[header_row]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="center")

    ws.freeze_panes = "A4"
    ws.auto_filter.ref = f"A3:{get_column_letter(ws.max_column)}{ws.max_row}"

    # Create a filterable Excel table when data rows exist
    if ws.max_row > header_row:
        safe_name = re.sub(r"[^A-Za-z0-9]", "", sheet_name)
        table = Table(
            displayName=f"Table{safe_name}",
            ref=f"A3:{get_column_letter(ws.max_column)}{ws.max_row}"
        )
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )
        ws.add_table(table)

    # Set readable column widths
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        values = [
            str(ws.cell(row, col).value or "")
            for row in range(3, min(ws.max_row, 100) + 1)
        ]
        width = max([len(str(ws.cell(3, col).value or ""))] + [len(v) for v in values])
        ws.column_dimensions[letter].width = min(max(width + 3, 13), 32)

    ws.sheet_view.showGridLines = False
    loaded.append((sheet_name, relative_path))
    print(f"ADDED: {sheet_name}")

# Add worksheet navigation guide
for row_number, (sheet_name, relative_path) in enumerate(loaded, start=7):
    guide.cell(row_number, 1, sheet_name)
    guide.cell(row_number, 1).hyperlink = f"#'{sheet_name}'!A1"
    guide.cell(row_number, 1).style = "Hyperlink"
    guide.cell(row_number, 2, relative_path)
    guide.cell(row_number, 3, descriptions.get(sheet_name, "Business analysis report"))

guide.column_dimensions["A"].width = 25
guide.column_dimensions["B"].width = 52
guide.column_dimensions["C"].width = 48
guide.freeze_panes = "A7"
guide.sheet_view.showGridLines = False

for row in guide.iter_rows(min_row=3, max_row=6 + len(loaded), max_col=3):
    for cell in row:
        cell.alignment = Alignment(vertical="top", wrap_text=True)

wb.save(OUTPUT)
print("\nEXCEL WORKBOOK CREATED")
print(f"File: {OUTPUT}")
print(f"Worksheets created: {len(loaded) + 1}")
