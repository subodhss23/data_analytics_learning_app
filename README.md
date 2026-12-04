<div align="center">

<img src="docs/screenshots/landing-light.png" alt="Query & Frame — a practice studio for data analysts" width="100%" />

<h1>Query &amp; Frame</h1>

<p><strong>Two tools. One analysis mind.</strong></p>

<p>
  A practice-first data analysis studio for people who already know some SQL and pandas —
  and want to become the analyst a team can trust.
</p>

<p>
  <a href="#the-core-feature-the-workroom">The workroom</a> ·
  <a href="#dual-proof">Dual proof</a> ·
  <a href="#take-the-work-with-you">Portfolio artifact</a> ·
  <a href="#a-clear-path">The path</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="overview.html">Visual atlas</a>
</p>

<p><sub>React 19 · TypeScript 7 · Vite 8 · DuckDB-WASM · Pyodide · PostgreSQL-ready · Podman</sub></p>

</div>

---

> **Status:** Prototype v0.1. The full learning experience runs in the browser with synthetic data.
> Google Sign-In, PostgreSQL, and server-authoritative grading are production-phase work, already specified in the docs.

## The core feature: the workroom

Every problem is a real business brief. The learner reads it, explores the schema, writes SQL or pandas, runs it against real data, checks the result, builds a chart, and finishes with a written readout.

**One surface. One train of thought.**

<img src="docs/screenshots/workroom-light.png" alt="The Query & Frame workroom with a brief, schema, SQL editor, result table, and deterministic check" width="100%" />

*The workroom: the brief, schema, editor, result, check, and readout share one field of attention. The three-step rail always answers “what do I do next?”*

What makes it different:

- **The route is a lens, not a cage.** Every brief can be solved with SQL or pandas. Learners switch tools inside the same problem, and the code and progress persist per route.
- **A correct table is the midpoint.** The check verifies shape, values, and order; the readout is where the analysis becomes an argument. A four-part review names the missing piece instead of giving a vague score.
- **The work survives the session.** The last verified result and chart are saved with the route. A completed workroom reopens with its evidence, not an empty table.
- **Hints are a ladder, not a spoiler.** Three levels of support, then a gated model solution after a genuine attempt.
- **The interface stays quiet.** No confetti, no streak guilt, no dashboard noise. The work is the reward.

## A clear path

The learner never has to guess what comes next. **Continue** resolves to the next unfinished brief; **Next up** names it; **Start here** marks it; the workroom rail breaks it into three moves.

<img src="docs/screenshots/path-light.png" alt="The Query & Frame learning path with a Next up banner and Start here marker" width="100%" />

Primary navigation is plain language — **Home, Learn, Datasets, Projects, Progress** — and every screen names one explicit next action.

*The path: six modules, two lessons and six briefs each, with one explicit next action.*

## Dual proof

The signature moment: solve the same brief with SQL and with pandas, then compare the two mental models side by side. The drawer shows the code, the verification state, and the readout each route produced — not a generic “correct” badge.

<img src="docs/screenshots/dual-proof-light.png" alt="Dual proof drawer comparing SQL and pandas solutions side by side" width="100%" />

*Dual proof: same question, same verified result, two different ways of thinking.*

## Take the work with you

Every completed frame can be downloaded as a self-contained HTML artifact. It includes the question, the learner’s code, the result table, the chart, the readout, and the verification state — ready to print or share, with no app dependency.

<img src="docs/screenshots/artifact-light.png" alt="A downloadable Query & Frame portfolio artifact with a brief, SQL code, result table, chart, and readout" width="100%" />

*The portfolio artifact: a real piece of work, not a certificate.*

## Your desk

The desk is a quiet answer to “what should I do today?” — the next brief, the prep lesson, the current thread, the week’s rhythm, and the skills the work is building.

<img src="docs/screenshots/desk-light.png" alt="The Query & Frame desk showing the next step, route progress, and skill evidence" width="100%" />

## Progress with proof

No badges for attendance. The progress page is a record of what the learner can actually do: the skills demonstrated, the briefs solved, the readouts written, and the artifacts that came out of the work.

<img src="docs/screenshots/progress-light.png" alt="The Query & Frame progress page with skills, portfolio artifacts, and lesson record" width="100%" />

## Light and dark

Both modes are first-class. The dark theme is a warm charcoal reading environment, not a neon terminal. The preference follows the system on first visit and persists across reloads.

| Light | Dark |
|:---:|:---:|
| <img src="docs/screenshots/workroom-light.png" alt="Workroom in light mode" width="100%" /> | <img src="docs/screenshots/workroom-dark.png" alt="Workroom in dark mode" width="100%" /> |

<p align="center">
  <img src="docs/screenshots/mobile-light.png" alt="Query & Frame on a mobile screen" width="300" />
  <br />
  <sub>Responsive from 360px. The brief leads; the schema and editor follow.</sub>
</p>

## What’s inside

| | |
|---|---|
| **Curriculum** | 6 modules · 24 lessons · 36 route-switchable briefs · 2 portfolio projects |
| **Datasets** | 6 synthetic case files: SaaS, e-commerce, payments, city services, marketing, care operations |
| **SQL engine** | DuckDB-WASM, self-hosted and lazy-loaded |
| **pandas engine** | Pyodide in a web worker, with a pandas test shim |
| **Grading** | Deterministic columns, row count, values, order, numeric tolerance |
| **Feedback** | Three-level hint ladder, gated model solutions, four-part readout review |
| **Outputs** | Chart studio, CSV export, written readout, portfolio artifact |
| **Dual proof** | Side-by-side SQL and pandas code, readouts, and verification state |
| **Verified results** | Last result and chart persist with the route, up to 80 rows, with a snapshot notice |
| **Readout review** | Four-part review: answer, evidence, next step, caveat |
| **Portfolio export** | Self-contained HTML artifact with brief, code, result, chart, and readout |
| **Themes** | Light and dark, persisted, system-aware, no flash |
| **Persistence** | Versioned `localStorage` for profile, code, hints, charts, readouts, and progress |
| **Deployment target** | Podman + Quadlet on Red Hat/AlmaLinux, with FastAPI, PostgreSQL 16, Redis 7 |

