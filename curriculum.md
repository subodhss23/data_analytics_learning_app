# Curriculum — Query & Frame

**Promise:** In 10–12 weeks, at roughly 30 minutes a day, a learner with working SQL and pandas knowledge can produce job-ready analysis work: define a question, shape the data, build a defensible result, visualize it, and write a recommendation.

**Structure:** 6 modules · 24 lessons · 36 problems · 2 portfolio projects · 6 datasets · 2 routes.

---

## 1. Who this is for

The curriculum assumes the learner can already:

- Write a `SELECT` with `WHERE`, `GROUP BY`, and `ORDER BY`.
- Load a CSV with `pd.read_csv` and filter a DataFrame.
- Understand rows, columns, joins, and basic aggregates.
- Use a code editor and run code.

It does not assume they can:

- Choose the right grain for a question.
- Define a metric that survives scrutiny.
- Join tables without fan-out.
- Work with dates, cohorts, or windows confidently.
- Explain a result to a stakeholder.
- Build a portfolio that proves their judgment.

---

## 2. Learning model

### 2.1 The loop

```text
FRAME → INSPECT → ATTEMPT → RUN → COMPARE → REVISE → VISUALIZE → READOUT → EVIDENCE
```

Every problem follows the loop. Lessons teach the pattern behind the next step; problems force the learner to use it.

### 2.2 Two routes

| Route | What it trains | What it is good for |
|---|---|---|
| **SQL** | Set-based thinking, joins, aggregation, windows, warehouse fluency | Most analyst jobs, interviews, large data |
| **pandas** | DataFrame thinking, transformation, reproducibility, notebooks | Exploration, automation, Python-heavy teams |

The route is a lens. Each problem can be solved in either route. A learner earns **dual proof** by solving the same brief both ways, then can open a side-by-side comparison of the code, verification state, and readouts.

### 2.3 Cognitive load

Each module introduces **one new analytical idea** and **one new tool pattern**, then varies the context. Problems are 10–35 minutes. Lessons are 6–12 minutes. A module is 2.5–3.5 hours of focused work.

### 2.4 Spaced practice

Every module begins with a 5-minute **warm frame** that reuses a pattern from two modules earlier. The desk recommends the warm frame before a new module when the learner has been away for more than five days.

### 2.5 Evidence

A learner earns evidence for:

- A completed lesson (knowledge).
- A solved problem in SQL (application).
- A solved problem in pandas (application).
- A passing readout (communication).
- A completed project (synthesis).
- Dual proof (range).

Evidence is shown on the progress page with the artifact that proves it.

---

## 3. Outcomes

By the end of the path, a learner can:

1. Turn an ambiguous business request into a precise analytical question.
2. Inspect a dataset and identify grain, keys, quality issues, and limits.
3. Define metrics with explicit numerators, denominators, filters, and time windows.
4. Write correct SQL using joins, CTEs, conditional aggregation, dates, and windows.
5. Write equivalent pandas using `merge`, `groupby`, `pivot_table`, datetime accessors, `rank`, `shift`, `cumsum`, and `rolling`.
6. Build a chart that supports a specific claim, with a title, annotation, and honest axis.
7. Write a concise readout: answer, evidence, interpretation, recommendation, caveat.
8. Produce two portfolio artifacts that demonstrate end-to-end analysis.
9. Explain trade-offs between SQL and pandas for a given task.
10. Review another analyst’s work for grain, denominator, and causal overreach.

---

## 4. Module map

| # | Module | Domain | Dataset | Core idea | Lessons | Problems |
|---|---|---|---|---|---|---|
| 01 | Frame the Question | SaaS growth | `saas_growth` | A metric is a definition, not a column | 4 | 6 |
| 02 | Summarize the Signal | E-commerce | `ecommerce` | Aggregation is only as good as its grain | 4 | 6 |
| 03 | Join the Story | Payments risk | `payments_risk` | Relationships are where analyses break | 4 | 6 |
| 04 | Follow Time | City services | `city_services` | Time changes the denominator | 4 | 6 |
| 05 | Compare and Rank | Marketing | `campaign_performance` | Comparison needs a fair frame | 4 | 6 |
| 06 | Communicate the Finding | Care operations | `care_operations` | A result is not a recommendation | 4 | 6 |

