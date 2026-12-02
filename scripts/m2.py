"""Module 2 — Summarize the Signal."""

MODULE = {
    "id": "m2",
    "slug": "summarize-the-signal",
    "number": 2,
    "title": "Summarize the Signal",
    "domain": "E-commerce",
    "datasetId": "ecommerce",
    "summary": "Aggregation is a promise about grain. Keep the promise, and the summary means something.",
    "outcomes": [
        "Choose the grain of a summary before writing GROUP BY.",
        "Build rates with explicit numerators and denominators.",
        "Move between line-level, order-level, and category-level views without double counting.",
    ],
    "lessons": [
        {
            "id": "m2-sql-group",
            "slug": "sql-group-aggregate-compare",
            "moduleId": "m2",
            "route": "sql",
            "title": "Group, aggregate, compare",
            "estimatedMinutes": 10,
            "objectives": [
                "Use GROUP BY without losing the grain of the question.",
                "Recognize when a join has changed the denominator.",
            ],
            "contentMd": """## A summary is a promise

When you write `GROUP BY category`, you promise that one row in the result represents one category. Every column must either be part of that promise or be an aggregate.

```sql
SELECT
  p.category,
  SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue,
  SUM(oi.quantity) AS units
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.category;
```

### The join trap

`order_items` is at line-item grain. Joining `products` is safe because one product matches one product. Joining a table with multiple rows per product is not: it would multiply revenue.

Before you aggregate, ask:

1. What is one row before the join?
2. What is one row after the join?
3. Did the join add rows or columns?

### Filter before you sum

A cancelled order should not contribute revenue. A pending order should not contribute units. Put those exclusions in `WHERE`, not in a comment.

### Checkpoint

You join `orders` to `order_items` and then to `products`. Revenue doubles. What is the most likely cause?""",
            "codeExample": """SELECT
  p.category,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  SUM(oi.quantity) AS units
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC;""",
            "checkpoint": "The join probably matched more than one row per order item, multiplying the line revenue.",
            "relatedProblemSlug": "revenue-by-category",
        },
        {
            "id": "m2-sql-having",
            "slug": "sql-having-and-conditional-metrics",
            "moduleId": "m2",
            "route": "sql",
            "title": "HAVING and conditional metrics",
            "estimatedMinutes": 12,
            "objectives": [
                "Filter groups with HAVING after aggregation.",
                "Build rates and conditional counts with FILTER or CASE.",
            ],
            "contentMd": """## WHERE filters rows. HAVING filters groups.

```sql
SELECT channel, COUNT(*) AS orders
FROM orders
WHERE status = 'completed'
GROUP BY channel
HAVING COUNT(*) >= 20;
```

`WHERE` runs before grouping. `HAVING` runs after. A condition on an aggregate belongs in `HAVING`.

### Rates need two numbers

A rate is not a column. It is a fraction you construct:

```sql
ROUND(
  COUNT(*) FILTER (WHERE status = 'returned') * 1.0
  / COUNT(*),
  4
) AS return_rate
```

`FILTER` is readable and keeps the denominator explicit. `CASE WHEN` works too:

```sql
SUM(CASE WHEN status = 'returned' THEN 1 ELSE 0 END) * 1.0 / COUNT(*)
```

### Small denominators lie

A channel with 2 orders and 1 return has a 50% return rate. It is not a 50% return problem. Add a minimum volume threshold to the group before you rank it.

### Checkpoint

Why does `WHERE COUNT(*) > 20` fail, while `HAVING COUNT(*) > 20` works?""",
            "codeExample": """SELECT
  channel,
  COUNT(*) AS orders,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'returned') * 1.0 / COUNT(*),
    4
  ) AS return_rate
FROM orders
WHERE order_date >= DATE '2025-01-01'
GROUP BY channel
HAVING COUNT(*) >= 20
ORDER BY return_rate DESC;""",
            "checkpoint": "WHERE cannot see aggregates because grouping has not happened yet. HAVING operates on the grouped result.",
            "relatedProblemSlug": "aov-by-channel",
        },
        {
            "id": "m2-pd-group",
            "slug": "pandas-groupby-without-mystery",
            "moduleId": "m2",
            "route": "pandas",
            "title": "groupby without mystery",
            "estimatedMinutes": 10,
            "objectives": [
                "Use named aggregations and explicit output columns.",
                "Keep the index from becoming a silent bug.",
            ],
            "contentMd": """## groupby is a split-apply-combine

```python
summary = (
    df.groupby("category", as_index=False)
      .agg(revenue=("line_revenue", "sum"), units=("quantity", "sum"))
)
```

`as_index=False` keeps the grouping column as a normal column. That is usually what you want before a merge or a chart.

### Name the output

Named aggregation makes the result readable and stable:

```python
.agg(
    orders=("order_id", "nunique"),
    aov=("order_revenue", "mean"),
)
```

Without names, pandas may produce a MultiIndex or duplicate column names that break the next step.

### The double-count trap

If you join line items to orders and then count `order_id`, you count lines, not orders. Use `nunique()` or aggregate to order level first.

```python
# Wrong if df is at line-item grain
df.groupby("channel")["order_id"].count()

# Right
df.groupby("channel")["order_id"].nunique()
```

### Checkpoint

You group by channel and count rows. The result says 6,000 orders, but the orders table has 3,000. What happened?""",
            "codeExample": """order_revenue = (
    line_items.groupby(["order_id", "channel"], as_index=False)["line_revenue"]
              .sum()
)
result = (
    order_revenue.groupby("channel", as_index=False)
                 .agg(orders=("order_id", "count"), aov=("line_revenue", "mean"))
)
result["aov"] = result["aov"].round(2)""",
            "checkpoint": "The DataFrame is at line-item grain, so counting order_id counts line items. Aggregate to order grain first.",
            "relatedProblemSlug": "return-rate-by-product",
        },
        {
            "id": "m2-pd-reshape",
            "slug": "pandas-rates-crosstabs-pivots",
            "moduleId": "m2",
            "route": "pandas",
            "title": "Rates, crosstabs, and pivots",
            "estimatedMinutes": 12,
            "objectives": [
                "Move between long and wide summaries.",
                "Build a rate table with explicit denominators.",
                "Use cut and pivot_table for categorical analysis.",
            ],
            "contentMd": """## Three ways to see the same summary

### Long

```python
long = df.groupby(["category", "channel"], as_index=False)["revenue"].sum()
```

### Wide

```python
wide = long.pivot(index="category", columns="channel", values="revenue")
```

### Rate table

```python
rates = (
    df.groupby("product_id", as_index=False)
      .agg(units_sold=("quantity", "sum"),
           units_returned=("returned_units", "sum"))
)
rates["return_rate"] = rates["units_returned"] / rates["units_sold"]
```

A pivot is a presentation choice, not a different analysis. The grain is still category × channel.

### Buckets

```python
df["discount_band"] = pd.cut(
    df["discount"],
    bins=[-0.001, 0, 0.10, 0.20, 1.0],
    labels=["0%", "1-10%", "11-20%", "21%+"],
    include_lowest=True,
)
```

Check the boundaries with `value_counts()` before you trust the chart.

### Checkpoint

You pivot revenue by category and channel. What is one row of the result? What is one cell?""",
            "codeExample": """df["discount_band"] = pd.cut(
    df["discount"],
    bins=[-0.001, 0, 0.10, 0.20, 1.0],
    labels=["0%", "1-10%", "11-20%", "21%+"],
    include_lowest=True,
)
result = (
    df.groupby("discount_band", as_index=False, observed=True)
      .agg(orders=("order_id", "nunique"),
           revenue=("line_revenue", "sum"))
)""",
            "checkpoint": "One row is a category; one cell is the revenue for that category and channel. The grain is still a pair.",
            "relatedProblemSlug": "discount-bands",
        },
    ],
    "problems": [
        {
            "id": "p2-01",
            "slug": "revenue-by-category",
            "moduleId": "m2",
            "number": 1,
            "title": "Where the revenue comes from",
            "datasetId": "ecommerce",
            "difficulty": "foundation",
            "estimatedMinutes": 12,
            "briefMd": """The merchandising team wants to know which categories actually pay the bills. Revenue means completed orders only, after discount.

The order table has cancellations, returns, and pending orders. Do not let them into the number.""",
            "questionMd": "For completed orders in 2025, what is total revenue and units sold by product category?",
            "deliverableMd": "One row per category with `category`, `revenue` (two decimals), and `units`, sorted by revenue descending.",
            "constraints": [
                "Completed orders only.",
                "Order dates in 2025.",
                "Revenue = quantity × unit_price × (1 − discount).",
                "Join products to get the category.",
            ],
            "tablesUsed": ["orders", "order_items", "products"],
            "starter": {
                "sql": """SELECT p.category,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  SUM(oi.quantity) AS units
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
-- filter to completed 2025 orders
GROUP BY p.category
ORDER BY revenue DESC, p.category;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
products = pd.read_csv("/data/products.csv")

merged = order_items.merge(orders, on="order_id").merge(products, on="product_id")
merged["line_revenue"] = merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])

result = merged.groupby("category", as_index=False).agg(
    revenue=("line_revenue", "sum"),
    units=("quantity", "sum"),
)""",
            },
            "hints": [
                "Filter orders before summing line revenue.",
                "Line revenue is quantity times unit price times one minus discount.",
                "Join products after order items so each line gets exactly one category.",
            ],
            "sql": """SELECT
  p.category,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  SUM(oi.quantity) AS units
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
  AND o.order_date >= DATE '2025-01-01'
  AND o.order_date < DATE '2026-01-01'
GROUP BY p.category
ORDER BY revenue DESC, p.category;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
products = pd.read_csv("/data/products.csv")

merged = order_items.merge(orders, on="order_id").merge(products, on="product_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()
merged["line_revenue"] = (
    merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
)

result = merged.groupby("category", as_index=False).agg(
    revenue=("line_revenue", "sum"),
    units=("quantity", "sum"),
)
result["revenue"] = result["revenue"].round(2)
result = result[["category", "revenue", "units"]].sort_values(
    ["revenue", "category"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "Revenue is calculated at line-item grain, filtered to completed 2025 orders, then summed by category. The join to products is one-to-one, so it does not multiply rows.",
            "readoutPrompt": "Write one sentence naming the top category and its share of the total. Then name one reason the ranking could change next quarter.",
            "readoutRubric": [
                "Cites category revenue or rank",
                "Uses completed-order revenue",
                "Names a plausible limitation or risk",
            ],
            "chartHint": "Horizontal bar chart: category by revenue, sorted descending.",
            "skills": ["aggregation", "revenue", "grain"],
            "ordered": True,
        },
        {
            "id": "p2-02",
            "slug": "aov-by-channel",
            "moduleId": "m2",
            "number": 2,
            "title": "Average order value by channel",
            "datasetId": "ecommerce",
            "difficulty": "working",
            "estimatedMinutes": 16,
            "briefMd": """The growth team is comparing web, mobile, marketplace, and store. They want average order value, but small channels can look extreme by accident.

Only completed 2025 orders count, and a channel needs at least 20 orders to make the cut.""",
            "questionMd": "What is the average order value by channel for completed 2025 orders, among channels with at least 20 orders?",
            "deliverableMd": "One row per channel with `channel`, `orders`, and `aov` (two decimals), sorted by AOV descending.",
            "constraints": [
                "Completed orders only.",
                "Order dates in 2025.",
                "AOV is total order revenue divided by number of orders.",
                "Exclude channels with fewer than 20 orders.",
            ],
            "tablesUsed": ["orders", "order_items"],
            "starter": {
                "sql": """SELECT o.channel,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(AVG(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS aov
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY o.channel
ORDER BY aov DESC;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
merged = order_items.merge(orders, on="order_id")
merged["line_revenue"] = merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])

result = merged.groupby("channel", as_index=False).agg(
    orders=("order_id", "nunique"),
    aov=("line_revenue", "mean"),
)""",
            },
            "hints": [
                "AOV is revenue per order, not average line revenue.",
                "Aggregate line items to order revenue first, then average across orders.",
                "Add a HAVING or boolean filter for at least 20 orders.",
            ],
            "sql": """WITH order_revenue AS (
  SELECT
    o.order_id,
    o.channel,
    SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.status = 'completed'
    AND o.order_date >= DATE '2025-01-01'
    AND o.order_date < DATE '2026-01-01'
  GROUP BY o.order_id, o.channel
)
SELECT
  channel,
  COUNT(*) AS orders,
  ROUND(SUM(revenue) / COUNT(*), 2) AS aov
FROM order_revenue
GROUP BY channel
HAVING COUNT(*) >= 20
ORDER BY aov DESC, channel;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")

merged = order_items.merge(orders, on="order_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()
merged["line_revenue"] = (
    merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
)

order_rev = merged.groupby(["order_id", "channel"], as_index=False)[
    "line_revenue"
].sum()

result = order_rev.groupby("channel", as_index=False).agg(
    orders=("order_id", "count"),
    aov=("line_revenue", "mean"),
)
result["aov"] = result["aov"].round(2)
result = result[result["orders"] >= 20]
result = result[["channel", "orders", "aov"]].sort_values(
    ["aov", "channel"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "AOV is computed at order grain. Averaging line revenue would understate channels with more items per order. The minimum-volume filter prevents tiny samples from dominating the ranking.",
            "readoutPrompt": "Write one sentence comparing the top two channels and one reason AOV alone does not tell you which channel is healthier.",
            "readoutRubric": [
                "Cites AOV and order counts",
                "Distinguishes AOV from profitability",
                "Mentions the minimum-volume rule",
            ],
            "chartHint": "Bar chart: channel by aov, with order counts as labels.",
            "skills": ["ratios", "having", "grain"],
            "ordered": True,
        },
        {
            "id": "p2-03",
            "slug": "return-rate-by-product",
            "moduleId": "m2",
            "number": 3,
            "title": "The return-rate shortlist",
            "datasetId": "ecommerce",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """Customer support is fielding complaints about a handful of products. The merchandising lead wants a shortlist of products with the highest return rates, but only products with enough sales to make the rate meaningful.

Returned units are the quantities on returned line items. Use sold units from completed 2025 orders.""",
            "questionMd": "Which 10 products have the highest return rate among products with at least 20 units sold in 2025?",
            "deliverableMd": "Ten rows with `product_name`, `units_sold`, `units_returned`, and `return_rate` (four decimals), highest rate first, then product name.",
            "constraints": [
                "Completed 2025 orders only.",
                "Returned units = quantity on returned order items.",
                "At least 20 units sold to qualify.",
                "Return exactly 10 rows.",
            ],
            "tablesUsed": ["orders", "order_items", "products", "returns"],
            "starter": {
                "sql": """SELECT p.product_name,
  SUM(oi.quantity) AS units_sold,
  0 AS units_returned,
  0 AS return_rate
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.product_name
ORDER BY return_rate DESC
LIMIT 10;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
products = pd.read_csv("/data/products.csv")
returns = pd.read_csv("/data/returns.csv", parse_dates=["returned_at"])

merged = order_items.merge(orders, on="order_id")
sold = merged.groupby("product_id", as_index=False).agg(
    units_sold=("quantity", "sum")
)
result = sold.merge(products[["product_id", "product_name"]], on="product_id")""",
            },
            "hints": [
                "Build sold units and returned units separately before joining them.",
                "A returned line item should not be counted twice.",
                "Filter to sold units of at least 20 before ranking.",
            ],
            "sql": """WITH sold AS (
  SELECT oi.product_id, SUM(oi.quantity) AS units_sold
  FROM order_items oi
  JOIN orders o ON o.order_id = oi.order_id
  WHERE o.status = 'completed'
    AND o.order_date >= DATE '2025-01-01'
    AND o.order_date < DATE '2026-01-01'
  GROUP BY oi.product_id
),
returned AS (
  SELECT oi.product_id, SUM(oi.quantity) AS units_returned
  FROM returns r
  JOIN order_items oi ON oi.order_item_id = r.order_item_id
  JOIN orders o ON o.order_id = oi.order_id
  WHERE o.status = 'completed'
    AND o.order_date >= DATE '2025-01-01'
    AND o.order_date < DATE '2026-01-01'
  GROUP BY oi.product_id
)
SELECT
  p.product_name,
  s.units_sold,
  COALESCE(r.units_returned, 0) AS units_returned,
  ROUND(COALESCE(r.units_returned, 0) * 1.0 / s.units_sold, 4) AS return_rate
FROM sold s
JOIN products p ON p.product_id = s.product_id
LEFT JOIN returned r ON r.product_id = s.product_id
WHERE s.units_sold >= 20
ORDER BY return_rate DESC, p.product_name ASC
LIMIT 10;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
products = pd.read_csv("/data/products.csv")
returns = pd.read_csv("/data/returns.csv", parse_dates=["returned_at"])

merged = order_items.merge(orders, on="order_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()

sold = merged.groupby("product_id", as_index=False).agg(
    units_sold=("quantity", "sum")
)
returned = returns.merge(
    merged[["order_item_id", "product_id", "quantity"]], on="order_item_id"
)
returned = returned.groupby("product_id", as_index=False).agg(
    units_returned=("quantity", "sum")
)

result = sold.merge(
    products[["product_id", "product_name"]], on="product_id"
).merge(returned, on="product_id", how="left")
result["units_returned"] = result["units_returned"].fillna(0).astype(int)
result = result[result["units_sold"] >= 20].copy()
result["return_rate"] = (
    result["units_returned"] / result["units_sold"]
).round(4)
result = result[
    ["product_name", "units_sold", "units_returned", "return_rate"]
].sort_values(
    ["return_rate", "product_name"], ascending=[False, True]
).head(10).reset_index(drop=True)""",
            "explanation": "Sold and returned units are built at product grain before they are combined. Counting return rows instead of returned quantities would produce a different rate.",
            "readoutPrompt": "Write one sentence naming the worst product and one operational question support should ask before changing the listing.",
            "readoutRubric": [
                "Cites a return rate and units sold",
                "Avoids blaming the product without evidence",
                "Suggests a concrete follow-up",
            ],
            "chartHint": "Bar chart: product_name by return_rate, with units_sold as a label or secondary column.",
            "skills": ["rates", "ranking", "quality"],
            "ordered": True,
        },
        {
            "id": "p2-04",
            "slug": "monthly-revenue",
            "moduleId": "m2",
            "number": 4,
            "title": "The 2025 revenue line",
            "datasetId": "ecommerce",
            "difficulty": "foundation",
            "estimatedMinutes": 14,
            "briefMd": """The finance team wants a clean monthly revenue line for 2025, with order count and AOV. They will use it in a board memo, so the months must be complete and comparable.""",
            "questionMd": "What were monthly revenue, completed orders, and AOV in 2025?",
            "deliverableMd": "One row per month with `month`, `revenue` (two decimals), `orders`, and `aov` (two decimals), sorted chronologically.",
            "constraints": [
                "Completed orders only.",
                "2025 only.",
                "Month is the first day of the month.",
                "AOV is monthly revenue divided by monthly orders.",
            ],
            "tablesUsed": ["orders", "order_items"],
            "starter": {
                "sql": """SELECT DATE_TRUNC('month', o.order_date)::DATE AS month,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  COUNT(DISTINCT o.order_id) AS orders,
  0 AS aov
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY 1
ORDER BY 1;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
merged = order_items.merge(orders, on="order_id")
merged["line_revenue"] = merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
merged["month"] = merged["order_date"].dt.to_period("M").dt.to_timestamp()

result = merged.groupby("month", as_index=False).agg(
    revenue=("line_revenue", "sum"),
    orders=("order_id", "nunique"),
)""",
            },
            "hints": [
                "Filter to completed 2025 orders before grouping.",
                "In SQL, truncate the order date to month and cast to date. In pandas, use the period accessor.",
                "AOV is revenue divided by orders, not average line revenue.",
            ],
            "sql": """SELECT
  DATE_TRUNC('month', o.order_date)::DATE AS month,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(
    SUM(oi.quantity * oi.unit_price * (1 - oi.discount))
    / COUNT(DISTINCT o.order_id),
    2
  ) AS aov
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
  AND o.order_date >= DATE '2025-01-01'
  AND o.order_date < DATE '2026-01-01'
GROUP BY 1
ORDER BY 1;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")

merged = order_items.merge(orders, on="order_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()
merged["line_revenue"] = (
    merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
)
merged["month"] = merged["order_date"].dt.to_period("M").dt.to_timestamp()

result = merged.groupby("month", as_index=False).agg(
    revenue=("line_revenue", "sum"),
    orders=("order_id", "nunique"),
)
result["revenue"] = result["revenue"].round(2)
result["aov"] = (result["revenue"] / result["orders"]).round(2)
result = result[["month", "revenue", "orders", "aov"]].sort_values(
    "month"
).reset_index(drop=True)""",
            "explanation": "The query aggregates line items to completed monthly revenue and counts distinct orders. AOV is computed from the monthly totals, so it is weighted by order size rather than an average of averages.",
            "readoutPrompt": "Write one sentence describing the trend and one month that deserves a follow-up question.",
            "readoutRubric": [
                "Cites at least two months",
                "Describes direction, not just a number",
                "Names a specific follow-up",
            ],
            "chartHint": "Line chart: month by revenue; add a second line for AOV only if the scales are compatible.",
            "skills": ["date-buckets", "aggregation", "trends"],
            "ordered": True,
        },
        {
            "id": "p2-05",
            "slug": "discount-bands",
            "moduleId": "m2",
            "number": 5,
            "title": "The discount question",
            "datasetId": "ecommerce",
            "difficulty": "stretch",
            "estimatedMinutes": 22,
            "briefMd": """The commercial team is debating whether deeper discounts are buying volume or just giving away margin. They want the revenue and order picture by discount band, not a single correlation.

Bands: 0%, 1–10%, 11–20%, and 21%+.""",
            "questionMd": "For completed 2025 orders, how do orders, revenue, AOV, and average discount differ across discount bands?",
            "deliverableMd": "One row per band with `discount_band`, `orders`, `revenue` (two decimals), `aov` (two decimals), and `avg_discount` (four decimals), in band order.",
            "constraints": [
                "Completed 2025 orders only.",
                "Assign the band at line-item level.",
                "AOV is revenue divided by distinct orders in the band.",
                "Use the band order 0%, 1-10%, 11-20%, 21%+.",
            ],
            "tablesUsed": ["orders", "order_items"],
            "starter": {
                "sql": """SELECT oi.discount AS discount_band,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  0 AS aov,
  ROUND(AVG(oi.discount), 4) AS avg_discount
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY oi.discount
ORDER BY oi.discount;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
merged = order_items.merge(orders, on="order_id")
merged["line_revenue"] = merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])

result = merged.groupby("discount", as_index=False).agg(
    orders=("order_id", "nunique"),
    revenue=("line_revenue", "sum"),
)""",
            },
            "hints": [
                "Create the band before grouping. Do not group by the raw discount.",
                "Use CASE in SQL and pd.cut in pandas, and check the boundaries.",
                "AOV is revenue divided by distinct orders, not average line revenue.",
            ],
            "sql": """SELECT
  CASE
    WHEN oi.discount = 0 THEN '0%'
    WHEN oi.discount <= 0.10 THEN '1-10%'
    WHEN oi.discount <= 0.20 THEN '11-20%'
    ELSE '21%+'
  END AS discount_band,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  ROUND(
    SUM(oi.quantity * oi.unit_price * (1 - oi.discount))
    / COUNT(DISTINCT o.order_id),
    2
  ) AS aov,
  ROUND(AVG(oi.discount), 4) AS avg_discount
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
  AND o.order_date >= DATE '2025-01-01'
  AND o.order_date < DATE '2026-01-01'
GROUP BY 1
ORDER BY CASE
  WHEN discount_band = '0%' THEN 1
  WHEN discount_band = '1-10%' THEN 2
  WHEN discount_band = '11-20%' THEN 3
  ELSE 4
END;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")

merged = order_items.merge(orders, on="order_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()
merged["line_revenue"] = (
    merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
)

bins = [-0.001, 0, 0.10, 0.20, 1.0]
labels = ["0%", "1-10%", "11-20%", "21%+"]
merged["discount_band"] = pd.cut(
    merged["discount"], bins=bins, labels=labels, include_lowest=True
)

result = merged.groupby(
    "discount_band", as_index=False, observed=True
).agg(
    orders=("order_id", "nunique"),
    revenue=("line_revenue", "sum"),
    avg_discount=("discount", "mean"),
)
result["revenue"] = result["revenue"].round(2)
result["aov"] = (result["revenue"] / result["orders"]).round(2)
result["avg_discount"] = result["avg_discount"].round(4)
result["discount_band"] = result["discount_band"].astype(str)
order = {label: i for i, label in enumerate(labels)}
result = result[
    ["discount_band", "orders", "revenue", "aov", "avg_discount"]
].sort_values("discount_band", key=lambda s: s.map(order)).reset_index(drop=True)""",
            "explanation": "The band is created at line-item level, then orders, revenue, and average discount are aggregated. Distinct order counting prevents an order with multiple discounted lines from being counted more than once.",
            "readoutPrompt": "Write a recommendation to the commercial team. Say what the band data supports and what it cannot prove about discount depth.",
            "readoutRubric": [
                "Compares bands with numbers",
                "Separates correlation from causation",
                "Makes a concrete recommendation",
            ],
            "chartHint": "Bar chart: discount_band by revenue, with AOV as a second small multiple. Do not put three unrelated scales on one axis.",
            "skills": ["bucketing", "conditional-metrics", "interpretation"],
            "ordered": True,
        },
        {
            "id": "p2-06",
            "slug": "customer-concentration",
            "moduleId": "m2",
            "number": 6,
            "title": "Too much depends on too few",
            "datasetId": "ecommerce",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """The founder is worried that a small number of customers account for a large share of revenue. The finance team wants the top ten customers and their share of 2025 completed revenue.

Share is calculated against the total completed revenue across all customers, not just the top ten.""",
            "questionMd": "Who are the top 10 customers by 2025 completed revenue, and what share of total revenue does each represent?",
            "deliverableMd": "Ten rows with `customer_id`, `revenue` (two decimals), and `share` (four decimals), highest revenue first.",
            "constraints": [
                "Completed 2025 orders only.",
                "Revenue at line-item level after discount.",
                "Share denominator is all customers' completed 2025 revenue.",
                "Return exactly 10 rows.",
            ],
            "tablesUsed": ["orders", "order_items"],
            "starter": {
                "sql": """SELECT o.customer_id,
  ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue,
  0 AS share
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY o.customer_id
ORDER BY revenue DESC
LIMIT 10;""",
                "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")
merged = order_items.merge(orders, on="order_id")
merged["line_revenue"] = merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])

customer_rev = merged.groupby("customer_id", as_index=False)["line_revenue"].sum()
result = customer_rev.sort_values("line_revenue", ascending=False).head(10)""",
            },
            "hints": [
                "Aggregate revenue to customer grain first.",
                "Calculate the total across all customers before taking the top ten.",
                "A window function or a separate total CTE avoids losing the denominator when you limit rows.",
            ],
            "sql": """WITH customer_revenue AS (
  SELECT
    o.customer_id,
    SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) AS revenue
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.status = 'completed'
    AND o.order_date >= DATE '2025-01-01'
    AND o.order_date < DATE '2026-01-01'
  GROUP BY o.customer_id
),
total AS (
  SELECT SUM(revenue) AS total_revenue FROM customer_revenue
)
SELECT
  customer_id,
  ROUND(revenue, 2) AS revenue,
  ROUND(revenue / (SELECT total_revenue FROM total), 4) AS share
FROM customer_revenue
ORDER BY revenue DESC, customer_id
LIMIT 10;""",
            "pandas": """import pandas as pd

orders = pd.read_csv("/data/orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("/data/order_items.csv")

merged = order_items.merge(orders, on="order_id")
merged = merged[
    (merged["status"] == "completed")
    & (merged["order_date"] >= pd.Timestamp("2025-01-01"))
    & (merged["order_date"] < pd.Timestamp("2026-01-01"))
].copy()
merged["line_revenue"] = (
    merged["quantity"] * merged["unit_price"] * (1 - merged["discount"])
)

customer_rev = merged.groupby("customer_id", as_index=False)[
    "line_revenue"
].sum().rename(columns={"line_revenue": "revenue"})
total = customer_rev["revenue"].sum()
customer_rev["share"] = (customer_rev["revenue"] / total).round(4)
customer_rev["revenue"] = customer_rev["revenue"].round(2)

result = customer_rev[["customer_id", "revenue", "share"]].sort_values(
    ["revenue", "customer_id"], ascending=[False, True]
).head(10).reset_index(drop=True)""",
            "explanation": "The total is calculated before limiting. If the denominator were recalculated after the top ten, every share would be inflated to sum to 100% of the top ten rather than the whole customer base.",
            "readoutPrompt": "Write one sentence on concentration risk and one action the founder could take without overreacting to a single month.",
            "readoutRubric": [
                "Cites the top customer's share",
                "Distinguishes concentration from dependence",
                "Suggests a measured next step",
            ],
            "chartHint": "Bar chart: top 10 customers by revenue; a cumulative share line could be added, but keep the denominator visible.",
            "skills": ["ranking", "share-of-total", "risk"],
            "ordered": True,
        },
    ],
}
