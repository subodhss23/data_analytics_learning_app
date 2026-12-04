# Product Requirements Document — Query & Frame

**Version:** 0.1 (prototype)  
**Owner:** Product / Learning  
**Last updated:** 2026-12-01  
**Status:** Approved for first-iteration build

---

## 1. Product summary

Query & Frame is a web application that helps people with working knowledge of SQL and Python/pandas become job-ready data analysts through realistic, route-switchable practice.

Learners choose a route — **SQL** or **pandas** — and work through a curated path of lessons and business briefs. Every brief asks them to inspect a dataset, write a query or DataFrame transformation, produce a result, build a chart, and write a short analysis readout. The product grades the result deterministically, gives a three-level hint ladder, and records evidence of what the learner can actually do.

**Working name:** Query & Frame  
**Category:** Professional data-analysis practice platform  
**Primary promise:** “Practice the job before you get the job.”  
**Secondary promise:** “Two tools. One analysis mind.”

---

## 2. The problem

The target learner already knows some SQL and some pandas. They are not starting from zero. But they often:

- Can follow a tutorial and still freeze in front of a blank query editor.
- Know syntax but not how to choose the right grain, denominator, or join.
- Can produce a result but cannot explain what it means to a stakeholder.
- Have learned tools in isolation and cannot move between SQL and pandas.
- Finish courses without a portfolio that proves they can do the work.
- Practice interview questions that are puzzles, not the ambiguous briefs real analysts receive.

Existing platforms solve parts of this:

- Content libraries optimize for breadth and completion.
- Interview platforms optimize for a correct query.
- Notebook tools optimize for professional exploration, not deliberate progression.
- Bootcamps optimize for cohort delivery, not daily self-directed practice.

**The gap:** a calm, demanding practice studio that teaches the whole analyst loop and lets the learner choose the tool for each brief.

---

## 3. Vision and mission

**Vision:** A world where anyone with curiosity and discipline can build the evidence to be trusted with an analysis.

**Mission:** Give aspiring and early-career analysts the reps, feedback, and portfolio artifacts that turn tool knowledge into professional judgment.

**Product thesis:** The differentiator is not more content. It is the **quality of the loop** — realistic brief, real execution, targeted feedback, communication practice, and visible evidence — wrapped in an interface that feels like a serious publication rather than a gamified dashboard.

---

## 4. Target audience

### Primary

**Working professionals and early-career analysts with 0–3 years of experience** who know basic SQL and basic pandas and want to become confident, hireable analysts.

- Age: 22–40
- Context: full-time job, career switch, or recent graduate
- Time: 20–45 minutes per day, 4–5 days per week
- Motivation: promotion, first analyst role, interview readiness, confidence
- Current tools: spreadsheets, some SQL, some Python, ChatGPT
- Frustration: “I know the syntax but I can’t do the job.”

### Secondary

- **Career switchers** from operations, finance, marketing, or support who have completed an introductory course.
- **Bootcamp graduates** who need portfolio-grade practice.
- **Teams** that want a shared practice library for junior analysts (later phase).

### Not the initial target

- Complete beginners with no SQL or Python exposure. They can use the refresher lessons, but the product is not a from-zero curriculum.
- Senior data scientists.
- Engineers looking for distributed-systems content.

---

## 5. Personas

### Maya — the operator who wants proof

- 29, operations lead at a logistics company.
- Has taken a SQL course and can write `SELECT … WHERE … GROUP BY`.
- Uses pandas occasionally in Jupyter, usually by copying snippets.
- Wants to move into a data analyst role within 12 months.
- Fears being exposed in an interview or on the job.
- Needs: realistic practice, clear feedback, a portfolio she can show.

### Dev — the junior analyst who wants range

- 24, first analyst job at a SaaS company.
- Strong SQL, weak pandas. Can build dashboards but struggles to explain the “so what.”
- Wants to become the analyst who can own a question end to end.
- Needs: cross-tool fluency, communication practice, harder ambiguity.

### Priya — the career switcher who needs structure

