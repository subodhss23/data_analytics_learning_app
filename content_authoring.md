# Content Authoring — Query & Frame

**Audience:** Curriculum editors, data analysts, engineers contributing problems  
**Source of truth:** `scripts/content_spec.py` (module 1 and shared config) and `scripts/m2.py`–`m6.py`; the published artifact is `content/curriculum.json`.

---

## 1. What makes a Query & Frame problem

A problem is not a SQL exercise. It is a small piece of analyst work:

1. A stakeholder brief with context and a decision.
2. A precise question, grain, population, and time window.
3. A dataset with documented quality issues.
4. A deterministic expected result.
5. A starter that runs but does not pass.
6. Three progressive hints.
7. Both SQL and pandas solutions.
8. A chart suggestion.
9. A readout prompt and rubric.
10. Skills that map to the actual cognitive work.

If any of these is missing, it is not ready.

---

## 2. Repository workflow

```text
content/
├── datasets/
│   └── <dataset>/<table>.csv
├── datasets.json
└── curriculum.json          # generated; do not hand-edit
scripts/
├── generate_datasets.py
├── content_spec.py          # modules 1 and shared config
├── m2.py ... m6.py          # authored modules
├── build_content.py         # validates and publishes
└── validate_content.py      # future standalone validator
app/src/content/curriculum.json  # generated copy consumed by Vite
```

Build:

```bash
cd ..
PYTHONPATH=/tmp/qf-deps python3 scripts/build_content.py
```

The build validates:

- Schema and references.
- SQL/pandas result parity.
- Starter incompleteness.
- Exactly three hints.
- Expected columns and row count.
- Required fields.

---

## 3. Adding a problem

### Step 1 — Choose the cognitive move

Bad: “Practice `LEFT JOIN`.”
Good: “Find customers who have never had a chargeback, without dropping customers who have no transactions.”

The tool is the instrument. The judgment is the point.

### Step 2 — Write the brief

```text
Context: a stakeholder, a decision, a deadline.
Question: one sentence, answerable.
Deliverable: exact columns, ordering, rounding.
Constraints: population, filters, time window, exclusions.
```

Keep the brief under 180 words. The schema carries the rest.

### Step 3 — Write both solutions

- SQL must run in DuckDB and be portable to PostgreSQL where possible.
- pandas must use the same logic, not a different shortcut.
- Both must return identical columns and rows.
- If they do not match, fix the logic before touching the expected result.

### Step 4 — Write the starter

The starter must:

- Run without a syntax error.
- Be a plausible first attempt.
- Leave out at least one judgment call.
- Not already pass.

Examples of good incompleteness:

- Missing a date boundary.
- Missing an internal-account exclusion.
- Using `AVG` instead of `MEDIAN`.
- Joining without a grain guard.
- Grouping by the raw value instead of a band.
- Returning all rows instead of one per group.

The build fails if a starter passes.

### Step 5 — Write hints

Three levels:

1. **Nudge** — points at the concept.
2. **Strategy** — names the pattern, not the code.
3. **Reveal** — names the clause/function, not the full solution.

Do not put the full solution in hint 3. The model solution is a separate, gated artifact.

### Step 6 — Write the readout

The prompt should require:

- A direct answer.
- One or two numbers.
- An interpretation.
- A next step.
- A caveat.

The rubric should be 3–4 observable criteria, not vague praise.

### Step 7 — Choose the chart

- Bar for comparison.
- Line for time.
- Scatter for two measures.
- Table when the result is a scorecard.

Do not suggest a pie chart for more than four categories.

### Step 8 — Tag skills

Use the existing skill slugs. If a new skill is needed, add it to `SKILLS` and explain why it is not covered by an existing one.

### Step 9 — Review

A second person must:

- Solve the problem independently.
- Compare both route solutions.
- Check the hints for leakage.
- Check the readout for answerability.
- Check the language for clarity and bias.

---

## 4. Problem quality checklist

- [ ] The question requires a judgment, not just syntax.
- [ ] Grain is stated or inferable.
- [ ] Denominator is explicit.
- [ ] Time window is explicit.
- [ ] Exclusions are explicit.
- [ ] The expected result is deterministic.
- [ ] SQL and pandas match.
- [ ] The starter runs but fails.
- [ ] Hints are progressive.
- [ ] Hint 3 does not reveal the full solution.
- [ ] The readout asks for a recommendation and a caveat.
- [ ] The chart fits the result.
- [ ] The problem can be solved in 10–35 minutes.
- [ ] No PII or real organizations.
- [ ] A human has reviewed the language.

---

## 5. Dataset authoring

`scripts/generate_datasets.py` is the source of truth for synthetic data.

Rules:

- Fixed seed.
- Deterministic output.
- 3–5 related tables.
- Clear keys and grain.
- Documented quality issues.
- No real people or companies.
- Under 5 MB per dataset.
- Stable IDs.
- Dates in a documented range.
- At least one realistic business pattern that is discoverable.

After changing a dataset:

1. Regenerate CSVs.
2. Rebuild content.
3. Re-run all problems.
4. Update `data_schema.md` and `content/datasets.json`.
5. Increment `contentVersion`.
6. Note the change in `decisions.md`.

---

## 6. Lesson authoring

A lesson teaches one work pattern, not a syntax tour.

Structure:

1. A real work problem.
2. The pattern in plain language.
3. One annotated code example.
4. One trap.
5. A checkpoint that tests judgment.

Length: 6–12 minutes of reading and thinking. No video.

---

## 7. Voice and tone

- Direct, literate, specific.
- No “simply,” “just,” “obviously.”
- No hype.
- Name the trade-off.
- Use units.
- Prefer “The result has 4 rows; expected 5” over “Something went wrong.”

---

## 8. Versioning

- `contentVersion` is semver.
- Any change to expected results or solutions increments the version.
- Published attempts store the content version.
- A learner mid-problem keeps the version they started.
- Do not silently change a live problem’s answer.

---

## 9. Common mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| SQL and pandas “equivalent” but different rounding | Checker disagreement | Compare exact outputs; set tolerance deliberately |
| Starter already passes | No learning | Add a missing judgment call |
| Hint 3 contains the query | Answer dumping | Name the clause, not the code |
| Ambiguous population | Multiple defensible answers | State the population and exclusions |
| Expected result hard-coded | Breaks when data changes | Generate from solutions |
| Chart hint unrelated | Decoration | Choose the chart that supports the claim |
| No caveat in readout | Overconfidence | Ask for a limitation |
| Real company names | Legal/brand risk | Use synthetic names |

---

## 10. Definition of done

- Content build passes.
- Both routes pass.
- Starter fails by design.
- Hints reviewed.
- Readout reviewed.
- Chart reviewed.
- Skills tagged.
- Data dictionary updated.
- A second person signed off.
- `contentVersion` updated.
