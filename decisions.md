# Decision Log — Query & Frame

**Format:** Architecture Decision Record (ADR)  
**Rule:** If a decision is expensive to reverse, record it here. Include the context, the choice, the trade-off, and the condition that would reopen it.

---

## ADR-001 — Product name: Query & Frame

**Status:** Accepted  
**Context:** The product needs a memorable identity that speaks to both routes and the act of analysis. “Learn Data Analysis” is descriptive but generic.

**Decision:** Use **Query & Frame**. “Query” is SQL; “Frame” is the DataFrame and the act of framing a question.

**Trade-off:** Less immediately SEO-descriptive than “Learn Data Analysis.” Mitigation: use descriptive page titles and taglines.

---

## ADR-002 — Creative direction: Signal & Ink

**Status:** Accepted  
**Context:** The category is saturated with generic dashboard aesthetics: rounded cards, blue accents, icon sidebars, gradients.

**Decision:** Build an editorial “analysis journal” identity: warm paper, near-black ink, one vermilion accent, display serif, mono data, hairline rules, dark code plates.

**Trade-off:** Less conventional for a SaaS app; requires more design discipline. Rejected: dark terminal, generic Swiss neutral, civic atlas.

**Reopen if:** usability testing shows the editorial density harms comprehension at scale.

---

## ADR-003 — Two routes, switchable per problem

**Status:** Accepted  
**Context:** Learners know both SQL and pandas but practice them in isolation. The product’s differentiator is the comparison.

**Decision:** Each problem has one brief, one expected result, and two solutions. The learner can switch routes inside the problem; code is preserved per route.

**Trade-off:** Content authoring doubles; checks must validate parity. Mitigation: build-time parity validation and a dual-proof badge.

**Reopen if:** learners consistently ignore the second route or find switching confusing.

---

## ADR-004 — Frontend: React + Vite + TypeScript

**Status:** Accepted  
**Context:** The app is a highly interactive workspace. SEO applies to public pages, not the learner app.

**Decision:** Use React + Vite + TypeScript with a static build served by nginx.

**Trade-off:** No built-in SSR for marketing pages; add a static pre-render step later if needed. Rejected: Next.js (more runtime complexity for the core app).

---

## ADR-005 — SQL engine: DuckDB-WASM

**Status:** Accepted  
**Context:** The first iteration must run real SQL with no database or backend.

**Decision:** Use DuckDB-WASM, self-hosted, lazy-loaded. Datasets are registered from CSV.

**Trade-off:** Large WASM payload, single-threaded by default, 4GB memory ceiling, PostgreSQL dialect differences. Mitigation: small datasets, lazy load, portable SQL, documented differences.

**Reopen if:** server-side execution becomes cheap enough and security requires it for all attempts.

---

## ADR-006 — pandas engine: Pyodide

**Status:** Accepted  
**Context:** Learners need real pandas, not a simulation, without a backend.

**Decision:** Use Pyodide in a module worker, lazy-loaded from a pinned CDN, with a progress state and retry.

**Trade-off:** ~30MB first load, slower boot, CDN dependency, browser memory limits. Mitigation: default SQL, lazy load, cache, SQL escape hatch, self-host later.

**Reopen if:** pandas boot drop-off is material or a server sandbox becomes the primary execution path.

---

## ADR-007 — No database in v0.1

**Status:** Accepted  
**Context:** The first iteration is for validating the learning experience, not multi-tenant persistence.

**Decision:** Store profile and progress in versioned `localStorage`. No auth, no backend, no database.

**Trade-off:** No cross-device sync, no trust boundary, no real accounts. Mitigation: explicit prototype copy, export/reset, and a production schema.

**Reopen:** Production beta.

---

## ADR-008 — Production database: PostgreSQL 16

**Status:** Accepted  
**Context:** The production app needs relational integrity, JSONB for content, RLS, and reliable backups.

**Decision:** PostgreSQL 16 with UUIDs, JSONB, row-level security, and Alembic migrations.

**Trade-off:** Operational overhead vs. a managed document store. Accepted for correctness and familiarity.

---

## ADR-009 — Production API: FastAPI

**Status:** Accepted  
**Context:** Grading, AI feedback, and content validation benefit from Python.