- 33, former teacher, completed a data bootcamp.
- Knows Python basics and pandas syntax, but freezes when the dataset is unfamiliar.
- Has 30 minutes a day and needs a path that tells her what to do next.
- Needs: structure, small wins, visible progress, forgiving streak mechanics.

---

## 6. Jobs to be done

| ID | Job | Success looks like |
|---|---|---|
| JTBD-1 | “Help me turn what I know into what I can do under pressure.” | Solves an unfamiliar brief without following a tutorial |
| JTBD-2 | “Help me choose the right tool for the question.” | Switches between SQL and pandas deliberately |
| JTBD-3 | “Help me know whether my answer is actually right.” | Sees a clear pass/fail and understands why |
| JTBD-4 | “Help me explain my analysis to a stakeholder.” | Writes a concise readout with evidence and a recommendation |
| JTBD-5 | “Help me build proof for my next role.” | Has a portfolio of completed analyses |
| JTBD-6 | “Tell me what to do next in 30 minutes.” | Opens the desk and starts the next frame without deciding |

---

## 7. Product principles

1. **Practice is the product.** No lesson without application; no problem without a deliverable.
2. **The route is a lens, not a cage.** Every brief can be solved in SQL or pandas; switching is encouraged.
3. **Struggle before answer.** Hints are progressive; solutions are earned, not default.
4. **Finish with a finding.** A correct table is the midpoint, not the end.
5. **Evidence over points.** Show what the learner has done, not just how many XP they collected.
6. **Calm density.** The interface can be information-rich without being visually loud.
7. **One identity.** No generic dashboard patterns; the product should be recognizable from a screenshot.
8. **Honest about limits.** The prototype is not a secure sandbox; production security is explicit.

---

## 8. Learning model

### 8.1 The loop

```text
BRIEF → INSPECT → ATTEMPT → RUN → COMPARE → REVISE → VISUALIZE → READOUT → EVIDENCE
```

### 8.2 Routes

| Route | Default lesson language | Default editor | Engine |
|---|---|---|---|
| SQL | SQL concepts and patterns | SQL editor | DuckDB-WASM |
| pandas | Python/pandas concepts and patterns | Python editor | Pyodide + pandas |

The route controls the path order, the lesson content, and the starter code. It does **not** restrict which problems can be solved. A learner can switch route inside a problem; code for each route is preserved separately.

### 8.3 Content structure

- **6 modules**, each with a business domain and a skill focus.
- **2 lessons per route per module** = 24 lessons total.
- **6 problems per module** = 36 problems total.
- Each problem has both SQL and pandas solutions, starters, and checks.
- **2 portfolio projects** that synthesize multiple modules.
- **6 datasets**, each with 3–4 related tables, a data dictionary, and intentional imperfections.

### 8.4 Evidence model

A learner earns evidence for:

- Completing a lesson.
- Solving a problem in SQL.
- Solving a problem in pandas.
- Submitting a readout that passes the rubric.
- Completing a project.
- **Dual proof:** solving the same problem in both routes.

Evidence powers the skill map, the portfolio, and the “what I can do” summary. Streaks are supportive, not primary.

---

## 9. Scope

### 9.1 In scope — prototype v0.1

- Marketing landing page with product thesis, route preview, and a clear three-step explanation.
- Local onboarding: name, goal, experience, daily time, route; onboarding lands in the first brief.
- Desk/dashboard with next action, progress, weekly plan, and plain-language navigation.
- Clear-path system: persistent Continue, Next up banner, Start here markers, and a three-step workroom rail.
- Dual proof comparison: side-by-side SQL and pandas code, readouts, and verification state.
- Light and dark themes with system default, persistence, and no flash.
- Learning path for SQL and pandas routes.
- 24 lessons with route-specific content and code examples.
- 36 problems with briefs, schemas, starters, hints, solutions, checks, charts, and readouts.
- 6 synthetic datasets with data dictionaries.
- Workroom with SQL or pandas execution, result table, chart builder, and memo.
- Deterministic checking with partial feedback.
- Local progress persistence.
- Dataset explorer.
- Two project briefs.
- Progress page with dual-proof comparison from solved briefs.
- Verified result snapshots that restore the last result and chart with each route.
- Readout review with specific missing-piece feedback.
- Self-contained portfolio artifact export (HTML).
- Pricing page.
- Standalone `overview.html` architecture atlas.

