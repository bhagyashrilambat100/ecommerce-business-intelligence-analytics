
# Data Quality Assessment Report

## 1. Project Overview

Dataset: Brazilian E-Commerce Public Dataset by Olist

Objective:
Assess data completeness, uniqueness, consistency, and
referential integrity before performing business analysis.

## 2. Data Profiling Summary

Nine source tables were profiled.

Checks performed:
- Row and column counts
- Missing values
- Duplicate records
- Primary key validation
- Foreign key validation
- Category translation consistency

## 3. Key Findings

### Finding 1: Repeated Review IDs

Investigation results:
- Total review records: 99,224
- Rows with repeated review IDs: 1,603
- Unique repeated review IDs: 789
- Duplicate review_id + order_id pairs: 0
- Repeated IDs with conflicting review content: 0

Interpretation:
Repeated review IDs were observed, but the investigated
records had identical review content. Review ID uniqueness
should not be assumed without further investigation.

### Finding 2: Missing Product Categories

Investigation results:
- Total products: 32,951
- Missing product category values: 610
- Untranslated product rows: 13

Interpretation:
Some product records have incomplete category information.
Untranslated category names require separate handling.

### Finding 3: Referential Integrity

Foreign key relationships were checked between:
- Orders and customers
- Order items and orders
- Order items and products
- Order items and sellers
- Payments and orders
- Reviews and orders

See reports/relationship_validation.csv for detailed results.

## 4. Data Treatment Plan

| Issue | Proposed treatment |
|---|---|
| Missing product categories | Label as Unknown for analysis |
| Untranslated categories | Preserve original values and investigate |
| Repeated review IDs | Retain until record grain is confirmed |
| Missing values | Handle according to business meaning |
| Invalid relationships | Investigate before excluding records |

## 5. Business Impact

Poor data quality can affect:
- Product category performance
- Customer experience analysis
- Review analysis
- Sales reporting
- Management decisions

## 6. Conclusion

Data profiling and validation were performed before
business analysis. Identified data quality issues are
documented so that subsequent SQL analysis and dashboard
results can be interpreted appropriately.