**Decision:** FastAPI + Pydantic + SQLAlchemy/asyncpg, with a separate worker for long jobs.

**Trade-off:** Two languages in the stack. Accepted because the execution and data ecosystem is Python.

---

## ADR-010 — Deterministic grading, not LLM grading, for correctness

**Status:** Accepted  
**Context:** Learners need fast, explainable feedback. LLM grading is slow, costly, and non-deterministic.

**Decision:** Grade result shape and values deterministically. Use rubric heuristics for the readout. AI feedback is optional and separate.

**Trade-off:** Cannot assess arbitrary freeform analysis. Accepted for the core loop.

**Reopen if:** freeform assessment becomes a paid, high-value feature with a human-in-the-loop.

---

## ADR-011 — Content source: authored Python, published JSON

**Status:** Accepted  
**Context:** Problem content includes long code strings, hints, and expected results. A typed authoring format and a validation pipeline are essential.

**Decision:** Author modules in `scripts/content_spec.py` (module 1 and shared config) and `scripts/m2.py`–`m6.py`; publish `content/curriculum.json`; the app consumes the JSON.

**Trade-off:** Authors need Python familiarity. Mitigation: a CMS later; the JSON contract is stable.

**Reopen if:** non-technical editors need to author without engineering support.

---

## ADR-012 — Starter code must not pass

**Status:** Accepted  
**Context:** A starter that passes removes the learning. This happened during authoring.

**Decision:** The content build executes both starters and fails if either passes.

**Trade-off:** More build time. Worth it for integrity.

---

## ADR-013 — Dataset generation: deterministic, synthetic

**Status:** Accepted  
**Context:** Real data is a legal and privacy risk. Toy data feels fake.

**Decision:** Generate deterministic synthetic datasets with realistic relationships and documented quality issues.

**Trade-off:** Some patterns are artificial. Mitigation: domain review and intentional imperfection.

---

## ADR-014 — Deployment: rootless Podman on AlmaLinux

**Status:** Accepted  
**Context:** The user’s production target is Red Hat/AlmaLinux with Podman.

**Decision:** Rootless Podman, systemd Quadlet, nginx/Caddy, PostgreSQL, Redis, object storage. No Docker socket.

**Trade-off:** More operational work than a managed platform. Accepted for portability and control.

---

## ADR-015 — Auth: Google OIDC

**Status:** Accepted  
**Context:** The target learner expects low-friction sign-in; the user requested Google.

**Decision:** Google OIDC with PKCE and server-side sessions. Defer until production beta.

**Trade-off:** Dependency on Google; no email/password fallback initially. Add magic link later if needed.

---

## ADR-016 — Business model: free core + paid depth

**Status:** Accepted  
**Context:** Trust and adoption require a generous free experience; depth and accountability justify payment.

**Decision:** Free modules 1–2 and 12 briefs; Pro unlocks the full path, projects, and AI coach.

**Trade-off:** The free tier must end at a natural milestone, not an arbitrary wall. Revisit after beta conversion data.

---

## ADR-017 — Light and dark modes

**Status:** Accepted; supersedes the v0.1 “no dark mode” decision  
**Context:** The first prototype deferred dark mode to protect the paper identity. Learners asked for a low-light workspace, and a second mode is now practical because the UI is tokenized.

**Decision:** Ship light and dark modes as equal citizens. The dark theme is warm charcoal (`#1B1A17`), not pure black. First visit follows `prefers-color-scheme`; an explicit choice persists in `qf:theme`. A static pre-paint script applies the mode before CSS to avoid a flash.

**Trade-off:** Every new surface must be checked in both modes. Inverted surfaces use explicit `--invert-bg` / `--cta-bg` tokens so field notes, Pro pricing, and CTAs stay dark in both themes.

**Reopen if:** contrast or legibility issues appear on low-quality displays.

---

## ADR-018 — No third-party chart library

**Status:** Accepted  
**Context:** The chart grammar is part of the identity; a generic library would impose its own style.

**Decision:** Custom SVG chart renderer for bar, line, and scatter.

**Trade-off:** More code and fewer chart types. Accepted for v0.1.

**Reopen if:** advanced visualization becomes a core paid feature.

---