### 9.2 In scope — production beta (next)

- Google Sign-In.
- PostgreSQL persistence.
- Server-authoritative grading and sandboxed execution.
- Content admin and authoring workflow.
- Email reminders and streak repair.
- Portfolio share cards and public profile.
- Subscription billing.
- Analytics and experimentation.
- Accessibility audit and performance budgets.
- Podman deployment on AlmaLinux.

### 9.3 Out of scope for v1

- Live cohorts and instructor-led classes.
- Multiplayer or social feed.
- Mobile native apps.
- R or Julia routes.
- Full statistical inference and ML curriculum.
- Enterprise SSO and team administration.
- Marketplace for third-party content.
- AI that writes full solutions before the learner attempts.

---

## 10. Functional requirements

### 10.1 Onboarding and account

| ID | Requirement | Acceptance |
|---|---|---|
| FR-01 | A first-time visitor can choose SQL or pandas before creating an account. | Route choice persists and sets the default path |
| FR-02 | Onboarding captures name, goal, experience level, and daily minutes. | Values saved locally; can be changed in settings |
| FR-03 | A learner can start without an account in the prototype. | Local profile created; no auth wall |
| FR-04 | Production supports Google Sign-In. | OIDC flow, secure session, account linking |
| FR-05 | The learner can switch route at any time. | Route persists globally; workspace preserves code per route |

### 10.2 Learning path

| ID | Requirement | Acceptance |
|---|---|---|
| FR-06 | The path shows 6 modules with lessons and problems for the active route. | Progress marks, locked/unlocked states, time estimates |
| FR-07 | A lesson displays route-specific content, examples, and a checkpoint. | Mark complete; next item suggested |
| FR-08 | A problem displays a realistic brief, dataset schema, constraints, and deliverable. | Schema is inspectable without leaving the workspace |
| FR-09 | The path recommends the next best action. | “Continue” resolves to the first incomplete item |

### 10.3 Workroom

| ID | Requirement | Acceptance |
|---|---|---|
| FR-10 | The learner can edit and run SQL against the dataset. | DuckDB-WASM executes; result rendered in under 1s after load |
| FR-11 | The learner can edit and run pandas code against the dataset. | Pyodide worker executes; output parsed into a table |
| FR-12 | The learner can switch route inside a problem. | Starter and saved code swap; brief stays constant |
| FR-13 | The result table supports sorting and pagination. | Works for up to 1,000 displayed rows |
| FR-14 | The learner can build a chart from the result. | Bar, line, scatter; configurable x/y; responsive |
| FR-15 | The learner can submit a readout. | Required fields; rubric feedback; saved to progress |
| FR-16 | The learner can request three levels of hints. | Hints reveal sequentially; usage tracked |
| FR-17 | The learner can reveal a model solution after a genuine attempt. | Requires at least one failed check or three hints |
| FR-18 | The learner sees clear loading, error, empty, and success states. | Every state has copy and a recovery action |

### 10.4 Checking and feedback

| ID | Requirement | Acceptance |
|---|---|---|
| FR-19 | The checker compares result shape, columns, rows, and values. | Deterministic; tolerance for floats; order handling per problem |
| FR-20 | The checker returns partial credit and specific failures. | Column, row count, and value checks are separate |
| FR-21 | The checker never executes unknown server-side code in the prototype. | All execution is client-side |
| FR-22 | The readout rubric checks completeness and self-assessment. | At least 80 characters, one number, one recommendation |
| FR-23 | A completed problem creates evidence for the skill(s) it assesses. | Skill map updates immediately |

### 10.5 Progress and portfolio