---

## 5. Lessons (24)

### Module 01 — Frame the Question

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m1-sql-shape` | SQL | The shape of a table | 8 | Read grain, keys, and data types before writing a query | `active-base` |
| `m1-sql-filter` | SQL | Filtering with a business definition | 10 | Translate “active” and “valid” into explicit predicates | `trial-conversion` |
| `m1-pd-inspect` | pandas | Load, inspect, trust | 8 | Profile a DataFrame and spot grain/quality problems | `data-quality` |
| `m1-pd-filter` | pandas | Masks that mean something | 10 | Build readable boolean filters and avoid silent null bugs | `march-active` |

**Module outcome:** The learner can state the grain, define a population, and defend a filter.

### Module 02 — Summarize the Signal

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m2-sql-group` | SQL | Group, aggregate, compare | 10 | Use `GROUP BY` without losing the grain | `revenue-by-category` |
| `m2-sql-having` | SQL | HAVING and conditional metrics | 12 | Filter groups and compute rates with `FILTER` | `aov-by-channel` |
| `m2-pd-group` | pandas | groupby without mystery | 10 | Use named aggregations and reset the index | `return-rate-by-product` |
| `m2-pd-reshape` | pandas | Rates, crosstabs, and pivots | 12 | Move between long, wide, and rate views | `discount-bands` |

**Module outcome:** The learner can build a summary table that answers a question at a stated grain.

### Module 03 — Join the Story

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m3-sql-join` | SQL | Joins are relationships | 12 | Choose join type and key; detect fan-out | `merchant-category-volume` |
| `m3-sql-cte` | SQL | CTEs and anti-joins | 12 | Build multi-step logic and find missing relationships | `no-chargeback-customers` |
| `m3-pd-merge` | pandas | Merge with validation | 12 | Use `validate=`, `indicator=`, and key checks | `chargeback-rate-category` |
| `m3-pd-enrich` | pandas | Reshape and enrich | 12 | Add dimensions, handle duplicates, keep grain | `high-value-customers` |

**Module outcome:** The learner can combine tables without inflating or losing rows.

### Module 04 — Follow Time

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m4-sql-time` | SQL | Time buckets and trends | 12 | Use `DATE_TRUNC`, intervals, and complete periods | `monthly-request-volume` |
| `m4-sql-sla` | SQL | Cohorts, SLA, and aging | 14 | Join targets and compute breach/age correctly | `sla-breach-rate` |
| `m4-pd-datetime` | pandas | Datetime is a skill | 12 | Parse, floor, extract, and window dates | `monthly-request-volume` |
| `m4-pd-rolling` | pandas | Resample, rolling, cohort | 14 | Build trends, rolling averages, and age buckets | `resolution-rolling` |

**Module outcome:** The learner can answer “over time” questions without broken periods or denominators.

