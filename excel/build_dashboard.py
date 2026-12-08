from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "excel" / "ecommerce_business_intelligence.xlsx"

wb = load_workbook(FILE)

if "Executive Dashboard" in wb.sheetnames:
    del wb["Executive Dashboard"]

ws = wb.create_sheet("Executive Dashboard", 0)
ws.sheet_view.showGridLines = False

# Theme
navy = "17365D"
blue = "1F4E78"
light_blue = "D9EAF7"
white = "FFFFFF"
grey = "666666"

# Dashboard title
ws.merge_cells("A1:L2")
ws["A1"] = "E-COMMERCE BUSINESS INTELLIGENCE DASHBOARD"
ws["A1"].font = Font(size=20, bold=True, color=white)
ws["A1"].fill = PatternFill("solid", fgColor=navy)
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")

ws.merge_cells("A3:L3")
ws["A3"] = "Executive overview | Sales | Customers | Payments | Delivery"
ws["A3"].font = Font(italic=True, color=grey)
ws["A3"].alignment = Alignment(horizontal="center")

# KPI cards
cards = [
    ("A5:C5", "A6:C8", "TOTAL ORDERS", "='Overall KPIs'!A4", "0"),
    ("D5:F5", "D6:F8", "DELIVERED ORDERS", "='Overall KPIs'!B4", "0"),
    ("G5:I5", "G6:I8", "TOTAL DELIVERED VALUE", "='Overall KPIs'!E4", '#,##0.00'),
    ("J5:L5", "J6:L8", "REPEAT CUSTOMER %", "='Customer Repeat'!D5", "0.0%"),
    ("A10:C10", "A11:C13", "LATE DELIVERY %", "='Delivery Performance'!F4", "0.0%"),
    ("D10:F10", "D11:F13", "AVG ORDER ITEM VALUE", "='Overall KPIs'!F4", '#,##0.00'),
]

for title_range, value_range, title, formula, fmt in cards:
    ws.merge_cells(title_range)
    ws.merge_cells(value_range)

    title_cell = ws[title_range.split(":")[0]]
    value_cell = ws[value_range.split(":")[0]]

    title_cell.value = title
    title_cell.font = Font(bold=True, color=white, size=10)
    title_cell.fill = PatternFill("solid", fgColor=blue)
    title_cell.alignment = Alignment(horizontal="center", vertical="center")

    value_cell.value = formula
    value_cell.number_format = fmt
    value_cell.font = Font(bold=True, color=navy, size=18)
    value_cell.fill = PatternFill("solid", fgColor=light_blue)
    value_cell.alignment = Alignment(horizontal="center", vertical="center")

# Chart 1: Monthly revenue
monthly = wb["Monthly Sales"]
chart1 = LineChart()
chart1.title = "Monthly Sales Trend"
chart1.y_axis.title = "Revenue"
chart1.x_axis.title = "Month"
chart1.height = 8
chart1.width = 15
data = Reference(monthly, min_col=5, min_row=3, max_row=monthly.max_row)
cats = Reference(monthly, min_col=1, min_row=4, max_row=monthly.max_row)
chart1.add_data(data, titles_from_data=True)
chart1.set_categories(cats)
chart1.legend = None
ws.add_chart(chart1, "A15")

# Chart 2: Category performance
category = wb["Category Performance"]
chart2 = BarChart()
chart2.type = "bar"
chart2.style = 10
chart2.title = "Revenue by Product Category"
chart2.x_axis.title = "Revenue"
chart2.y_axis.title = "Category"
chart2.height = 8
chart2.width = 15
data = Reference(category, min_col=6, min_row=3, max_row=category.max_row)
cats = Reference(category, min_col=1, min_row=4, max_row=category.max_row)
chart2.add_data(data, titles_from_data=True)
chart2.set_categories(cats)
chart2.legend = None
ws.add_chart(chart2, "G15")

# Chart 3: Customer segments
customers = wb["Customer Repeat"]
chart3 = DoughnutChart()
chart3.title = "Customer Segment Distribution"
chart3.height = 8
chart3.width = 12
data = Reference(customers, min_col=2, min_row=3, max_row=customers.max_row)
cats = Reference(customers, min_col=1, min_row=4, max_row=customers.max_row)
chart3.add_data(data, titles_from_data=True)
chart3.set_categories(cats)
chart3.dataLabels = DataLabelList()
chart3.dataLabels.showPercent = True
chart3.dataLabels.showLeaderLines = True
ws.add_chart(chart3, "A32")

# Chart 4: Payment method revenue
payments = wb["Payment Analysis"]
chart4 = BarChart()
chart4.title = "Revenue by Payment Method"
chart4.y_axis.title = "Payment Value"
chart4.x_axis.title = "Payment Method"
chart4.height = 8
chart4.width = 15
data = Reference(payments, min_col=4, min_row=3, max_row=payments.max_row)
cats = Reference(payments, min_col=1, min_row=4, max_row=payments.max_row)
chart4.add_data(data, titles_from_data=True)
chart4.set_categories(cats)
chart4.legend = None
ws.add_chart(chart4, "G32")

# Chart 5: Delivery performance
delivery = wb["Delivery Performance"]
chart5 = BarChart()
chart5.type = "col"
chart5.title = "Delivery Performance"
chart5.y_axis.title = "Number of Orders"
chart5.height = 8
chart5.width = 15
data = Reference(delivery, min_col=2, max_col=3, min_row=3, max_row=4)
cats = Reference(delivery, min_col=1, min_row=4, max_row=4)
chart5.add_data(data, titles_from_data=True)
chart5.set_categories(cats)
ws.add_chart(chart5, "A49")

# Dashboard notes
ws["G49"] = "DATA SOURCE"
ws["G49"].font = Font(bold=True, color=white)
ws["G49"].fill = PatternFill("solid", fgColor=blue)
ws.merge_cells("G49:L49")
ws["G50"] = "SQL-generated reports from the e-commerce analytics project."
ws.merge_cells("G50:L51")
ws["G50"].alignment = Alignment(wrap_text=True, vertical="top")

# Layout
for col in range(1, 13):
    ws.column_dimensions[get_column_letter(col)].width = 14

for row in [5, 10]:
    ws.row_dimensions[row].height = 24

for row in [6, 7, 8, 11, 12, 13]:
    ws.row_dimensions[row].height = 24

ws.freeze_panes = "A4"
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.outlinePr.summaryBelow = True

# Ask Excel to recalculate formulas when opened
try:
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
except Exception:
    pass

wb.save(FILE)
print("EXECUTIVE DASHBOARD CREATED")
print("Workbook:", FILE)
print("Charts added: 5")
print("KPI cards added: 6")