| ID | Requirement | Acceptance |
|---|---|---|
| FR-24 | Progress is stored per lesson and per problem/route. | Survives refresh via localStorage |
| FR-25 | The desk shows next action, route progress, weekly activity, and evidence. | All values derived from real progress |
| FR-26 | The progress page shows skills and completed work. | Filter by route and status |
| FR-27 | Completing a project produces a shareable artifact. | Artifact includes question, method, chart, readout |
| FR-28 | A learner can export their work. | CSV of result; markdown of readout; share card later |

### 10.6 Content and operations

| ID | Requirement | Acceptance |
|---|---|---|
| FR-29 | Content is versioned and validated in CI. | Schema, links, solutions, expected results all pass |
| FR-30 | Datasets are synthetic and documented. | No PII; data dictionary; generation script |
| FR-31 | An admin can preview and publish content in production. | Draft/review/published states; audit log |
| FR-32 | SEO pages are indexable; app pages are noindex. | robots, canonical, structured data |

### 10.7 Navigation, themes, and dual proof

| ID | Requirement | Acceptance |
|---|---|---|
| FR-33 | Primary navigation uses plain labels: Home, Learn, Datasets, Projects, Progress. | Active page is clear; product language may still use desk/path/case file in page copy |
| FR-34 | A persistent Continue action resolves to the next unfinished brief on non-task pages. | Hidden inside the workroom and lesson so it does not compete with the local next action |
| FR-35 | Onboarding lands the learner directly in the first brief. | No dashboard detour after profile creation |
| FR-36 | The path names the next brief and marks it with Start here. | Next up banner includes brief, module, time, and a prep-lesson link only from the same module |
| FR-37 | The workroom shows a three-step rail: Read the brief, Run and check, Write the readout. | Current step is visually distinct; step 3 unlocks only after a passing result |
| FR-38 | A completed frame offers the next brief or the path. | Completion bar appears only after a passing result and saved readout |
| FR-39 | A solved frame can be re-run from the result tab. | Completed frame explains why the result is not loaded until the learner re-runs saved code |
| FR-40 | Dual proof opens after both routes are solved. | Side-by-side code, verification state, and readouts; locked state invites the missing route |
| FR-41 | Light and dark modes are first-class. | System default; persisted preference; no flash; both modes meet contrast and keyboard requirements |

### 10.8 Work preservation and export

| ID | Requirement | Acceptance |
|---|---|---|
| FR-42 | The last verified result is saved per route. | Reopening a solved frame restores the result and chart; snapshot notice names the capture time and any truncation |
| FR-43 | The readout receives a specific review. | Four checks; 0–4 score; missing-piece guidance for answer, evidence, next step, and caveat |
| FR-44 | A completed frame exports as a portfolio artifact. | Self-contained HTML contains brief, code, result table, chart, readout, and verification state |

---

## 11. Non-functional requirements

| Area | Requirement |
|---|---|
| Performance | Marketing LCP < 1.8s on mid-tier laptop; app interactive < 2.5s; initial JS < 180KB gzipped; engines lazy-loaded |
| Accessibility | WCAG 2.2 AA; keyboard-operable editor, tabs, dialogs; visible focus; reduced motion |
| Responsive | 360px mobile through 1920px desktop; no horizontal scroll except code/table surfaces |
| Reliability | 99.9% production availability target; graceful degradation if AI or analytics is down |
| Security | OAuth PKCE, secure cookies, CSRF, CSP, rate limits, sandboxed execution, no secrets in client |
| Privacy | Minimal PII; no third-party ad trackers; clear data controls; deletion request path |
| SEO | Public curriculum and landing pages indexable; learner workspace noindex |
| Maintainability | Typed content schema; one source of truth; content validation in CI |
| Portability | Static frontend + containerized API; Podman rootless on AlmaLinux |
| Observability | Structured logs, error tracking, grading metrics, engine failure metrics |

---

## 12. Success metrics

These are hypotheses for the first beta, not commitments.

### Activation

- **Activation rate:** 55% of new visitors run a query/cell and submit a readout within 24 hours.
- **Time to activation:** median under 15 minutes.
- **Onboarding completion:** 75% of starts.