## ADR-019 — No video content

**Status:** Accepted  
**Context:** The target learner needs practice, not passive watching.

**Decision:** Text, code, and briefs only. Short motion is used for orientation, not instruction.

**Trade-off:** Some learners prefer video. Add optional explainers later, not as the core.

---

## ADR-020 — Public content, private workspace

**Status:** Accepted  
**Context:** SEO and trust require public curriculum pages; learner progress is private.

**Decision:** Public route, curriculum, case-file, and problem pages are indexable. The learner workspace is noindex. Solutions are gated.

**Trade-off:** Public pages must be substantive without giving away the answer. Mitigation: show the brief, schema, and result shape, not the solution.


---

## ADR-021 — Dual proof is a comparison, not a badge

**Status:** Accepted  
**Context:** “Dual proof” was only a badge. The product’s thesis is that SQL and pandas teach different mental models, but the UI never made the comparison visible.

**Decision:** After both routes are solved, a **Dual proof** drawer compares the learner’s own code, verification state, and readout side by side. With one route solved, the same action shows a locked invitation to the missing route. No model solution is exposed for an unsolved route.

**Trade-off:** More surface area and a second dense drawer to maintain. Accepted because it is the clearest expression of the product’s differentiator.

**Reopen if:** learners use it as a completion checklist rather than a learning reflection.

---

## ADR-022 — Plain-language navigation and one next action

**Status:** Accepted  
**Context:** The editorial labels (“The desk,” “Path,” “Case files,” “Evidence”) were evocative but did not tell a new learner where to go. Several screens also offered competing next actions.

**Decision:** Primary navigation uses plain labels: Home, Learn, Datasets, Projects, Progress. A persistent Continue action resolves to the next unfinished brief on non-task pages. Inside the workroom and lesson, the local step rail or footer CTA owns the next action. The path adds Next up and Start here markers.

**Trade-off:** Some brand voice moves from the nav into page copy. Accepted for clarity.

**Reopen if:** usability testing shows the labels are still ambiguous or the Continue action skips important context.

---

## ADR-023 — Save the last verified result, not the whole run history

**Status:** Accepted  
**Context:** Solved workrooms reopened with an empty result table. The learner had to re-run code to see the evidence they had already produced, and the chart disappeared with it.

**Decision:** Persist a bounded snapshot of the last successful result per route: columns, first 80 rows, true row count, duration, capture time, truncation flag, and checks. A failed run never overwrites it. The UI shows a **Saved result** notice and a **Re-run to refresh** action. Legacy frames without a snapshot keep the replay fallback.

**Trade-off:** localStorage grows with solved work. The 80-row cap and one snapshot per route keep it bounded. The expected result stays canonical; the snapshot is a view, not a second grader.

**Reopen if:** storage pressure or stale snapshots cause incorrect evidence.

---

## ADR-024 — Review the readout with specific guidance

**Status:** Accepted  
**Context:** The readout had four checkmarks but no explanation. A learner could see “2/4” and still not know what to add.

**Decision:** Turn the self-check into a review: 0–4 score, a one-line verdict, and a specific missing-piece message for answer, evidence, next step, and caveat. The checks are stored as four booleans; the prose is derived.

**Trade-off:** Heuristics can be gamed and cannot judge analytical quality. The review is explicitly a completeness check, not an AI grade. Stronger feedback remains a Pro/AI feature.

**Reopen if:** learners optimize for the checklist instead of the argument, or AI feedback becomes reliable enough to replace it.

---

## ADR-025 — Export a self-contained portfolio artifact

**Status:** Accepted  
**Context:** The product promises proof of work, but the artifact lived only inside the app. A learner could not take it to a portfolio, a manager, or an interview.

**Decision:** Generate a standalone HTML artifact on demand with the brief, learner code, result table, embedded SVG chart, readout, route, date, and verification state. No external assets. Download from the Frame complete bar and from Progress cards.

**Trade-off:** A second rendering path (HTML/SVG) must stay in sync with the app. The artifact is deliberately simpler than the workroom; it is a portfolio piece, not an interactive notebook. PDF is a print action from the browser.

**Reopen if:** learners need editable artifacts, multi-brief portfolios, or server-rendered PDFs.