### Module 05 — Compare and Rank

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m5-sql-window-1` | SQL | Window functions I: rank and row_number | 14 | Rank within groups and pick the top row correctly | `top-campaign-per-channel` |
| `m5-sql-window-2` | SQL | Window functions II: lag, running totals, share | 14 | Compute deltas, cumulative values, and share of total | `wow-spend-change` |
| `m5-pd-rank` | pandas | Rank, shift, cumsum | 14 | Reproduce ranking and running calculations | `best-day-per-channel` |
| `m5-pd-transform` | pandas | Groupby transform and rolling | 14 | Compute within-group metrics without losing rows | `weekly-conversion-rate` |

**Module outcome:** The learner can compare fairly and explain what the ranking hides.

### Module 06 — Communicate the Finding

| ID | Route | Lesson | Minutes | Objective | Related problem |
|---|---|---|---:|---|---|
| `m6-sql-readout` | SQL | The executive readout | 12 | Turn a result into answer, evidence, implication, action | `department-scorecard` |
| `m6-sql-chart` | SQL | Charts that argue | 12 | Choose a chart that supports a claim, not decorates it | `median-wait-department` |
| `m6-pd-visual` | pandas | DataFrames to visuals | 12 | Prepare a result for a clear chart | `lwbs-rate` |
| `m6-pd-memo` | pandas | From notebook to memo | 12 | Make an analysis reproducible and readable | `los-trend` |

**Module outcome:** The learner can produce a stakeholder-ready readout and defend its limits.

---

## 6. Problems (36)

Each problem exists once and supports both routes. The route determines the starter code, default editor, and lesson context. The expected result is identical.

### Module 01 — Frame the Question

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 1.1 | `active-base` | The active base | Foundation | 12 | business-definition, filtering, aggregation |
| 1.2 | `trial-conversion` | Trial conversion by source | Working | 18 | ratios, segmentation, data-quality |
| 1.3 | `noisy-top-ten` | The noisy top ten | Foundation | 10 | filtering, sorting, profiling |
| 1.4 | `data-quality` | The audit before the analysis | Working | 16 | data-quality, aggregation |
| 1.5 | `march-active` | Who was actually active in March? | Working | 18 | joins, definitions, aggregation |
| 1.6 | `plan-profile` | The shape of the customer base | Foundation | 12 | distributions, aggregation, profiling |

### Module 02 — Summarize the Signal

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 2.1 | `revenue-by-category` | Where the revenue comes from | Foundation | 12 | aggregation, revenue, grain |
| 2.2 | `aov-by-channel` | Average order value by channel | Working | 16 | ratios, having, grain |
| 2.3 | `return-rate-by-product` | The return-rate shortlist | Working | 18 | rates, ranking, quality |
| 2.4 | `monthly-revenue` | The 2025 revenue line | Foundation | 14 | date-buckets, aggregation, trends |
| 2.5 | `discount-bands` | The discount question | Stretch | 22 | bucketing, conditional-metrics, interpretation |
| 2.6 | `customer-concentration` | Too much depends on too few | Working | 18 | ranking, share-of-total, risk |

### Module 03 — Join the Story

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 3.1 | `merchant-category-volume` | The category book | Foundation | 14 | joins, aggregation, revenue |
| 3.2 | `no-chargeback-customers` | The clean customers | Working | 18 | anti-joins, segmentation |
| 3.3 | `chargeback-rate-category` | Chargeback rate by category | Working | 20 | joins, rates, having |
| 3.4 | `payment-method-volume` | How customers pay | Foundation | 12 | date-buckets, aggregation |
| 3.5 | `high-value-customers` | The high-value cohort | Working | 18 | joins, aggregation, filtering |
| 3.6 | `merchant-risk-watchlist` | The risk watchlist | Stretch | 25 | joins, rates, ranking, judgment |

### Module 04 — Follow Time

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 4.1 | `monthly-request-volume` | The city’s monthly load | Foundation | 12 | date-buckets, trends |
| 4.2 | `median-resolution-agency` | How long does it take? | Working | 18 | medians, filtering, quality |
| 4.3 | `sla-breach-rate` | The SLA breach rate | Working | 20 | joins, rates, dates |
| 4.4 | `requests-per-10k` | Requests per 10,000 residents | Working | 18 | joins, normalization, rates |
| 4.5 | `backlog-aging` | The backlog is aging | Stretch | 22 | aging, buckets, judgment |
| 4.6 | `resolution-rolling` | The trend behind the noise | Stretch | 24 | rolling, trends, time-series |

### Module 05 — Compare and Rank

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 5.1 | `roas-by-channel` | ROAS by channel | Foundation | 14 | ratios, aggregation, comparison |
| 5.2 | `top-campaign-per-channel` | The best campaign in each channel | Working | 20 | windows, ranking, grain |
| 5.3 | `wow-spend-change` | The week the spend jumped | Working | 20 | windows, deltas, trends |
| 5.4 | `cac-by-channel` | What does a customer cost? | Working | 16 | ratios, aggregation, comparison |
| 5.5 | `weekly-conversion-rate` | The conversion line | Foundation | 14 | date-buckets, ratios, trends |
| 5.6 | `best-day-per-channel` | The best day, fairly | Stretch | 24 | windows, ranking, judgment |

### Module 06 — Communicate the Finding

| # | Slug | Title | Difficulty | Min | Skills |
|---|---|---|---:|---:|---|
| 6.1 | `median-wait-department` | The wait by department | Foundation | 14 | medians, quality, comparison |
| 6.2 | `readmission-by-age` | Readmissions by age | Working | 18 | joins, rates, segmentation |
| 6.3 | `lwbs-rate` | Left without being seen | Working | 18 | rates, filtering, communication |
| 6.4 | `volume-vs-staffing` | Volume vs staffing | Stretch | 24 | joins, ratios, time-series |
| 6.5 | `los-trend` | The length-of-stay trend | Working | 20 | date-buckets, medians, trends |
| 6.6 | `department-scorecard` | The department scorecard | Stretch | 30 | synthesis, ranking, communication |

---

## 7. Projects (2)

### 7.1 The retention leak

**Dataset:** `saas_growth`  
**Time:** 3–4 hours  
**Archetype:** Diagnostic analysis  
**Stakeholder:** VP of Customer Success

**Brief:** Net revenue retention fell for two consecutive quarters. Leadership believes it is a product problem. You have account, subscription, event, and support data. Determine where the leak is, whether it is acquisition mix, activation, or churn, and what you would do next.

**Tasks:**

1. Define the retention metric and the population.
2. Decompose NRR into expansion, contraction, and churn.
3. Compare cohorts by signup source, plan, and activation.
4. Identify the leading indicator most associated with churn.
5. Build one chart and write a one-page readout.

**Artifact:** A portfolio card with the question, metric definition, chart, and recommendation.

### 7.2 The service equity brief

**Dataset:** `city_services`  
**Time:** 3–4 hours  
**Archetype:** Public-sector equity analysis  
**Stakeholder:** Deputy City Manager

**Brief:** The city has a backlog of 311 requests and a new equity mandate. Determine whether response times and backlog are distributed fairly across neighborhoods, and recommend where to allocate the next two crews.

**Tasks:**

1. Define service level and backlog.
2. Normalize demand by population.
3. Compare resolution time and SLA breach by neighborhood and agency.
4. Identify neighborhoods with both high need and long waits.
5. Build one chart and write a one-page readout with a caveat.

**Artifact:** A portfolio card with the question, method, chart, and recommendation.

---

## 8. 12-week schedule

Assumes 30 minutes/day, 5 days/week. Each week has two lessons, two problems, one review/readout session, and one project or reflection block.

| Week | Focus | Lessons | Problems | Project |
|---|---|---|---|---|
| 1 | Frame the question | `m1-sql-shape`, `m1-sql-filter` or pandas equivalents | `active-base`, `trial-conversion` | — |
| 2 | Define and audit | Route lessons + quality | `data-quality`, `noisy-top-ten` | — |
| 3 | Summarize | Module 2 lessons | `revenue-by-category`, `aov-by-channel` | — |
| 4 | Rates and concentration | Module 2 lessons | `return-rate-by-product`, `customer-concentration` | — |
| 5 | Join without breaking grain | Module 3 lessons | `merchant-category-volume`, `no-chargeback-customers` | — |
| 6 | Rate joins and risk | Module 3 lessons | `chargeback-rate-category`, `merchant-risk-watchlist` | — |
| 7 | Time and trends | Module 4 lessons | `monthly-request-volume`, `median-resolution-agency` | — |
| 8 | SLA, aging, rolling | Module 4 lessons | `sla-breach-rate`, `resolution-rolling` | — |
| 9 | Compare and rank | Module 5 lessons | `roas-by-channel`, `top-campaign-per-channel` | — |
| 10 | Deltas and pacing | Module 5 lessons | `wow-spend-change`, `best-day-per-channel` | — |
| 11 | Communicate | Module 6 lessons | `median-wait-department`, `department-scorecard` | Start retention project |
| 12 | Portfolio | Review and revise | Re-solve two problems in the other route | Finish both projects |

**Flex week:** If the learner falls behind, use week 13 as a catch-up and portfolio-review week. Do not compress the projects.

---

## 9. Competency map

| Skill | Definition | Evidence |
|---|---|---|
| `business-definition` | Translate a vague term into explicit filters and denominators | `active-base`, `trial-conversion` |
| `data-quality` | Spot nulls, duplicates, invalid ranges, and timestamp issues | `data-quality`, `median-resolution-agency` |
| `grain` | State and preserve the unit of analysis | `revenue-by-category`, `merchant-category-volume` |
| `filtering` | Build readable, correct populations | `noisy-top-ten`, `march-active` |
| `aggregation` | Summarize without losing meaning | `plan-profile`, `payment-method-volume` |
| `ratios` | Build rates with honest denominators | `aov-by-channel`, `chargeback-rate-category` |
| `joins` | Combine tables without fan-out or loss | `merchant-category-volume`, `readmission-by-age` |
| `anti-joins` | Find missing relationships | `no-chargeback-customers` |
| `date-buckets` | Aggregate by period with complete boundaries | `monthly-revenue`, `monthly-request-volume` |
| `trends` | Distinguish signal from noise over time | `resolution-rolling`, `los-trend` |
| `aging` | Measure open work by age | `backlog-aging` |
| `ranking` | Rank fairly within groups | `top-campaign-per-channel`, `best-day-per-channel` |
| `windows` | Use `LAG`, running totals, and share of total | `wow-spend-change` |
| `pacing` | Compare cumulative progress to a target | `wow-spend-change` |
| `benchmarking` | Compare groups without confounding | `department-scorecard` |
| `chart-choice` | Choose a visual that supports the claim | `median-wait-department`, `lwbs-rate` |
| `annotation` | Point the reader at the evidence | `los-trend` |
| `readout` | Answer, evidence, interpretation, action, caveat | All module 6 readouts |
| `caveats` | Name what the analysis cannot conclude | `customer-concentration`, `department-scorecard` |
| `route-fluency` | Move between SQL and pandas | Dual proof on any 6 problems |

---

## 10. Assessment

### Formative

- Immediate deterministic result check.
- Three-level hint ladder.
- Readout rubric self-check.
- Optional AI feedback after submission.
- Module reflection: “What would you check before showing this to a stakeholder?”

### Summative

- One solved problem per skill, in the learner’s primary route.
- One dual-proof problem per module.
- Two project artifacts.
- Final readout reviewed against the rubric.

### Rubric — readout (0–2 each)

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Answers the question | Does not answer | Partially answers | Direct, specific answer |
| Cites evidence | No numbers | Some numbers, vague | Precise numbers tied to the claim |
| Interprets correctly | Overclaims or misreads | Reasonable but incomplete | Names the pattern and its limit |
| Recommends action | None | Generic | Specific, feasible next step |
| Names a caveat | None | Generic | Specific limitation of the data/method |

**Passing:** 7/10, with at least 1 in every criterion.

---

## 11. Content standards

Every lesson must:

- Start with a real work problem, not a syntax definition.
- State one objective and one work pattern.
- Show one annotated code example.
- End with a checkpoint the learner can answer in one sentence.
- Link to a problem that applies it.

Every problem must:

- Be answerable in 10–35 minutes by the target learner.
- Have a clear grain, population, time window, and deliverable.
- Include at least one judgment call, not just syntax.
- Have a deterministic expected result.
- Have three hints: nudge, strategy, reveal.
- Have both SQL and pandas solutions that return the same result.
- Include a readout prompt and a chart suggestion.
- Be reviewed by a second person before publishing.

Every dataset must:

- Be synthetic and documented.
- Have a stated grain for every table.
- Include intentional quality issues that are documented.
- Be small enough to load in the browser.
- Be regenerable from a fixed seed.

---

## 12. What the learner walks away with

- 36 solved briefs across six business domains.
- 12 completed lessons per route.
- At least 6 dual-proof problems.
- Two portfolio artifacts with a question, method, chart, and recommendation.
- A skill map with evidence, not just completion badges.
- A repeatable analysis loop they can use on the job.