### Engagement

- **First problem completion:** 40% of activated learners.
- **D7 retention:** 25% of activated learners return within 7 days.
- **Weekly active learners:** 35% of activated cohort.
- **Problems per active week:** median 3.

### Learning

- **Hint-to-solve rate:** 60% of learners who use hints still complete the problem.
- **Dual proof rate:** 12% of problem solvers complete the same brief in both routes.
- **Readout completion:** 70% of correct submissions include a readout.
- **Skill evidence growth:** median 4 new skills in the first 14 days.

### Commercial

- **Free-to-paid conversion:** 4–6% within 30 days of beta.
- **Trial start:** 15% of activated learners.
- **Refund rate:** under 5%.
- **NPS:** 40+.

### Quality

- **Check false positive:** under 0.5%.
- **Check false negative:** under 2%.
- **P95 query execution:** under 1.5s after engine boot.
- **P95 pandas execution:** under 4s after engine boot.
- **Accessibility defects:** zero critical/serious at release.

---

## 13. Pricing and packaging

**Free — “The First Frame”**
- Module 1 and 2 lessons (both routes)
- 12 problems across the first two modules
- One project brief
- Local progress
- Community read-only

**Pro — $24/month or $180/year**
- All 24 lessons, 36 problems, 2 projects
- Both routes and dual proof
- Chart builder and readout feedback
- AI hint coach (fair-use)
- Portfolio export
- Priority hint queue

**Teams — later**
- Seats, shared progress, custom briefs, admin dashboard
- SSO
- Content licensing

Pricing is a hypothesis. Do not hard-code paywall logic in the prototype; use feature flags in production.

---

## 14. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Learners find the readout intimidating | Medium | High | Short prompts, examples, rubric, “start with one sentence” |
| Pyodide load time causes drop-off | High | High | Default SQL; lazy load; progress UI; cache; consider server execution later |
| Content becomes outdated or wrong | Medium | High | Versioned content, CI validation, expected-result tests, review dates |
| Checker is gamed | Medium | Medium | Hidden fixtures, server-authoritative grading, randomized variants later |
| Too much freedom causes choice paralysis | Medium | Medium | One recommended next action; route default; curated path |
| Design feels like a generic dashboard | Medium | High | Signal & Ink system; no card grids; editorial layouts; review gate |
| Security incident from code execution | Low in prototype, medium in production | Critical | Client-only prototype; sandboxed server execution; no network; limits |
| AI hints become dependency | Medium | Medium | Progressive hints; no full answer; usage analytics; cap |
| Free content cannibalizes paid | Medium | Medium | Free core ends at a natural project milestone; paid depth is clear |
| Solo-founder content bandwidth | High | High | Templates, parameterized variants later, contributor workflow |

---

## 15. Launch plan

### Phase 0 — Prototype (this build)

- Docs, curriculum, datasets, app, overview.
- Internal design and content review.
- Five usability tests with target learners.
- Fix activation blockers.

### Phase 1 — Private beta

- 25–50 learners.
- Google Sign-In, Postgres, server-side grading.
- Instrument activation and D7.
- Weekly content fixes.

### Phase 2 — Public beta

- Billing, portfolio export, SEO pages.
- 100+ problems via content pipeline.
- Podman production deployment.
- Accessibility audit.

### Phase 3 — Growth

- Teams, interview mode, advanced projects.
- Partner content.
- Mobile polish.

---

## 16. Open questions

1. Should the first-run experience default to SQL, or ask the learner to choose before seeing the workspace?
2. Is the readout mandatory for completion, or optional for the first problem and required later?
3. Should the free tier include one full project or only the first two modules?
4. How much AI feedback is included in Pro before fair-use limits?
5. Do we need a separate “refresher” path for learners who are rustier than expected?
6. Should the product support R in the first year?
7. What is the canonical portfolio artifact: a private page, a PDF, or a public share card?
8. How do we verify content quality without a full-time editor?
