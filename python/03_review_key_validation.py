from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True, parents=True)

reviews = pd.read_csv(
    RAW / "olist_order_reviews_dataset.csv"
)

print("\nREVIEW KEY VALIDATION")
print("=" * 60)

# Test review_id alone
print("\n1. REVIEW ID UNIQUENESS")
print("Total rows:", len(reviews))
print("Unique review IDs:", reviews["review_id"].nunique())
print(
    "Repeated review ID rows:",
    reviews.duplicated("review_id", keep=False).sum()
)

# Test the combination of review_id and order_id
print("\n2. COMPOSITE KEY VALIDATION")

composite = ["review_id", "order_id"]

print(
    "Duplicate review_id + order_id pairs:",
    reviews.duplicated(composite).sum()
)

print(
    "Missing review IDs:",
    reviews["review_id"].isna().sum()
)

print(
    "Missing order IDs:",
    reviews["order_id"].isna().sum()
)

# Examine whether repeated IDs have conflicting information
print("\n3. REPEATED REVIEW ID CONFLICTS")

repeated = reviews[
    reviews.duplicated("review_id", keep=False)
].copy()

conflict_columns = [
    "order_id",
    "review_score",
    "review_comment_title",
    "review_comment_message",
]

conflicts = (
    repeated.groupby("review_id")[conflict_columns]
    .nunique(dropna=False)
)

conflicts["has_conflict"] = conflicts.gt(1).any(axis=1)

print("Repeated review IDs:", len(conflicts))
print(
    "Repeated IDs with conflicting information:",
    conflicts["has_conflict"].sum()
)

# Save results
repeated.to_csv(
    REPORTS / "repeated_review_id_details.csv",
    index=False
)

conflicts.to_csv(
    REPORTS / "review_id_conflict_analysis.csv"
)

print("\nReports saved in reports/")
print("REVIEW KEY VALIDATION COMPLETED")
