# Research: How Great Learning and Data Tools Earn Trust

**Status:** Working research note for Query & Frame v0.1  
**Research window:** November–December 2026  
**Method:** Review of public product documentation, design write-ups, and learning-platform comparisons; no private analytics or user interviews were available. Conclusions are directional and should be validated with five to eight target learners before paid launch.

---

## 1. The question behind the research

People with working SQL and pandas knowledge do not need another introduction to `GROUP BY`. They need repeated, realistic reps that build three things:

1. **Judgment** — which question, table, grain, and metric actually answer the business need.
2. **Fluency** — the ability to move between SQL and pandas without losing the thread.
3. **Communication** — the ability to turn a correct result into a recommendation someone can act on.

The research therefore focused on four questions:

- Where do existing platforms stop short of the real work?
- What makes an in-browser analysis workspace feel trustworthy?
- How do strong learning products create momentum without turning education into a slot machine?
- Which interface patterns reduce cognitive load when the task itself is dense?

---

## 2. The competitive pattern

The market clusters into four models.

| Model | Examples | Strength | Gap Query & Frame can own |
|---|---|---|---|
| Content library + exercises | DataCamp | Breadth, quick wins, low-friction browser exercises | Completion can become the goal; projects are often guided rather than owned |
| Structured career path | Dataquest | Focus, retention, substantial projects | Less tool choice; one prescribed environment |
| Interview drill | DataLemur | Authentic SQL interview practice, instant in-browser execution | Stops at the query; little analysis framing or communication |
| Professional notebook | Hex, Mode, Deepnote | Realistic exploration, SQL + Python, collaboration | Built for practitioners, not for deliberate skill progression |

The strongest opening is not “more courses.” It is a **practice studio that spans the entire analyst loop** — question, data, query, result, visualization, recommendation — and lets the learner choose SQL or pandas at every step.

### What the comparison literature says