## Quick start

```bash
cd data_analytics_learning_app/app
npm install
npm run dev
```

Open the URL printed by Vite. The first visit asks for a route, then drops the learner straight into the first brief.

Production build:

```bash
npm run build
npm run preview
```

Content and dataset validation:

```bash
cd data_analytics_learning_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
python3 scripts/validate_content.py
```

The validation executes every SQL and pandas solution and fails if the routes disagree, if a starter already passes, or if a referenced asset is missing. It also regenerates `content/curriculum.json` and the app content bundle.

> The pandas route downloads Pyodide and pandas on first use (roughly 30 MB). DuckDB-WASM is lazy-loaded as well. Both engines run entirely in the browser.

## Architecture

```mermaid
flowchart LR
  A[Business brief] --> B{Route}
  B -->|SQL| C[DuckDB-WASM]
  B -->|pandas| D[Pyodide worker]
  C --> E[Result set]
  D --> E
  E --> F[Deterministic check]
  F --> G[Chart studio]
  G --> H[Written readout]
  H --> I[Progress and portfolio]
```

The prototype is client-only by design. The production path adds:

```text
Browser → Caddy → FastAPI → PostgreSQL / Redis / object storage
                              └── sandboxed SQL and Python executors
```

Read the full architecture in [technical_design.md](technical_design.md), the deployment runbook in [deployment.md](deployment.md), and the visual atlas in [overview.html](overview.html).

## Repository map

```text
.
├── README.md
├── overview.html                 Visual product and architecture atlas
├── app/                          React + Vite prototype
│   ├── src/components/           Shell, editor, result table, chart, hints, readout
│   ├── src/pages/                Landing, onboarding, desk, path, workroom, projects
│   ├── src/lib/engine/           DuckDB-WASM and Pyodide adapters
│   └── public/duckdb/            Self-hosted WASM and workers
├── content/                      Published curriculum and six synthetic datasets
├── scripts/                      Dataset generation, content build, validation
├── docs/screenshots/             README screenshots
└── *.md                          Product, design, engineering, security, and test docs
```

## Documentation

| Start here | What it covers |
|---|---|
| [prd.md](prd.md) | Vision, audience, jobs, scope, requirements, pricing, risks |
| [curriculum.md](curriculum.md) | Six modules, 24 lessons, 36 briefs, 12-week schedule |
| [design.md](design.md) | Signal & Ink direction, palette, type, motion, anti-patterns |
| [design_system.md](design_system.md) | Tokens, components, states, themes, accessibility rules |
| [user_journey.md](user_journey.md) | First 15 minutes, returning loop, route switch, service blueprint |
| [technical_design.md](technical_design.md) | Client and production architecture, grading, engines, ADRs |
| [data_schema.md](data_schema.md) | PostgreSQL DDL, RLS, content model, local state, dataset schemas |
| [api_spec.md](api_spec.md) | Production API contract |
| [security.md](security.md) | Threat model, sandbox, CSP, Podman hardening |
| [test.md](test.md) | Test layers, content matrix, E2E, accessibility, release gate |
| [deployment.md](deployment.md) | AlmaLinux + Podman runbook, Quadlet units, backups, rollback |
| [content_authoring.md](content_authoring.md) | How to add a brief, dataset, or lesson |
| [product_backlogs.md](product_backlogs.md) | Epics, stories, priorities, release gates |
| [decisions.md](decisions.md) | Architecture and product decision log |
| [SEO.md](SEO.md) | Search strategy and page templates |
| [analytics.md](analytics.md) | Event taxonomy and learning metrics |
| [accessibility.md](accessibility.md) | WCAG 2.2 AA commitments and audit plan |
| [prompt.md](prompt.md) | Production AI prompts and guardrails |
| [instructions.md](instructions.md) | Contributor and coding-agent guide |

## Verified in this build

- `npm run typecheck` passes.
- `npm run build` passes (~178 KB gzip initial JS; DuckDB and the artifact exporter split into lazy chunks).
- All **36 SQL/pandas solution pairs** execute and match.
- Every starter is incomplete by design; the build rejects a passing starter.
- SQL and pandas both run in Chrome with no console errors.
- Route-switch code persistence, hints, gated solutions, readouts, project notes, and chart suggestions were exercised.
- Light and dark modes were checked across landing, onboarding, desk, path, workroom, chart, lesson, pricing, and settings.
- Dual proof opens from a solved workroom, compares both routes, and invites the second route when only one is complete.
- Verified results restore after reload; the saved-result notice is explicit and the chart is preserved.
- Readout review returns a 0–4 score and a specific missing-piece message.
- Portfolio artifacts download as standalone HTML in both light and dark app themes.
- Mobile layout has no page-level horizontal overflow at 390px.

## Data note

All datasets are synthetic and generated for education. They contain no real customer, patient, or citizen data. Names, organizations, and neighborhoods are fictional. See [data_schema.md](data_schema.md) and [scripts/generate_datasets.py](scripts/generate_datasets.py).

## License

Prototype and documentation: internal project. The dataset generation code and synthetic data are intended for educational use. Add a final license before public distribution.

<div align="center">
  <br />
  <sub>Built for the work behind the dashboard.</sub>
</div>
