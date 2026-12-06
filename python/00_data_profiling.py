from pathlib import Path
import pandas as pd

raw_dir = Path("data/raw")
report_dir = Path("reports")
report_dir.mkdir(exist_ok=True, parents=True)

files = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

summary = []
report = ["# Data Profiling Report", ""]

print("\nE-COMMERCE DATASET PROFILING")
print("=" * 60)

for filename in files:
    path = raw_dir / filename

    if not path.exists():
        print(f"\nMISSING: {filename}")
        continue

    df = pd.read_csv(path, low_memory=False)

    rows, columns = df.shape
    duplicates = int(df.duplicated().sum())
    missing = int(df.isna().sum().sum())
    percentage = round(missing / (rows * columns) * 100, 2) if rows * columns else 0

    print(f"\nTABLE: {filename}")
    print(f"Rows: {rows:,}")
    print(f"Columns: {columns}")
    print(f"Duplicates: {duplicates:,}")
    print(f"Missing cells: {missing:,}")
    print(f"Missing percentage: {percentage}%")
    print("Columns:", list(df.columns))

    summary.append({
        "file_name": filename,
        "rows": rows,
        "columns": columns,
        "duplicates": duplicates,
        "missing_cells": missing,
        "missing_percentage": percentage
    })

    report.extend([
        f"## {filename}",
        f"- Rows: {rows:,}",
        f"- Columns: {columns}",
        f"- Duplicate rows: {duplicates:,}",
        f"- Missing cells: {missing:,}",
        f"- Missing percentage: {percentage}%",
        "",
        "| Column | Data type | Missing values |",
        "|---|---|---:|"
    ])

    for col in df.columns:
        report.append(
            f"| {col} | {df[col].dtype} | {df[col].isna().sum()} |"
        )

    report.append("")

if summary:
    pd.DataFrame(summary).to_csv(
        report_dir / "data_profile_summary.csv", index=False
    )
    (report_dir / "data_profile.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

print("\n" + "=" * 60)
print(f"SUCCESSFULLY PROFILED: {len(summary)}/9 TABLES")
print("Reports saved inside reports/")
print("=" * 60)
