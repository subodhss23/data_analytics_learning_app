"""Module 3 — Join the Story."""

MODULE = {
    "id": "m3",
    "slug": "join-the-story",
    "number": 3,
    "title": "Join the Story",
    "domain": "Payments risk",
    "datasetId": "payments_risk",
    "summary": "Joins are relationships. If you cannot state the key and the expected row count, the join is a guess.",
    "outcomes": [
        "Choose join types from the relationship, not from habit.",
        "Detect and prevent row multiplication.",
        "Use anti-joins and validation to prove what is missing.",
    ],
    "lessons": [
        {
            "id": "m3-sql-join",
            "slug": "sql-joins-are-relationships",
            "moduleId": "m3",
            "route": "sql",
            "title": "Joins are relationships",
            "estimatedMinutes": 12,
            "objectives": [
                "Choose the join type from the business relationship.",
                "Check row counts before and after a join to catch fan-out.",
            ],
            "contentMd": """## A join is a claim about a relationship

Before you write `JOIN`, finish this sentence: **one row on the left matches ___ rows on the right.**

If the answer is “more than one,” the join will multiply the left side. That may be correct for line items, and catastrophic for revenue.

### The four joins you need

| Join | Keeps | Use when |
|---|---|---|
| `INNER JOIN` | Matches on both sides | You only want relationships that exist |
| `LEFT JOIN` | All left rows | You want every customer, even those without transactions |
| `RIGHT JOIN` | All right rows | Rare; usually rewrite as a left join |
| `FULL OUTER JOIN` | Everything | Reconciliation and missing-key audits |

### The count check

```sql
SELECT COUNT(*) FROM transactions;                 -- 8,000
SELECT COUNT(*) FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id;  -- should still be 8,000
```

If the joined count is higher, the merchants table has duplicate merchant IDs, or the key is not what you think.

### Aggregating after a join

If the join multiplies rows, `SUM(amount)` multiplies too. Aggregate before the join, use `COUNT(DISTINCT ...)`, or fix the key.

### Checkpoint

You join transactions to chargebacks. A transaction can have one chargeback. What should happen to the row count?""",
            "codeExample": """SELECT COUNT(*) AS before_rows FROM transactions;

SELECT COUNT(*) AS after_rows
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id;

SELECT m.category, SUM(t.amount) AS volume
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
WHERE t.status = 'captured'
GROUP BY m.category;""",
            "checkpoint": "The row count should stay the same if every transaction matches at most one chargeback and every chargeback has a transaction.",
            "relatedProblemSlug": "merchant-category-volume",
        },
        {
            "id": "m3-sql-cte",
            "slug": "sql-ctes-and-anti-joins",
            "moduleId": "m3",
            "route": "sql",
            "title": "CTEs and anti-joins",
            "estimatedMinutes": 12,
            "objectives": [
                "Break a multi-step question into named CTEs.",
                "Find missing relationships with NOT EXISTS or a left join.",
            ],
            "contentMd": """## Name the steps

A CTE lets you name an intermediate result. That name is documentation and a debugging boundary.

```sql
WITH captured AS (
  SELECT * FROM transactions WHERE status = 'captured'
),
chargeback_customers AS (
  SELECT DISTINCT t.customer_id
  FROM captured t
  JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
)
SELECT ...
```

### The anti-join

You want customers with **no** chargeback. There are two readable patterns:

```sql
-- NOT EXISTS
SELECT c.*
FROM customers c
WHERE NOT EXISTS (
  SELECT 1
  FROM transactions t
  JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
  WHERE t.customer_id = c.customer_id
);
```

```sql
-- LEFT JOIN + NULL
SELECT c.*
FROM customers c
LEFT JOIN chargeback_customers cc ON cc.customer_id = c.customer_id
WHERE cc.customer_id IS NULL;
```

Both work. `NOT EXISTS` usually communicates intent more directly.

### The NULL trap

`NOT IN (subquery)` returns no rows if the subquery contains a NULL. Prefer `NOT EXISTS` or filter nulls explicitly.

### Checkpoint

Why is `WHERE cb.chargeback_id IS NULL` only correct after a `LEFT JOIN`, not after an `INNER JOIN`?""",
            "codeExample": """WITH chargeback_customers AS (
  SELECT DISTINCT t.customer_id
  FROM transactions t
  JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
)
SELECT c.segment, COUNT(*) AS customers_without_chargeback
FROM customers c
LEFT JOIN chargeback_customers cc ON cc.customer_id = c.customer_id
WHERE cc.customer_id IS NULL
GROUP BY c.segment;""",
            "checkpoint": "An INNER JOIN drops customers with no match, so the NULL condition can never be true. The LEFT JOIN preserves them.",
            "relatedProblemSlug": "no-chargeback-customers",
        },
        {
            "id": "m3-pd-merge",
            "slug": "pandas-merge-with-validation",
            "moduleId": "m3",
            "route": "pandas",
            "title": "Merge with validation",
            "estimatedMinutes": 12,
            "objectives": [
                "Use validate= and indicator= to make merges explicit.",
                "Detect duplicate keys before they multiply rows.",
            ],
            "contentMd": """## merge is a join with a paper trail

```python
merged = transactions.merge(
    merchants[["merchant_id", "category"]],
    on="merchant_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)
```

`validate="many_to_one"` says: many transactions may match one merchant. If the right side has duplicate merchant IDs, pandas raises instead of silently duplicating rows.

### Check the keys first

```python
merchants["merchant_id"].duplicated().sum()
transactions["transaction_id"].duplicated().sum()
```

### Check the row count

```python
print(len(transactions), len(merged))
```

If the right side is unique and the join is many-to-one, the row count should not change.

### Read the indicator

```python
merged["_merge"].value_counts()
```

This tells you whether the left join found a match for every row. A large `left_only` count is a data-quality finding, not a nuisance.

### Checkpoint

You merge orders to customers and the row count grows by 12. What are the two most likely causes?""",
            "codeExample": """merged = transactions.merge(
    merchants[["merchant_id", "category"]],
    on="merchant_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)
print(merged["_merge"].value_counts())
print(len(transactions), len(merged))""",
            "checkpoint": "Duplicate customer IDs on the right, or a many-to-many key that matches more than one row on both sides.",
            "relatedProblemSlug": "chargeback-rate-category",
        },
        {
            "id": "m3-pd-enrich",
            "slug": "pandas-reshape-and-enrich",
            "moduleId": "m3",
            "route": "pandas",
            "title": "Reshape and enrich",
            "estimatedMinutes": 12,
            "objectives": [
                "Add dimensions without changing the grain of the analysis.",
                "Aggregate before joining when the relationship is one-to-many.",
            ],
            "contentMd": """## Enrichment should add columns, not rows

A dimension table should be one row per key. When it is, a merge adds columns and leaves the grain alone.

```python
enriched = transactions.merge(
    merchants[["merchant_id", "category"]],
    on="merchant_id",
    how="left",
    validate="many_to_one",
)
```

### Aggregate before you attach

If you need a customer-level metric, aggregate first:

```python
customer_activity = (
    transactions.query("status == 'captured'")
    .groupby("customer_id", as_index=False)
    .agg(transactions=("transaction_id", "count"),
         total_spend=("amount", "sum"))
)
enriched = customer_activity.merge(customers, on="customer_id", how="left")
```

The result is one row per customer. If you merge transactions to customers first and then aggregate, you may still get the right answer, but the intermediate table is ambiguous.

### Keep a row-count log

```python
print("before", len(df), "after", len(enriched))
```

In a notebook, this is your seatbelt.

### Checkpoint

You need revenue by merchant category. Should you aggregate transactions first, or after joining merchants? Why?""",
            "codeExample": """captured = transactions[transactions["status"] == "captured"]

by_category = (
    captured.merge(
        merchants[["merchant_id", "category"]],
        on="merchant_id",
        how="left",
        validate="many_to_one",
    )
    .groupby("category", as_index=False)
    .agg(transactions=("transaction_id", "count"),
         volume=("amount", "sum"))
)""",
            "checkpoint": "Either can work if the join is many-to-one, but aggregating after the validated join is simpler because the dimension is guaranteed unique.",
            "relatedProblemSlug": "high-value-customers",
        },
    ],
    "problems": [
        {
            "id": "p3-01",
            "slug": "merchant-category-volume",
            "moduleId": "m3",
            "number": 1,
            "title": "The category book",
            "datasetId": "payments_risk",
            "difficulty": "foundation",
            "estimatedMinutes": 14,
            "briefMd": """The payments team wants a category-level view of captured volume for 2025. Transactions carry a merchant ID; the category lives in the merchant table.

This is the first join in the payments case. Keep the transaction grain intact.""",
            "questionMd": "For captured 2025 transactions, what are transaction count and total volume by merchant category?",
            "deliverableMd": "One row per category with `category`, `transactions`, and `volume` (two decimals), sorted by volume descending.",
            "constraints": [
                "Captured transactions only.",
                "Created in 2025.",
                "Use the merchant category, not a transaction category.",
                "Do not multiply transactions by duplicate merchant rows.",
            ],
            "tablesUsed": ["transactions", "merchants"],
            "starter": {
                "sql": """SELECT m.category,
  COUNT(t.transaction_id) AS transactions,
  ROUND(SUM(t.amount), 2) AS volume
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
-- add the captured filter
GROUP BY m.category
ORDER BY volume DESC;""",
                "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])
merged = transactions.merge(merchants[["merchant_id", "category"]], on="merchant_id")

result = merged.groupby("category", as_index=False).agg(
    transactions=("transaction_id", "count"),
    volume=("amount", "sum"),
)""",
            },
            "hints": [
                "Filter to captured 2025 transactions before aggregating.",
                "Check that merchant_id is unique in the merchants table.",
                "Volume is the sum of transaction amount, not a count of merchants.",
            ],
            "sql": """SELECT
  m.category,
  COUNT(t.transaction_id) AS transactions,
  ROUND(SUM(t.amount), 2) AS volume
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
WHERE t.status = 'captured'
  AND t.created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND t.created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY m.category
ORDER BY volume DESC, m.category;""",
            "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])

merged = transactions.merge(
    merchants[["merchant_id", "category"]],
    on="merchant_id",
    how="left",
    validate="many_to_one",
)
merged = merged[
    (merged["status"] == "captured")
    & (merged["created_at"] >= pd.Timestamp("2025-01-01"))
    & (merged["created_at"] < pd.Timestamp("2026-01-01"))
]

result = merged.groupby("category", as_index=False).agg(
    transactions=("transaction_id", "count"),
    volume=("amount", "sum"),
)
result["volume"] = result["volume"].round(2)
result = result[["category", "transactions", "volume"]].sort_values(
    ["volume", "category"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The join is many transactions to one merchant, so the transaction grain is preserved. Counting transaction IDs and summing amounts after the join gives the category book.",
            "readoutPrompt": "Write one sentence naming the largest category by volume and one reason volume is not the same as risk.",
            "readoutRubric": [
                "Cites volume and transactions",
                "Distinguishes volume from risk",
                "Names one follow-up question",
            ],
            "chartHint": "Bar chart: category by volume, sorted descending.",
            "skills": ["joins", "aggregation", "revenue"],
            "ordered": True,
        },
        {
            "id": "p3-02",
            "slug": "no-chargeback-customers",
            "moduleId": "m3",
            "number": 2,
            "title": "The clean customers",
            "datasetId": "payments_risk",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """Risk wants to understand the clean side of the book: customers who have never had a chargeback. The question is an anti-join, not a filter on a chargeback column, because most customers have no chargeback row at all.""",
            "questionMd": "How many customers have never had a chargeback, by segment?",
            "deliverableMd": "One row per segment with `segment` and `customers_without_chargeback`, sorted by segment.",
            "constraints": [
                "A customer is clean if none of their transactions has a chargeback.",
                "Count each customer once.",
                "Include customers with no transactions.",
            ],
            "tablesUsed": ["customers", "transactions", "chargebacks"],
            "starter": {
                "sql": """SELECT c.segment, COUNT(*) AS customers_without_chargeback
FROM customers c
-- find the clean customers before counting
GROUP BY c.segment
ORDER BY c.segment;""",
                "pandas": """import pandas as pd

customers = pd.read_csv("/data/customers.csv", parse_dates=["signup_date"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

result = customers.groupby("segment", as_index=False).agg(
    customers_without_chargeback=("customer_id", "nunique")
)""",
            },
            "hints": [
                "Start from the full customer list, not from transactions.",
                "Find the customers who do have a chargeback, then exclude them.",
                "A LEFT JOIN and a NOT EXISTS produce the same anti-join; choose the one you can explain.",
            ],
            "sql": """SELECT
  c.segment,
  COUNT(*) AS customers_without_chargeback
FROM customers c
WHERE NOT EXISTS (
  SELECT 1
  FROM transactions t
  JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
  WHERE t.customer_id = c.customer_id
)
GROUP BY c.segment
ORDER BY c.segment;""",
            "pandas": """import pandas as pd

customers = pd.read_csv("/data/customers.csv", parse_dates=["signup_date"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

with_cb = transactions.merge(
    chargebacks[["transaction_id"]], on="transaction_id"
)
clean = customers[~customers["customer_id"].isin(with_cb["customer_id"])]

result = clean.groupby("segment", as_index=False).agg(
    customers_without_chargeback=("customer_id", "nunique")
).sort_values("segment").reset_index(drop=True)""",
            "explanation": "The anti-join preserves customers who never appear in the chargeback path. Starting from transactions would silently drop customers with no transactions at all.",
            "readoutPrompt": "Write one sentence about what the clean-customer count does and does not tell risk about future behavior.",
            "readoutRubric": [
                "Cites the clean count",
                "Separates absence of chargebacks from low risk",
                "Suggests a useful follow-up",
            ],
            "chartHint": "Bar chart: segment by customers_without_chargeback.",
            "skills": ["anti-joins", "segmentation"],
            "ordered": True,
        },
        {
            "id": "p3-03",
            "slug": "chargeback-rate-category",
            "moduleId": "m3",
            "number": 3,
            "title": "Chargeback rate by category",
            "datasetId": "payments_risk",
            "difficulty": "working",
            "estimatedMinutes": 20,
            "briefMd": """A category with a high chargeback rate may need stricter onboarding, better merchant support, or a different risk threshold. But a category with only a handful of transactions can look dangerous by accident.

Use captured 2025 transactions and require at least 50 transactions in a category.""",
            "questionMd": "Which merchant categories have the highest chargeback rates among categories with at least 50 captured transactions?",
            "deliverableMd": "One row per qualifying category with `category`, `transactions`, `chargebacks`, and `chargeback_rate` (four decimals), highest rate first.",
            "constraints": [
                "Captured 2025 transactions only.",
                "Rate = chargebacks / transactions.",
                "At least 50 captured transactions per category.",
                "A transaction can have at most one chargeback.",
            ],
            "tablesUsed": ["transactions", "merchants", "chargebacks"],
            "starter": {
                "sql": """SELECT m.category,
  COUNT(t.transaction_id) AS transactions,
  COUNT(cb.chargeback_id) AS chargebacks,
  ROUND(COUNT(cb.chargeback_id) * 1.0 / COUNT(t.transaction_id), 4) AS chargeback_rate
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
LEFT JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
-- add the captured filter and the minimum-volume rule
GROUP BY m.category
ORDER BY chargeback_rate DESC;""",
                "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

merged = transactions.merge(
    merchants[["merchant_id", "category"]], on="merchant_id"
).merge(chargebacks[["transaction_id", "chargeback_id"]], on="transaction_id", how="left")

result = merged.groupby("category", as_index=False).agg(
    transactions=("transaction_id", "nunique"),
    chargebacks=("chargeback_id", "nunique"),
)""",
            },
            "hints": [
                "Use a LEFT JOIN so transactions without chargebacks stay in the denominator.",
                "Count distinct transactions and chargebacks to avoid join duplication.",
                "Filter categories after aggregation with HAVING.",
            ],
            "sql": """SELECT
  m.category,
  COUNT(DISTINCT t.transaction_id) AS transactions,
  COUNT(DISTINCT cb.chargeback_id) AS chargebacks,
  ROUND(
    COUNT(DISTINCT cb.chargeback_id) * 1.0
    / COUNT(DISTINCT t.transaction_id),
    4
  ) AS chargeback_rate
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
LEFT JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
WHERE t.status = 'captured'
  AND t.created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND t.created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY m.category
HAVING COUNT(DISTINCT t.transaction_id) >= 50
ORDER BY chargeback_rate DESC, m.category;""",
            "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

merged = transactions.merge(
    merchants[["merchant_id", "category"]], on="merchant_id"
).merge(
    chargebacks[["transaction_id", "chargeback_id"]],
    on="transaction_id",
    how="left",
)
merged = merged[
    (merged["status"] == "captured")
    & (merged["created_at"] >= pd.Timestamp("2025-01-01"))
    & (merged["created_at"] < pd.Timestamp("2026-01-01"))
]

result = merged.groupby("category", as_index=False).agg(
    transactions=("transaction_id", "nunique"),
    chargebacks=("chargeback_id", "nunique"),
)
result["chargeback_rate"] = (
    result["chargebacks"] / result["transactions"]
).round(4)
result = result[result["transactions"] >= 50]
result = result[
    ["category", "transactions", "chargebacks", "chargeback_rate"]
].sort_values(
    ["chargeback_rate", "category"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The LEFT JOIN keeps transactions without chargebacks in the denominator. Distinct counts protect against duplicates on either side. The minimum-volume filter keeps the rate interpretable.",
            "readoutPrompt": "Write one sentence naming the highest-risk qualifying category and one operational action that follows from it.",
            "readoutRubric": [
                "Cites a rate and a denominator",
                "Names a specific action",
                "Does not generalize from a small sample",
            ],
            "chartHint": "Bar chart: category by chargeback_rate, with transaction counts as labels.",
            "skills": ["joins", "rates", "having"],
            "ordered": True,
        },
        {
            "id": "p3-04",
            "slug": "payment-method-volume",
            "moduleId": "m3",
            "number": 4,
            "title": "How customers pay",
            "datasetId": "payments_risk",
            "difficulty": "foundation",
            "estimatedMinutes": 12,
            "briefMd": """The payments team wants a monthly view of captured volume by payment method. This is a time-bucketed summary, not a join problem, but it uses the same transaction grain.""",
            "questionMd": "For captured 2025 transactions, what are transaction count and volume by month and payment method?",
            "deliverableMd": "One row per month and payment method with `month`, `payment_method`, `transactions`, and `volume` (two decimals), sorted by month then method.",
            "constraints": [
                "Captured transactions only.",
                "Created in 2025.",
                "Month is the first day of the month.",
            ],
            "tablesUsed": ["transactions"],
            "starter": {
                "sql": """SELECT payment_method,
  COUNT(*) AS transactions,
  ROUND(SUM(amount), 2) AS volume
FROM transactions
WHERE status = 'captured'
GROUP BY payment_method
ORDER BY volume DESC;""",
                "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
captured = transactions[transactions["status"] == "captured"].copy()
result = captured.groupby("payment_method", as_index=False).agg(
    transactions=("transaction_id", "count"),
    volume=("amount", "sum"),
)""",
            },
            "hints": [
                "Filter to captured transactions before grouping.",
                "Truncate created_at to month in SQL; use the period accessor in pandas.",
                "Sort by two keys so the output is deterministic.",
            ],
            "sql": """SELECT
  DATE_TRUNC('month', created_at)::DATE AS month,
  payment_method,
  COUNT(*) AS transactions,
  ROUND(SUM(amount), 2) AS volume
FROM transactions
WHERE status = 'captured'
  AND created_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND created_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY 1, 2
ORDER BY 1, 2;""",
            "pandas": """import pandas as pd

transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
captured = transactions[
    (transactions["status"] == "captured")
    & (transactions["created_at"] >= pd.Timestamp("2025-01-01"))
    & (transactions["created_at"] < pd.Timestamp("2026-01-01"))
].copy()
captured["month"] = captured["created_at"].dt.to_period("M").dt.to_timestamp()

result = captured.groupby(
    ["month", "payment_method"], as_index=False
).agg(
    transactions=("transaction_id", "count"),
    volume=("amount", "sum"),
)
result["volume"] = result["volume"].round(2)
result = result[["month", "payment_method", "transactions", "volume"]].sort_values(
    ["month", "payment_method"]
).reset_index(drop=True)""",
            "explanation": "The transaction grain is one row per transaction, so COUNT(*) counts transactions. Grouping by month and method produces a complete time series for each method.",
            "readoutPrompt": "Write one sentence about which payment method is growing and one caveat about reading mix from transaction counts.",
            "readoutRubric": [
                "Cites at least two months",
                "Distinguishes transaction count from volume",
                "Names a limitation",
            ],
            "chartHint": "Line chart: month by volume for each payment method. Use a small multiple if the scales differ.",
            "skills": ["date-buckets", "aggregation"],
            "ordered": True,
        },
        {
            "id": "p3-05",
            "slug": "high-value-customers",
            "moduleId": "m3",
            "number": 5,
            "title": "The high-value cohort",
            "datasetId": "payments_risk",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """The relationship team wants a list of high-value customers for a service review: at least five captured transactions and at least $5,000 in total captured spend in 2025.

Return the top 20 by total spend, with segment and risk tier attached.""",
            "questionMd": "Which customers made at least 5 captured transactions and spent at least $5,000 in 2025?",
            "deliverableMd": "Up to 20 rows with `customer_id`, `segment`, `risk_tier`, `transactions`, `total_spend` (two decimals), and `avg_ticket` (two decimals), highest spend first.",
            "constraints": [
                "Captured 2025 transactions only.",
                "At least 5 transactions.",
                "At least $5,000 total spend.",
                "One row per customer.",
            ],
            "tablesUsed": ["customers", "transactions"],
            "starter": {
                "sql": """SELECT t.customer_id,
  COUNT(*) AS transactions,
  ROUND(SUM(t.amount), 2) AS total_spend,
  ROUND(AVG(t.amount), 2) AS avg_ticket
FROM transactions t
WHERE t.status = 'captured'
GROUP BY t.customer_id
HAVING COUNT(*) >= 5 AND SUM(t.amount) >= 5000
ORDER BY total_spend DESC
LIMIT 20;""",
                "pandas": """import pandas as pd

customers = pd.read_csv("/data/customers.csv", parse_dates=["signup_date"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
captured = transactions[transactions["status"] == "captured"]

aggregated = captured.groupby("customer_id", as_index=False).agg(
    transactions=("transaction_id", "count"),
    total_spend=("amount", "sum"),
    avg_ticket=("amount", "mean"),
)
result = aggregated[aggregated["transactions"] >= 5]""",
            },
            "hints": [
                "Aggregate to customer grain before filtering on spend.",
                "Use HAVING for conditions on aggregates, not WHERE.",
                "Join the customer dimension after the aggregation to keep one row per customer.",
            ],
            "sql": """WITH customer_activity AS (
  SELECT
    t.customer_id,
    COUNT(*) AS transactions,
    SUM(t.amount) AS total_spend,
    AVG(t.amount) AS avg_ticket
  FROM transactions t
  WHERE t.status = 'captured'
    AND t.created_at >= TIMESTAMP '2025-01-01 00:00:00'
    AND t.created_at < TIMESTAMP '2026-01-01 00:00:00'
  GROUP BY t.customer_id
  HAVING COUNT(*) >= 5 AND SUM(t.amount) >= 5000
)
SELECT
  c.customer_id,
  c.segment,
  c.risk_tier,
  ca.transactions,
  ROUND(ca.total_spend, 2) AS total_spend,
  ROUND(ca.avg_ticket, 2) AS avg_ticket
FROM customer_activity ca
JOIN customers c ON c.customer_id = ca.customer_id
ORDER BY total_spend DESC, c.customer_id
LIMIT 20;""",
            "pandas": """import pandas as pd

customers = pd.read_csv("/data/customers.csv", parse_dates=["signup_date"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])

captured = transactions[
    (transactions["status"] == "captured")
    & (transactions["created_at"] >= pd.Timestamp("2025-01-01"))
    & (transactions["created_at"] < pd.Timestamp("2026-01-01"))
]

aggregated = captured.groupby("customer_id", as_index=False).agg(
    transactions=("transaction_id", "count"),
    total_spend=("amount", "sum"),
    avg_ticket=("amount", "mean"),
)
aggregated = aggregated[
    (aggregated["transactions"] >= 5) & (aggregated["total_spend"] >= 5000)
]

result = aggregated.merge(
    customers[["customer_id", "segment", "risk_tier"]], on="customer_id"
)
result["total_spend"] = result["total_spend"].round(2)
result["avg_ticket"] = result["avg_ticket"].round(2)
result = result[
    ["customer_id", "segment", "risk_tier", "transactions", "total_spend", "avg_ticket"]
].sort_values(
    ["total_spend", "customer_id"], ascending=[False, True]
).head(20).reset_index(drop=True)""",
            "explanation": "The aggregation creates one row per customer before the dimension join. The HAVING clause filters customers, not transactions, so a customer with five small transactions does not qualify on count alone.",
            "readoutPrompt": "Write one sentence about the high-value cohort and one risk of treating spend as the only measure of value.",
            "readoutRubric": [
                "Cites spend and transaction counts",
                "Distinguishes value from risk",
                "Names a concrete follow-up",
            ],
            "chartHint": "Scatter: transactions vs total_spend, with segment as color; table is also appropriate.",
            "skills": ["joins", "aggregation", "filtering"],
            "ordered": True,
            "numericTolerance": 0.02,
        },
        {
            "id": "p3-06",
            "slug": "merchant-risk-watchlist",
            "moduleId": "m3",
            "number": 6,
            "title": "The risk watchlist",
            "datasetId": "payments_risk",
            "difficulty": "stretch",
            "estimatedMinutes": 25,
            "briefMd": """Risk wants a merchant watchlist, not a category report. A merchant qualifies if it has at least 40 captured transactions in 2025 and a chargeback rate of at least 5%.

Return the 10 highest-rate qualifying merchants. This is a shortlist for human review, not a fraud verdict.""",
            "questionMd": "Which merchants have at least 40 captured 2025 transactions and a chargeback rate of at least 5%?",
            "deliverableMd": "Up to 10 rows with `merchant_name`, `category`, `transactions`, `volume` (two decimals), `chargebacks`, and `chargeback_rate` (four decimals), highest rate first.",
            "constraints": [
                "Captured 2025 transactions only.",
                "At least 40 transactions per merchant.",
                "Chargeback rate at least 5%.",
                "Return at most 10 rows.",
            ],
            "tablesUsed": ["merchants", "transactions", "chargebacks"],
            "starter": {
                "sql": """SELECT m.merchant_name,
  COUNT(t.transaction_id) AS transactions,
  ROUND(SUM(t.amount), 2) AS volume,
  COUNT(cb.chargeback_id) AS chargebacks,
  ROUND(COUNT(cb.chargeback_id) * 1.0 / COUNT(t.transaction_id), 4) AS chargeback_rate
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
LEFT JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
WHERE t.status = 'captured'
GROUP BY m.merchant_name, m.category
ORDER BY chargeback_rate DESC
LIMIT 10;""",
                "pandas": """import pandas as pd

merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

merged = transactions.merge(
    merchants[["merchant_id", "merchant_name", "category"]], on="merchant_id"
).merge(chargebacks[["transaction_id", "chargeback_id"]], on="transaction_id", how="left")
merged = merged[merged["status"] == "captured"]
result = merged.groupby(["merchant_name", "category"], as_index=False).agg(
    transactions=("transaction_id", "nunique"),
    volume=("amount", "sum"),
    chargebacks=("chargeback_id", "nunique"),
)""",
            },
            "hints": [
                "Build merchant activity first, then calculate the rate.",
                "Use a LEFT JOIN for chargebacks so merchants without chargebacks stay in the denominator.",
                "Apply both thresholds after aggregation, not before.",
            ],
            "sql": """WITH merchant_activity AS (
  SELECT
    t.merchant_id,
    COUNT(*) AS transactions,
    SUM(t.amount) AS volume,
    COUNT(cb.chargeback_id) AS chargebacks
  FROM transactions t
  LEFT JOIN chargebacks cb ON cb.transaction_id = t.transaction_id
  WHERE t.status = 'captured'
    AND t.created_at >= TIMESTAMP '2025-01-01 00:00:00'
    AND t.created_at < TIMESTAMP '2026-01-01 00:00:00'
  GROUP BY t.merchant_id
)
SELECT
  m.merchant_name,
  m.category,
  ma.transactions,
  ROUND(ma.volume, 2) AS volume,
  ma.chargebacks,
  ROUND(ma.chargebacks * 1.0 / ma.transactions, 4) AS chargeback_rate
FROM merchant_activity ma
JOIN merchants m ON m.merchant_id = ma.merchant_id
WHERE ma.transactions >= 40
  AND ma.chargebacks * 1.0 / ma.transactions >= 0.05
ORDER BY chargeback_rate DESC, m.merchant_name
LIMIT 10;""",
            "pandas": """import pandas as pd

merchants = pd.read_csv("/data/merchants.csv", parse_dates=["onboarded_at"])
transactions = pd.read_csv("/data/transactions.csv", parse_dates=["created_at"])
chargebacks = pd.read_csv("/data/chargebacks.csv", parse_dates=["opened_at"])

captured = transactions[
    (transactions["status"] == "captured")
    & (transactions["created_at"] >= pd.Timestamp("2025-01-01"))
    & (transactions["created_at"] < pd.Timestamp("2026-01-01"))
]

activity = captured.groupby("merchant_id", as_index=False).agg(
    transactions=("transaction_id", "count"),
    volume=("amount", "sum"),
)
cb_by_tx = chargebacks.groupby("transaction_id", as_index=False).agg(
    chargebacks=("chargeback_id", "count")
)
cb_by_tx = cb_by_tx.merge(
    captured[["transaction_id", "merchant_id"]], on="transaction_id"
)
cb_by_merchant = cb_by_tx.groupby("merchant_id", as_index=False).agg(
    chargebacks=("chargebacks", "sum")
)

activity = activity.merge(cb_by_merchant, on="merchant_id", how="left")
activity["chargebacks"] = activity["chargebacks"].fillna(0).astype(int)
activity["chargeback_rate"] = (
    activity["chargebacks"] / activity["transactions"]
).round(4)
activity = activity[
    (activity["transactions"] >= 40) & (activity["chargeback_rate"] >= 0.05)
]

result = activity.merge(
    merchants[["merchant_id", "merchant_name", "category"]], on="merchant_id"
)
result["volume"] = result["volume"].round(2)
result = result[
    ["merchant_name", "category", "transactions", "volume", "chargebacks", "chargeback_rate"]
].sort_values(
    ["chargeback_rate", "merchant_name"], ascending=[False, True]
).head(10).reset_index(drop=True)""",
            "explanation": "Merchant activity is built at merchant grain before the dimension join. The rate thresholds are applied after aggregation, so a merchant is evaluated on its full 2025 book. The result is a review queue, not proof of fraud.",
            "readoutPrompt": "Write a two-sentence recommendation to risk: which merchants to review first, and what the watchlist cannot tell them.",
            "readoutRubric": [
                "Cites rate and transaction volume",
                "Names a specific review action",
                "States a limitation of the rate",
            ],
            "chartHint": "Scatter: transactions vs chargeback_rate, with category as color; label the top five merchants.",
            "skills": ["joins", "rates", "ranking", "judgment"],
            "ordered": True,
        },
    ],
}
