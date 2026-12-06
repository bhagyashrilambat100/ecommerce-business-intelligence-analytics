from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True, parents=True)

reviews = pd.read_csv(
    RAW / "olist_order_reviews_dataset.csv"
)

# Exclude order_id: we are checking review content, not order relationships.
content_columns = [
    "review_score",
    "review_comment_title",
    "review_comment_message",
    "review_creation_date",
    "review_answer_timestamp",
]

repeated = reviews[
    reviews.duplicated("review_id", keep=False)
].copy()

analysis = (
    repeated.groupby("review_id")[content_columns]
    .nunique(dropna=False)
)

analysis["content_conflict"] = analysis.gt(1).any(axis=1)

print("\nREVIEW CONTENT VALIDATION")
print("=" * 55)
print("Repeated review IDs:", len(analysis))
print(
    "IDs with different review content:",
    int(analysis["content_conflict"].sum())
)
print(
    "IDs with identical review content:",
    int((~analysis["content_conflict"]).sum())
)

print("\nConflict breakdown:")
print(
    analysis["content_conflict"].value_counts().to_string()
)

analysis.to_csv(
    REPORTS / "review_content_validation.csv"
)

print("\nReport saved: reports/review_content_validation.csv")
print("REVIEW CONTENT VALIDATION COMPLETED")