The Institute of Analytics comparison of DataCamp and Dataquest is useful because it names the trade-off directly: DataCamp offers quick exercises and variety, while Dataquest offers more substantial, focused projects and more resourcefulness. It also notes that DataCamp’s gamification (XP) supports quick wins, while Dataquest users often report stronger retention from deeper work. [Source](https://www.ioaglobal.org/blog/using-knowledge-and-analytics-training/)

**Implication:** do not choose between quick wins and depth. Design a **short first win** (10–15 minutes) that leads into **longer, unguided project work** (45–90 minutes). Use points only as a secondary signal; make the primary signal evidence of completed work.

DataLemur demonstrates the power of zero-setup, in-browser SQL: “Run Code” and graded submission are the core loop, not an afterthought. [Source](https://datalemur.com/sql-tutorial/intro-to-sql)

**Implication:** the editor and checker must feel immediate. Never make a learner wait through a page transition to run a query. Put the result in the same visual field as the code.

Mode’s query editor documentation shows the professional pattern: schema browser, editor, results, and context in one resizable workspace. [Source](https://mode.com/help/articles/querying-data/)

**Implication:** the problem workspace should expose the schema and the brief while the learner writes. Do not hide the data dictionary in a separate tab.

Hex reviews consistently describe intuitive onboarding and real-time collaboration as strengths, while noting complexity for non-coders. [Source](https://techreviewer.co/products/hex)

**Implication:** the interface can be powerful without exposing every power feature. Progressive disclosure is mandatory. A first-time learner should see the brief, editor, run button, and result — nothing else.

---

## 3. Learning mechanics that actually create momentum

### 3.1 One activation event

SaaS onboarding guidance converges on a single principle: define the earliest action that predicts retention, then remove everything that delays it. Onboarding checklists should be short, action-oriented, and contextual rather than a tour of the interface. [Source](https://www.userflow.com/blog/the-ultimate-product-onboarding-checklist)

For Query & Frame, the activation event is:

> **The learner runs a query or pandas cell against a real dataset, sees a result, and submits a short readout that explains what it means.**

Not “completed onboarding.” Not “watched a lesson.” The first session must reach that event in under 15 minutes.

### 3.2 Play is a supporting mechanic, not the product

Brilliant’s work with ustwo is instructive: the goal was to combine game design with deep focus, not to make learning noisy. They built a learning path with clear progression while preserving freedom of choice, and used celebration and encouragement at the right moments. [Source](https://ustwo.com/work/brilliant/)

**Implication:** use a small number of meaningful rewards:
- A visible “frame” completed, not confetti on every click.
- A streak that can be repaired, not a punishing loss mechanic.
- A skill map that shows evidence, not a currency.
- A “dual proof” mark when a learner solves the same brief in both SQL and pandas.

Avoid: leaderboards, loot boxes, fake urgency, and points for opening a page.

### 3.3 Deliberate practice needs a tight feedback loop

The loop should be:

1. Read a realistic brief.
2. Inspect the data.
3. Make a first attempt.
4. Run and see the actual result.
5. Compare against the expected shape.
6. Get a targeted nudge, not the answer.
7. Revise.
8. Write the readout.
9. See the model reasoning after submission.

Every step should be visible in one workspace. The learner should never wonder “what do I do next?”

### 3.4 Transfer comes from variation, not repetition

The same concept should appear in different business contexts, with different data shapes and different grain. SQL `JOIN` practice should include a clean join, a fan-out trap, a missing-key anti-join, and a join that changes the metric denominator. Pandas `merge` practice should include `validate=`, duplicate keys, and index resets.

**Implication:** the 36 problems are not 36 variations of the same query. Each module has a deliberate mix of clean, messy, and ambiguous cases.

---

## 4. What “calm density” looks like

Linear’s 2026 interface refresh states two principles that apply directly to an analysis workspace:

- **“Don’t compete for attention you haven’t earned.”** Navigation and supporting UI should recede; the work should be the brightest thing on screen.
- **“Structure should be felt, not seen.”** Borders and separators should clarify relationships without adding noise. [Source](https://linear.app/now/behind-the-latest-design-refresh)

Translated to Query & Frame:

| Principle | Interface decision |
|---|---|
| The work is the focus | The code editor and result table are the highest-contrast surfaces |
| Navigation recedes | The masthead is quiet; the route toggle is compact; the sidebar is a slim index |
| Structure is felt | Hairline rules, aligned columns, numbered sections, generous margins — not nested cards |
| Density is earned | Advanced controls appear only after the learner opens the relevant tab |
| Motion has meaning | Page transitions orient; chart draw shows change; success stamp confirms completion |

The visual system should feel like an **analysis journal**, not a dashboard. Paper, ink, rules, margin notes, issue numbers, and a single vermilion accent. The code surface can be dark for contrast, like a page of typeset code inserted into a printed report.

---

## 5. In-browser execution: the real constraints

### DuckDB-WASM

DuckDB-WASM runs a full analytical SQL engine in the browser with no server and no data leaving the machine. It uses Apache Arrow for data interchange, supports CSV/Parquet/JSON, and can handle joins, aggregations, and window functions. Limitations: single-threaded by default, limited memory, and a nontrivial initial bundle. [Source](https://duckdb.org/docs/stable/clients/wasm/overview)

**Implication:** lazy-load after the learner presses “Run” for the first time. Show a clear boot state. Keep datasets small. Prefer CSV for transparency and easy inspection in this prototype.

### Pyodide + pandas

Pyodide provides a full Python runtime in WebAssembly. Only the standard library is available initially; pandas must be loaded explicitly. The core runtime plus pandas is a meaningful download (roughly 30 MB in the current distribution), so it must never block the first paint. Pyodide should run in a module web worker so long computations do not freeze the UI. [Source](https://pyodide.org/en/stable/usage/loading-packages.html) [Source](https://pyodide.org/en/stable/usage/webworker.html)

**Implication:** default the first route to SQL, which boots faster. Load pandas on demand in a worker with a visible progress state. Cache the runtime after first load. Offer a clear retry if the CDN is unavailable. In production, consider self-hosting the Pyodide assets or moving authoritative execution to a sandboxed server.

### Security boundary

Browser execution is inherently untrusted. The prototype should not pretend it is a secure multi-tenant sandbox. Production grading needs server-side execution isolation (container, seccomp, no network, read-only dataset mount, CPU/memory/time limits) or a trusted result-attestation design. This is documented in `security.md`.

---

## 6. The communication gap is the real differentiator

Most SQL and pandas practice ends at a result set. Real analyst work ends at a decision. The gap between “I can write the query” and “I can be trusted in a room” is where careers are made.

Query & Frame should make the readout a first-class artifact:

- **Answer** — one sentence that directly answers the brief.
- **Evidence** — the two or three numbers that support it.
- **Interpretation** — what the pattern means, and what it does not mean.
- **Recommendation** — one action, with an owner or next step.
- **Caveat** — the limitation a good analyst would name.

The product should not grade prose with an LLM in the deterministic core. It should use a rubric, self-assessment, and optional AI feedback after submission. This keeps the loop fast, cheap, and explainable.

---

## 7. User-journey implications

### First 15 minutes

| Minute | Learner sees | Learner does | Success signal |
|---|---|---|---|
| 0–2 | Editorial landing page with a real brief preview | Chooses route | Route selected |
| 2–4 | Short onboarding: goal, experience, time | Answers three questions | Personalization saved |
| 4–7 | Guided “First Frame” brief with schema and starter code | Reads and inspects | Schema opened |
| 7–12 | Workroom with editor and result | Runs first query/cell | First result rendered |
| 12–15 | Check + memo prompt | Submits a readout | Activation event |

### Returning session

The desk should answer three questions in five seconds:

1. What should I do next?
2. What have I proven?
3. What is at risk of slipping?

The “Your next step” module answers the first. The skills strip answers the second. The weekly plan and streak repair answer the third.

### Route switch

Route switch is not a settings toggle. It is a **deliberate learning move**:

- The brief stays the same.
- The starter code and language change.
- The learner is warned that unsaved code will remain in the other route.
- On completion, the learner earns “dual proof” for that brief.
- The readout is shared across routes; the method is not.

### Mobile

Mobile is for review, reading, and short drills — not for writing a 40-line window function. The workspace should support mobile with a full-width editor, a sticky run bar, and a collapsible brief, but the product should be honest that deep work is better on a laptop. The path, lessons, hints, and readouts should be excellent on mobile.

---

## 8. What we adopt, adapt, and reject

### Adopt

- Zero-setup browser execution (DataLemur).
- Schema + editor + result in one field of view (Mode/Hex).
- Structured progression with visible milestones (Dataquest/Brilliant).
- One clear activation event and a short onboarding checklist.
- Calm density and quiet navigation (Linear).
- A small number of meaningful rewards.

### Adapt

- DataCamp’s quick wins → a 10-minute first frame, then deeper unguided work.
- Dataquest’s projects → portfolio artifacts generated from real submissions, not separate guided tutorials.
- Brilliant’s celebration → a restrained “FRAMED” stamp and evidence mark, not confetti.
- Hex/Mode’s professional workspace → a teaching workspace with a hint ladder and route switch.

### Reject

- Video-first courses.
- Generic dashboard cards and KPI tiles as the primary learning surface.
- Streak guilt and loss aversion.
- AI that writes the answer before the learner has struggled.
- A single prescribed tool path.
- Decorative motion, excessive gradients, and rounded-card sameness.

---

## 9. Open research questions

These should be answered with target learners before paid launch:

1. Do learners switch routes because they are curious, or because they are avoiding difficulty?
2. Is a written readout motivating or intimidating for the target user?
3. What is the right problem length: 10, 20, or 45 minutes?
4. Does “dual proof” increase persistence or create completion anxiety?
5. Which domain feels most credible for a first portfolio project: SaaS, e-commerce, or public data?
6. How much AI help is useful before it becomes dependence?
7. Will learners pay for deep practice, portfolio review, or interview prep first?
8. What is the minimum dataset realism that feels like work rather than a toy?

---

## 10. Source list

- Linear, “A calmer interface for a product in motion,” March 2026 — [linear.app](https://linear.app/now/behind-the-latest-design-refresh)
- ustwo, “Brilliant.org — An EdTech platform making STEM learning more accessible and fun” — [ustwo.com](https://ustwo.com/work/brilliant/)
- DataLemur, “SQL Tutorial for Data Science” — [datalemur.com](https://datalemur.com/sql-tutorial/intro-to-sql)
- Institute of Analytics, “What should I use for my Knowledge and Analytics training?” — [ioaglobal.org](https://www.ioaglobal.org/blog/using-knowledge-and-analytics-training/)
- Mode, “Querying data” — [mode.com](https://mode.com/help/articles/querying-data/)
- Hex overview, TechReviewer — [techreviewer.co](https://techreviewer.co/products/hex)
- Userflow, “SaaS Onboarding Checklist” — [userflow.com](https://www.userflow.com/blog/the-ultimate-product-onboarding-checklist)
- Nielsen Norman Group, “Mobile-App Onboarding” — [nngroup.com](https://www.nngroup.com/articles/mobile-app-onboarding/)
- DuckDB, “DuckDB Wasm Client” — [duckdb.org](https://duckdb.org/docs/stable/clients/wasm/overview)
- Pyodide, “Loading packages” — [pyodide.org](https://pyodide.org/en/stable/usage/loading-packages.html)
- Pyodide, “Using Pyodide in a web worker” — [pyodide.org](https://pyodide.org/en/stable/usage/webworker.html)
