from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
REPORTS = Path("reports")

reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
products = pd.read_csv(RAW / "olist_products_dataset.csv")
translations = pd.read_csv(
    RAW / "product_category_name_translation.csv"
)

print("\n1. REVIEW DUPLICATE INVESTIGATION")
print("=" * 55)

duplicate_mask = reviews.duplicated(
    subset=["review_id"], keep=False
)

duplicate_reviews = reviews[duplicate_mask].sort_values("review_id")

print("Total review records:", len(reviews))
print("Rows with repeated review IDs:", duplicate_mask.sum())
print("Unique duplicated review IDs:",
      reviews.loc[duplicate_mask, "review_id"].nunique())

print("Exact duplicate rows:", reviews.duplicated().sum())

print("\nSample repeated review IDs:")
print(duplicate_reviews.head(15).to_string(index=False))

print("\n2. PRODUCT CATEGORY INVESTIGATION")
print("=" * 55)

missing_categories = products["product_category_name"].isna().sum()

print("Total products:", len(products))
print("Missing category values:", missing_categories)

translation_set = set(
    translations["product_category_name"].dropna()
)

non_null_categories = products[
    products["product_category_name"].notna()
]

untranslated = non_null_categories[
    ~non_null_categories["product_category_name"].isin(
        translation_set
    )
]

print("Untranslated product rows:", len(untranslated))
print("Untranslated unique categories:",
      untranslated["product_category_name"].nunique())

print("\nUntranslated category names and counts:")
print(
    untranslated["product_category_name"]
    .value_counts()
    .to_string()
)

print("\n3. DUPLICATE REVIEW DETAIL")
print("=" * 55)

review_counts = (
    reviews.groupby("review_id")
    .agg(
        row_count=("order_id", "size"),
        unique_orders=("order_id", "nunique"),
        unique_scores=("review_score", "nunique")
    )
    .query("row_count > 1")
)

print(review_counts.head(15).to_string())

REPORTS.mkdir(exist_ok=True, parents=True)

duplicate_reviews.to_csv(
    REPORTS / "duplicate_review_records.csv",
    index=False
)

untranslated.to_csv(
    REPORTS / "untranslated_product_categories.csv",
    index=False
)

review_counts.to_csv(
    REPORTS / "duplicate_review_summary.csv"
)

print("\nInvestigation reports saved in reports/")
print("INVESTIGATION COMPLETED")
