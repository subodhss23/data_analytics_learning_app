"""Module 6 — Communicate the Finding."""

MODULE = {
    "id": "m6",
    "slug": "communicate-the-finding",
    "number": 6,
    "title": "Communicate the Finding",
    "domain": "Care operations",
    "datasetId": "care_operations",
    "summary": "A result is not a recommendation. The last mile is the one that gets analysis used.",
    "outcomes": [
        "Turn a result into a clear answer, evidence, implication, and action.",
        "Choose a chart that supports a specific claim.",
        "Name the caveat that keeps a recommendation honest.",
    ],
    "lessons": [
        {
            "id": "m6-sql-readout",
            "slug": "sql-the-executive-readout",
            "moduleId": "m6",
            "route": "sql",
            "title": "The executive readout",
            "estimatedMinutes": 12,
            "objectives": [
                "Structure a readout as answer, evidence, implication, action, caveat.",
                "Write a recommendation that is specific enough to act on.",
            ],
            "contentMd": """## The five-part readout

1. **Answer** — one sentence that answers the question.
2. **Evidence** — two or three numbers that support it.
3. **Implication** — what it means for the business.
4. **Action** — one concrete next step.
5. **Caveat** — what the analysis cannot conclude.

### Bad readout

> “We analyzed the data and found some interesting trends in the departments.”

No answer, no evidence, no action.

### Better readout

> “Emergency has the longest median wait at 46 minutes, 12 minutes above Neurology. The gap is concentrated in the 65+ group. I recommend adding a triage nurse on the 2–8 p.m. shift for four weeks and measuring the wait by age band. The data cannot tell us whether the wait is caused by staffing or by case mix.”

### The caveat is not a weakness

A caveat tells the reader you know the limits of your evidence. It makes the rest of the recommendation more trustworthy, not less.

### Checkpoint

Which part of the readout is missing: “The data shows a 12% gap, so we should change the schedule”?""",
            "codeExample": """-- The result is not the readout.
-- Name the claim, the evidence, and the limit.
SELECT
  d.name AS department,
  ROUND(MEDIAN(EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0), 1) AS median_wait_min
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
WHERE e.seen_at >= e.triaged_at
GROUP BY d.name
ORDER BY median_wait_min DESC;""",
            "checkpoint": "The caveat and a specific action are missing. The schedule change is not tied to a measured intervention.",
            "relatedProblemSlug": "department-scorecard",
        },
        {
            "id": "m6-sql-chart",
            "slug": "sql-charts-that-argue",
            "moduleId": "m6",
            "route": "sql",
            "title": "Charts that argue",
            "estimatedMinutes": 12,
            "objectives": [
                "Choose a chart form that matches the claim.",
                "Annotate the evidence instead of decorating the chart.",
            ],
            "contentMd": """## A chart is an argument

Before you choose a chart, write the claim:

> “Emergency waits are longer than every other department.”

Then choose the form that makes the claim easiest to verify.

| Claim | Chart |
|---|---|
| “A is bigger than B” | Bar chart, sorted |
| “It changed over time” | Line chart |
| “These two move together” | Scatter plot |
| “The distribution is skewed” | Histogram or strip plot |
| “The mix changed” | Stacked bar or small multiples |

### One axis, one idea

Do not put a percentage and a count on the same y-axis with two arbitrary scales. If you need two measures, use two panels.

### Annotate the evidence

A title should state the claim, not the variable:

- Weak: “Median wait by department”
- Strong: “Emergency waits are 1.8× the network median”

Add a subtitle with the denominator and the time window. Add one annotation at the point that matters.

### Checkpoint

You want to show that wait times are more variable in Emergency than in Pediatrics. Which chart form is the best first choice?""",
            "codeExample": """SELECT
  d.name AS department,
  ROUND(MEDIAN(EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0), 1) AS median_wait_min
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
WHERE e.seen_at >= e.triaged_at
GROUP BY d.name
ORDER BY median_wait_min DESC;""",
            "checkpoint": "A distribution view — a strip plot or box plot — with each department on its own row. A single median hides variability.",
            "relatedProblemSlug": "median-wait-department",
        },
        {
            "id": "m6-pd-visual",
            "slug": "pandas-dataframes-to-visuals",
            "moduleId": "m6",
            "route": "pandas",
            "title": "DataFrames to visuals",
            "estimatedMinutes": 12,
            "objectives": [
                "Prepare a tidy result for a chart.",
                "Check the ordering, units, and denominator before plotting.",
            ],
            "contentMd": """## Plot-ready is a data shape

A chart usually needs:

- one row per mark,
- a category or time column,
- a numeric measure,
- a deliberate order.

```python
chart = (
    result.sort_values("median_wait_min", ascending=False)
          [["department", "median_wait_min"]]
)
```

### Before you plot, check

1. Are the units in the column name?
2. Is the denominator visible in the subtitle?
3. Is the order meaningful, or did the default sort sneak in?
4. Are there missing categories that should be zero?
5. Is the chart type doing the argument?

### In this product

The chart builder renders from your result table. Choose **bar** for comparisons, **line** for time, and **scatter** for two measures. The table is always the source of truth; the chart is a view.

### Checkpoint

You have a weekly series with 51 rows and a `conversion_rate` column. Which chart type supports the claim “conversion improved over the year”?""",
            "codeExample": """chart = (
    result.sort_values("median_wait_min", ascending=False)
          [["department", "median_wait_min"]]
)
# Then choose: bar for comparison, line for time, scatter for two measures.""",
            "checkpoint": "A line chart with week on the x-axis and conversion rate on the y-axis, with the unit and denominator in the subtitle.",
            "relatedProblemSlug": "lwbs-rate",
        },
        {
            "id": "m6-pd-memo",
            "slug": "pandas-from-notebook-to-memo",
            "moduleId": "m6",
            "route": "pandas",
            "title": "From notebook to memo",
            "estimatedMinutes": 12,
            "objectives": [
                "Make an analysis reproducible enough for a colleague to rerun.",
                "Turn notebook output into a memo a stakeholder can read.",
            ],
            "contentMd": """## Reproducibility is a communication skill

A memo that cannot be reproduced is an opinion with a chart.

Keep the path short:

```text
raw data → cleaning → analysis table → chart → claim
```

Name the intermediate tables. Do not hide a filter inside a chart call.

### The memo

```markdown
## Answer
Emergency has the longest median wait at 46 minutes.

## Evidence
- 46 minutes vs 34 minutes for Neurology.
- 1,363 encounters in 2025.
- The 65+ group waits longer than the network average.

## Recommendation
Add a triage nurse on the 2–8 p.m. shift for four weeks.

## Caveat
Case mix and arrival volume are not controlled. The result is an association, not a causal estimate.
```

### Checkpoint

A colleague reruns your notebook and gets a different number. What are the first three things you check?""",
            "codeExample": """# Keep the path visible.
encounters = pd.read_csv("/data/encounters.csv", parse_dates=[...])
valid = encounters[encounters["seen_at"] >= encounters["triaged_at"]]
waits = valid.assign(wait_min=(valid["seen_at"] - valid["triaged_at"]).dt.total_seconds() / 60)
result = waits.groupby("department_id", as_index=False).agg(median_wait_min=("wait_min", "median"))""",
            "checkpoint": "The data version, the filter/denominator, and the date/time zone. Then check the aggregation grain.",
            "relatedProblemSlug": "los-trend",
        },
    ],
    "problems": [
        {
            "id": "p6-01",
            "slug": "median-wait-department",
            "moduleId": "m6",
            "number": 1,
            "title": "The wait by department",
            "datasetId": "care_operations",
            "difficulty": "foundation",
            "estimatedMinutes": 14,
            "briefMd": """The clinical operations team wants a fair comparison of patient wait time by department. Wait is triage-to-seen, not arrival-to-seen.

Use 2025 encounters with valid timestamps. A negative wait is a data-quality issue, not a fast team.""",
            "questionMd": "What is the median wait from triage to being seen, by department, in 2025?",
            "deliverableMd": "One row per department with `department`, `encounters`, and `median_wait_min` (two decimals), longest wait first.",
            "constraints": [
                "2025 encounters only.",
                "Wait = seen_at − triaged_at in minutes.",
                "Exclude null or negative waits.",
                "Median, not average.",
            ],
            "tablesUsed": ["encounters", "departments"],
            "starter": {
                "sql": """SELECT d.name AS department, COUNT(*) AS encounters,
  ROUND(AVG(EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0), 2) AS median_wait_min
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
WHERE e.seen_at IS NOT NULL
GROUP BY d.name
ORDER BY median_wait_min DESC;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
departments = pd.read_csv("/data/departments.csv")
e = encounters.merge(departments[["department_id", "name"]], on="department_id")
e["wait_min"] = (e["seen_at"] - e["triaged_at"]).dt.total_seconds() / 60

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    median_wait_min=("wait_min", "mean"),
)""",
            },
            "hints": [
                "Filter to 2025 and to encounters that were actually seen.",
                "A negative wait is invalid; exclude it and note the exclusion.",
                "Use MEDIAN in SQL and .median() in pandas.",
            ],
            "sql": """SELECT
  d.name AS department,
  COUNT(*) AS encounters,
  ROUND(
    MEDIAN(EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0),
    2
  ) AS median_wait_min
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
WHERE e.arrived_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
  AND e.triaged_at IS NOT NULL
  AND e.seen_at IS NOT NULL
  AND e.seen_at >= e.triaged_at
GROUP BY d.name
ORDER BY median_wait_min DESC, department;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
departments = pd.read_csv("/data/departments.csv")

e = encounters[
    (encounters["arrived_at"] >= pd.Timestamp("2025-01-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
].merge(departments[["department_id", "name"]], on="department_id")
e["wait_min"] = (
    e["seen_at"] - e["triaged_at"]
).dt.total_seconds() / 60
e = e[e["wait_min"] >= 0]

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    median_wait_min=("wait_min", "median"),
)
result["median_wait_min"] = result["median_wait_min"].round(2)
result = result.rename(columns={"name": "department"})[
    ["department", "encounters", "median_wait_min"]
].sort_values(
    ["median_wait_min", "department"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The median is robust to a long tail of very long waits. The valid-timestamp filter prevents a negative duration from lowering the average and hiding a data problem.",
            "readoutPrompt": "Write the headline for the COO: one sentence with the longest wait and the comparison, plus one caveat.",
            "readoutRubric": [
                "Cites median wait and encounters",
                "Compares at least two departments",
                "Names a case-mix or data caveat",
            ],
            "chartHint": "Horizontal bar chart: department by median_wait_min, sorted descending.",
            "skills": ["medians", "quality", "comparison"],
            "ordered": True,
        },
        {
            "id": "p6-02",
            "slug": "readmission-by-age",
            "moduleId": "m6",
            "number": 2,
            "title": "Readmissions by age",
            "datasetId": "care_operations",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """The quality team wants to know whether 30-day readmissions differ by age band. Use discharged encounters only; readmission is not defined for patients still in the hospital or transferred.

The result will inform a follow-up program, not prove that age causes readmission.""",
            "questionMd": "What is the 30-day readmission rate by age band for discharged 2025 encounters?",
            "deliverableMd": "One row per age band with `age_band`, `discharges`, `readmissions`, and `readmission_rate` (four decimals), in age-band order.",
            "constraints": [
                "Discharged 2025 encounters only.",
                "Denominator is discharges, not all encounters.",
                "Age-band order: 0-17, 18-34, 35-49, 50-64, 65+.",
            ],
            "tablesUsed": ["encounters", "patients"],
            "starter": {
                "sql": """SELECT p.age_band, COUNT(*) AS discharges,
  COUNT(*) FILTER (WHERE e.readmitted_30d) AS readmissions,
  ROUND(COUNT(*) FILTER (WHERE e.readmitted_30d) * 1.0 / COUNT(*), 4) AS readmission_rate
FROM encounters e
JOIN patients p ON p.patient_id = e.patient_id
-- use the discharge population
GROUP BY p.age_band
ORDER BY p.age_band;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
patients = pd.read_csv("/data/patients.csv")
e = encounters.merge(
    patients[["patient_id", "age_band"]], on="patient_id"
)

result = e.groupby("age_band", as_index=False).agg(
    discharges=("encounter_id", "count"),
    readmissions=("readmitted_30d", "sum"),
)""",
            },
            "hints": [
                "The denominator is discharged encounters, not all encounters.",
                "A readmission flag is already on the encounter; do not infer it from a later visit.",
                "Sort age bands with a category or a CASE expression, not alphabetically.",
            ],
            "sql": """SELECT
  p.age_band,
  COUNT(*) AS discharges,
  COUNT(*) FILTER (WHERE e.readmitted_30d) AS readmissions,
  ROUND(
    COUNT(*) FILTER (WHERE e.readmitted_30d) * 1.0 / COUNT(*),
    4
  ) AS readmission_rate
FROM encounters e
JOIN patients p ON p.patient_id = e.patient_id
WHERE e.status = 'discharged'
  AND e.arrived_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY p.age_band
ORDER BY CASE
  WHEN p.age_band = '0-17' THEN 1
  WHEN p.age_band = '18-34' THEN 2
  WHEN p.age_band = '35-49' THEN 3
  WHEN p.age_band = '50-64' THEN 4
  ELSE 5
END;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
patients = pd.read_csv("/data/patients.csv")

e = encounters[
    (encounters["status"] == "discharged")
    & (encounters["arrived_at"] >= pd.Timestamp("2025-01-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
].merge(patients[["patient_id", "age_band"]], on="patient_id")

result = e.groupby("age_band", as_index=False).agg(
    discharges=("encounter_id", "count"),
    readmissions=("readmitted_30d", "sum"),
)
result["readmission_rate"] = (
    result["readmissions"] / result["discharges"]
).round(4)
order = {"0-17": 1, "18-34": 2, "35-49": 3, "50-64": 4, "65+": 5}
result = result[
    ["age_band", "discharges", "readmissions", "readmission_rate"]
].sort_values("age_band", key=lambda s: s.map(order)).reset_index(drop=True)""",
            "explanation": "The denominator is restricted to discharges, so the rate is not diluted by admitted or transferred patients. The age-band order is explicit, not alphabetical.",
            "readoutPrompt": "Write one sentence about the age pattern and one reason the pattern is not evidence that age causes readmission.",
            "readoutRubric": [
                "Cites rates and denominators",
                "Avoids causal language",
                "Suggests a confounder or follow-up",
            ],
            "chartHint": "Bar chart: age_band by readmission_rate, with discharge counts as labels.",
            "skills": ["medians", "rates", "segmentation"],
            "ordered": True,
        },
        {
            "id": "p6-03",
            "slug": "lwbs-rate",
            "moduleId": "m6",
            "number": 3,
            "title": "Left without being seen",
            "datasetId": "care_operations",
            "difficulty": "working",
            "estimatedMinutes": 18,
            "briefMd": """A patient who leaves without being seen is a serious access failure. The operations team wants the rate by department for 2025.

Use all encounters as the denominator, not just the ones that were seen.""",
            "questionMd": "What share of 2025 encounters ended with the patient leaving without being seen, by department?",
            "deliverableMd": "One row per department with `department`, `encounters`, `lwbs`, and `lwbs_rate` (four decimals), highest rate first.",
            "constraints": [
                "2025 encounters only.",
                "Denominator is all encounters.",
                "LWBS means status = left_without_being_seen.",
            ],
            "tablesUsed": ["encounters", "departments"],
            "starter": {
                "sql": """SELECT d.name AS department, COUNT(*) AS encounters,
  COUNT(*) FILTER (WHERE e.status = 'left_without_being_seen') AS lwbs,
  0 AS lwbs_rate
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY lwbs_rate DESC;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
departments = pd.read_csv("/data/departments.csv")
e = encounters.merge(departments[["department_id", "name"]], on="department_id")
e["lwbs"] = e["status"] == "left_without_being_seen"

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    lwbs=("lwbs", "sum"),
)""",
            },
            "hints": [
                "Create a boolean flag for LWBS, then average it.",
                "Do not filter to seen encounters; the denominator is all encounters.",
                "Round the rate to four decimals and sort descending.",
            ],
            "sql": """SELECT
  d.name AS department,
  COUNT(*) AS encounters,
  COUNT(*) FILTER (WHERE e.status = 'left_without_being_seen') AS lwbs,
  ROUND(
    COUNT(*) FILTER (WHERE e.status = 'left_without_being_seen') * 1.0
    / COUNT(*),
    4
  ) AS lwbs_rate
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
WHERE e.arrived_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY d.name
ORDER BY lwbs_rate DESC, department;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
departments = pd.read_csv("/data/departments.csv")

e = encounters[
    (encounters["arrived_at"] >= pd.Timestamp("2025-01-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
].merge(departments[["department_id", "name"]], on="department_id")
e["lwbs"] = e["status"] == "left_without_being_seen"

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    lwbs=("lwbs", "sum"),
)
result["lwbs_rate"] = (result["lwbs"] / result["encounters"]).round(4)
result = result.rename(columns={"name": "department"})[
    ["department", "encounters", "lwbs", "lwbs_rate"]
].sort_values(
    ["lwbs_rate", "department"], ascending=[False, True]
).reset_index(drop=True)""",
            "explanation": "The denominator includes every encounter, including those that ended in LWBS. Filtering to seen patients would remove the failure from the rate.",
            "readoutPrompt": "Write one sentence about the highest LWBS rate and one operational question the department should answer next.",
            "readoutRubric": [
                "Cites rate and encounters",
                "Connects the rate to an access question",
                "Avoids blaming staff without evidence",
            ],
            "chartHint": "Bar chart: department by lwbs_rate; include encounter counts as labels.",
            "skills": ["rates", "filtering", "communication"],
            "ordered": True,
        },
        {
            "id": "p6-04",
            "slug": "volume-vs-staffing",
            "moduleId": "m6",
            "number": 4,
            "title": "Volume vs staffing",
            "datasetId": "care_operations",
            "difficulty": "stretch",
            "estimatedMinutes": 24,
            "briefMd": """Emergency leadership wants a daily view of patient volume against nurse staffing for Q4 2025. The goal is to spot days where the ratio looked strained, not to prove that staffing caused the volume.

Join daily encounter counts to the staffing table. Days with no encounters should show zero, not disappear.""",
            "questionMd": "For Emergency in Q4 2025, what were daily encounters, nurses, and patients per nurse?",
            "deliverableMd": "One row per day with `date`, `encounters`, `nurses`, and `patients_per_nurse` (two decimals), sorted chronologically.",
            "constraints": [
                "Emergency department only.",
                "Q4 2025: October 1 through December 31.",
                "Include staffing days with zero encounters.",
                "patients_per_nurse = encounters / nurses.",
            ],
            "tablesUsed": ["encounters", "departments", "staffing"],
            "starter": {
                "sql": """WITH daily AS (
  SELECT CAST(e.arrived_at AS DATE) AS date, COUNT(*) AS encounters
  FROM encounters e
  WHERE e.arrived_at >= TIMESTAMP '2025-10-01 00:00:00'
    AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
  GROUP BY 1
)
SELECT s.shift_date AS date, COALESCE(d.encounters, 0) AS encounters, s.nurses,
  ROUND(COALESCE(d.encounters, 0) * 1.0 / s.nurses, 2) AS patients_per_nurse
FROM staffing s
LEFT JOIN daily d ON d.date = s.shift_date
ORDER BY s.shift_date;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
departments = pd.read_csv("/data/departments.csv")
staffing = pd.read_csv("/data/staffing.csv", parse_dates=["shift_date"])
e = encounters.merge(departments[["department_id", "name"]], on="department_id")
e = e[e["name"] == "Emergency"].copy()
e["date"] = e["arrived_at"].dt.normalize()
daily = e.groupby("date", as_index=False).agg(encounters=("encounter_id", "count"))
s = staffing.merge(departments[["department_id", "name"]], on="department_id")
s = s[s["name"] == "Emergency"]
result = s.merge(daily, left_on="shift_date", right_on="date", how="left")""",
            },
            "hints": [
                "Aggregate encounters to day first, then join to staffing.",
                "Use a left join from staffing so a day with no encounters still appears.",
                "Filter to the Emergency department in both tables, and use the Q4 window.",
            ],
            "sql": """WITH daily AS (
  SELECT
    CAST(e.arrived_at AS DATE) AS date,
    COUNT(*) AS encounters
  FROM encounters e
  JOIN departments d ON d.department_id = e.department_id
  WHERE d.name = 'Emergency'
    AND e.arrived_at >= TIMESTAMP '2025-10-01 00:00:00'
    AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
  GROUP BY 1
)
SELECT
  s.shift_date AS date,
  COALESCE(d.encounters, 0) AS encounters,
  s.nurses,
  ROUND(COALESCE(d.encounters, 0) * 1.0 / s.nurses, 2) AS patients_per_nurse
FROM staffing s
JOIN departments dep
  ON dep.department_id = s.department_id
 AND dep.name = 'Emergency'
LEFT JOIN daily d ON d.date = s.shift_date
ORDER BY s.shift_date;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
departments = pd.read_csv("/data/departments.csv")
staffing = pd.read_csv("/data/staffing.csv", parse_dates=["shift_date"])

e = encounters[
    (encounters["arrived_at"] >= pd.Timestamp("2025-10-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
].merge(departments[["department_id", "name"]], on="department_id")
e = e[e["name"] == "Emergency"].copy()
e["date"] = e["arrived_at"].dt.normalize()

daily = e.groupby("date", as_index=False).agg(
    encounters=("encounter_id", "count")
)
s = staffing.merge(departments[["department_id", "name"]], on="department_id")
s = s[s["name"] == "Emergency"]

result = s.merge(daily, left_on="shift_date", right_on="date", how="left")
result["encounters"] = result["encounters"].fillna(0).astype(int)
result["patients_per_nurse"] = (
    result["encounters"] / result["nurses"]
).round(2)
result = result[
    ["shift_date", "encounters", "nurses", "patients_per_nurse"]
].rename(columns={"shift_date": "date"}).sort_values("date").reset_index(drop=True)""",
            "explanation": "The encounter count is aggregated to day before the join. Starting from the staffing table ensures every scheduled day is visible, including days with no encounters.",
            "readoutPrompt": "Write one sentence about the most strained day and one reason patients per nurse is not a complete staffing measure.",
            "readoutRubric": [
                "Cites a day and a ratio",
                "Names a staffing or acuity caveat",
                "Suggests a follow-up",
            ],
            "chartHint": "Dual-panel chart: daily encounters above, patients_per_nurse below. Do not overlay unrelated scales.",
            "skills": ["joins", "ratios", "time-series"],
            "ordered": True,
            "numericTolerance": 0.02,
        },
        {
            "id": "p6-05",
            "slug": "los-trend",
            "moduleId": "m6",
            "number": 5,
            "title": "The length-of-stay trend",
            "datasetId": "care_operations",
            "difficulty": "working",
            "estimatedMinutes": 20,
            "briefMd": """The quality committee wants to know whether length of stay is improving. Use discharged 2025 encounters and the time from being seen to discharge.

A negative length of stay is a data-quality issue. Exclude it.""",
            "questionMd": "What was the monthly median length of stay for discharged patients in 2025?",
            "deliverableMd": "One row per month with `month`, `discharges`, and `median_los_hours` (two decimals), sorted chronologically.",
            "constraints": [
                "Discharged 2025 encounters only.",
                "LOS = discharged_at − seen_at in hours.",
                "Exclude null or negative LOS.",
                "Month is the first day of the month.",
            ],
            "tablesUsed": ["encounters"],
            "starter": {
                "sql": """SELECT DATE_TRUNC('month', seen_at)::DATE AS month,
  COUNT(*) AS discharges,
  ROUND(AVG(EXTRACT(EPOCH FROM (discharged_at - seen_at)) / 3600.0), 2) AS median_los_hours
FROM encounters
WHERE status = 'discharged'
GROUP BY 1
ORDER BY 1;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
e = encounters[encounters["status"] == "discharged"].copy()
e["los_hours"] = (e["discharged_at"] - e["seen_at"]).dt.total_seconds() / 3600
e["month"] = e["seen_at"].dt.to_period("M").dt.to_timestamp()

result = e.groupby("month", as_index=False).agg(
    discharges=("encounter_id", "count"),
    median_los_hours=("los_hours", "mean"),
)""",
            },
            "hints": [
                "Use seen_at as the start of the inpatient stay, not arrived_at.",
                "Filter to 2025, discharged status, and non-negative LOS.",
                "Use MEDIAN and a month bucket.",
            ],
            "sql": """SELECT
  DATE_TRUNC('month', seen_at)::DATE AS month,
  COUNT(*) AS discharges,
  ROUND(
    MEDIAN(EXTRACT(EPOCH FROM (discharged_at - seen_at)) / 3600.0),
    2
  ) AS median_los_hours
FROM encounters
WHERE status = 'discharged'
  AND seen_at IS NOT NULL
  AND discharged_at >= seen_at
  AND arrived_at >= TIMESTAMP '2025-01-01 00:00:00'
  AND arrived_at < TIMESTAMP '2026-01-01 00:00:00'
GROUP BY 1
ORDER BY 1;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
e = encounters[
    (encounters["status"] == "discharged")
    & (encounters["arrived_at"] >= pd.Timestamp("2025-01-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
    & (encounters["discharged_at"] >= encounters["seen_at"])
].copy()
e["month"] = e["seen_at"].dt.to_period("M").dt.to_timestamp()
e["los_hours"] = (
    e["discharged_at"] - e["seen_at"]
).dt.total_seconds() / 3600

result = e.groupby("month", as_index=False).agg(
    discharges=("encounter_id", "count"),
    median_los_hours=("los_hours", "median"),
)
result["median_los_hours"] = result["median_los_hours"].round(2)
result = result[
    ["month", "discharges", "median_los_hours"]
].sort_values("month").reset_index(drop=True)""",
            "explanation": "The start of the stay is being seen, not arrival, because the question is about post-triage length of stay. The negative-duration filter prevents impossible stays from distorting the median.",
            "readoutPrompt": "Write one sentence about the LOS trend and one reason a monthly median can hide a change in case mix.",
            "readoutRubric": [
                "Cites at least two months",
                "Describes direction",
                "Names a case-mix or data caveat",
            ],
            "chartHint": "Line chart: month by median_los_hours; annotate one turning point.",
            "skills": ["date-buckets", "medians", "trends"],
            "ordered": True,
        },
        {
            "id": "p6-06",
            "slug": "department-scorecard",
            "moduleId": "m6",
            "number": 6,
            "title": "The department scorecard",
            "datasetId": "care_operations",
            "difficulty": "stretch",
            "estimatedMinutes": 30,
            "briefMd": """The COO wants one scorecard for the department heads: volume, median wait, left-without-being-seen rate, and readmission rate. Rank departments on wait and readmission so the conversation starts with the biggest gaps.

This is a synthesis problem. Each measure has a different denominator; keep them explicit.""",
            "questionMd": "Build a 2025 department scorecard with encounters, median wait, LWBS rate, readmission rate, and ranks for wait and readmission.",
            "deliverableMd": "One row per department with `department`, `encounters`, `median_wait_min` (two decimals), `lwbs_rate` (four decimals), `readmission_rate` (four decimals), `wait_rank`, and `readmission_rank`, ordered by wait rank.",
            "constraints": [
                "2025 encounters only.",
                "Median wait excludes null/negative waits.",
                "LWBS denominator is all encounters.",
                "Readmission denominator is discharged encounters.",
                "Rank 1 is the highest wait or readmission rate.",
            ],
            "tablesUsed": ["encounters", "departments"],
            "starter": {
                "sql": """SELECT d.name AS department, COUNT(*) AS encounters,
  ROUND(AVG(EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0), 2) AS median_wait_min,
  0 AS lwbs_rate,
  0 AS readmission_rate,
  0 AS wait_rank,
  0 AS readmission_rank
FROM encounters e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY department;""",
                "pandas": """import pandas as pd

encounters = pd.read_csv("/data/encounters.csv", parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"])
departments = pd.read_csv("/data/departments.csv")
e = encounters.merge(departments[["department_id", "name"]], on="department_id")
e["wait_min"] = (e["seen_at"] - e["triaged_at"]).dt.total_seconds() / 60
e["lwbs"] = e["status"] == "left_without_being_seen"

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    median_wait_min=("wait_min", "median"),
)""",
            },
            "hints": [
                "Build each measure with its own denominator before combining them.",
                "For readmission, restrict the denominator to discharged encounters; do not use all encounters.",
                "Use RANK in SQL or .rank(method='min') in pandas, and keep the rank columns as integers.",
            ],
            "sql": """WITH dept AS (
  SELECT
    d.name AS department,
    COUNT(*) AS encounters,
    MEDIAN(
      CASE
        WHEN e.seen_at IS NOT NULL
         AND e.triaged_at IS NOT NULL
         AND e.seen_at >= e.triaged_at
        THEN EXTRACT(EPOCH FROM (e.seen_at - e.triaged_at)) / 60.0
      END
    ) AS median_wait_min,
    COUNT(*) FILTER (WHERE e.status = 'left_without_being_seen') * 1.0
      / COUNT(*) AS lwbs_rate,
    COUNT(*) FILTER (WHERE e.status = 'discharged' AND e.readmitted_30d) * 1.0
      / NULLIF(COUNT(*) FILTER (WHERE e.status = 'discharged'), 0) AS readmission_rate
  FROM encounters e
  JOIN departments d ON d.department_id = e.department_id
  WHERE e.arrived_at >= TIMESTAMP '2025-01-01 00:00:00'
    AND e.arrived_at < TIMESTAMP '2026-01-01 00:00:00'
  GROUP BY d.name
),
ranked AS (
  SELECT
    *,
    RANK() OVER (ORDER BY median_wait_min DESC) AS wait_rank,
    RANK() OVER (ORDER BY readmission_rate DESC) AS readmission_rank
  FROM dept
)
SELECT
  department,
  encounters,
  ROUND(median_wait_min, 2) AS median_wait_min,
  ROUND(lwbs_rate, 4) AS lwbs_rate,
  ROUND(readmission_rate, 4) AS readmission_rate,
  wait_rank,
  readmission_rank
FROM ranked
ORDER BY wait_rank, department;""",
            "pandas": """import pandas as pd

encounters = pd.read_csv(
    "/data/encounters.csv",
    parse_dates=["arrived_at", "triaged_at", "seen_at", "discharged_at"],
)
departments = pd.read_csv("/data/departments.csv")

e = encounters[
    (encounters["arrived_at"] >= pd.Timestamp("2025-01-01"))
    & (encounters["arrived_at"] < pd.Timestamp("2026-01-01"))
].merge(departments[["department_id", "name"]], on="department_id")

e["wait_min"] = (
    e["seen_at"] - e["triaged_at"]
).dt.total_seconds() / 60
e.loc[e["wait_min"] < 0, "wait_min"] = float("nan")
e["lwbs"] = e["status"] == "left_without_being_seen"
e["readmit"] = e["readmitted_30d"].astype(float).where(
    e["status"] == "discharged"
)

result = e.groupby("name", as_index=False).agg(
    encounters=("encounter_id", "count"),
    median_wait_min=("wait_min", "median"),
    lwbs_rate=("lwbs", "mean"),
    readmission_rate=("readmit", "mean"),
)
result["wait_rank"] = result["median_wait_min"].rank(
    method="min", ascending=False
).astype(int)
result["readmission_rank"] = result["readmission_rate"].rank(
    method="min", ascending=False
).astype(int)
result["median_wait_min"] = result["median_wait_min"].round(2)
result["lwbs_rate"] = result["lwbs_rate"].round(4)
result["readmission_rate"] = result["readmission_rate"].round(4)
result = result.rename(columns={"name": "department"})
result = result[
    ["department", "encounters", "median_wait_min", "lwbs_rate",
     "readmission_rate", "wait_rank", "readmission_rank"]
].sort_values(["wait_rank", "department"]).reset_index(drop=True)""",
            "explanation": "Each metric keeps its own denominator: all encounters for LWBS, discharged encounters for readmission, and valid seen encounters for wait. The ranks are computed after the measures, not before.",
            "readoutPrompt": "Write the one-page readout: the headline, the two departments that need attention, one recommendation, and one caveat.",
            "readoutRubric": [
                "Answers with a specific department and measure",
                "Cites at least two measures",
                "Makes a feasible recommendation",
                "Names a denominator or case-mix caveat",
            ],
            "chartHint": "Small multiples or a dot plot comparing wait rank and readmission rank; a table is also a strong executive artifact.",
            "skills": ["synthesis", "ranking", "communication"],
            "ordered": True,
        },
    ],
}
