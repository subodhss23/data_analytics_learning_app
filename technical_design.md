# Technical Design — Query & Frame

**Version:** 0.1  
**Status:** Prototype implemented; production architecture defined  
**Audience:** Engineering, content, security, operations

---

## 1. Goals and constraints

### Goals

1. Let a learner run real SQL and real pandas in the browser with no setup.
2. Keep the first interaction fast, even though the execution engines are large.
3. Make problem content deterministic, versioned, and testable.
4. Support route switching without losing the learner’s work.
5. Provide a clear path from a static prototype to a production service on Podman + PostgreSQL.
6. Keep the architecture small enough for a two-person team to operate.

### Constraints

- First iteration has **no database** and no backend.
- Production will use **PostgreSQL**.
- Deployment target is **Red Hat Enterprise Linux / AlmaLinux**, with **Podman** (rootless preferred).
- Authentication is deferred in the prototype; Google Sign-In is the production direction.
- The product must work on a laptop and degrade gracefully on mobile.
- All datasets are synthetic and small (under 5 MB per dataset).
- The prototype must be runnable locally with `npm run dev`.

### Non-goals for v0.1

- Multi-tenant server-side code execution.
- Real-time collaboration.
- Offline-first PWA.
- A general-purpose notebook.
- A CMS with drag-and-drop authoring.

---

## 2. System context

### Prototype

```mermaid
flowchart LR
  U[Learner] --> B[Browser SPA]
  B --> R[React + Vite]
  R --> C[Content JSON<br/>lessons, problems, expected results]
  R --> D[Static CSV datasets]
  R --> W1[DuckDB-WASM worker]
  R --> W2[Pyodide worker<br/>pandas]
  R --> L[(localStorage<br/>profile, progress, code)]
  R --> P[Chart renderer<br/>custom SVG]
```

Everything runs on the client. There is no API, no database, and no data leaving the machine. The only network requests after the app shell are static assets and the Pyodide CDN runtime.

### Production

```mermaid
flowchart TB
  U[Learner] --> CDN[CDN / nginx static web]
  U --> API[FastAPI API]
  CDN --> SPA[React SPA]
  API --> PG[(PostgreSQL 16)]
  API --> REDIS[(Redis 7)]
  API --> OBJ[(S3 / MinIO<br/>artifacts, exports)]
  API --> AUTH[Google OIDC]
  API --> QUEUE[Task queue]
  QUEUE --> WORKER[Grading / AI / export worker]
  WORKER --> SANDBOX[Sandboxed executors<br/>SQL + Python]
  WORKER --> PG
  WORKER --> OBJ
  API --> AI[LLM provider]
  API --> OBS[Logs / metrics / errors]
```

The browser still executes code for instant preview. The server is authoritative for grading, persistence, entitlements, and sharing.

---

## 3. Technology stack

| Layer | Prototype | Production |
|---|---|---|
| Frontend | React 19, Vite, TypeScript | Same, built statically |
| Styling | Custom CSS with tokens | Same |
| Routing | React Router | Same |
| SQL engine | `@duckdb/duckdb-wasm` | DuckDB (server, read-only per dataset) + Postgres for app data |
| pandas engine | Pyodide + pandas in a module worker | Sandboxed Python container for authoritative checks; Pyodide for preview |
| State | React context + `useReducer` + localStorage | TanStack Query + server state |
| API | None | FastAPI (Python 3.12+) |
| Database | None | PostgreSQL 16 |
| Cache / rate limits | None | Redis 7 |
| Auth | Local demo profile | Google OIDC + secure server session |
| Payments | None | Stripe (or merchant of record) |
| AI | None | Provider-agnostic LLM gateway |
| Deployment | `npm run dev` | Podman + nginx + Quadlet |
| Observability | Console | OpenTelemetry, structured logs, Sentry-compatible errors |

### Why Vite + React instead of Next.js

- The learner app is a highly interactive SPA; server rendering adds complexity without helping the core workspace.
- The marketing pages can be statically pre-rendered at build time or served by a small SSG step later.
- Static assets are trivial to serve from nginx or a CDN in the Podman deployment.
- Vite’s dev experience and bundle control are a better fit for a small team.

### Why DuckDB-WASM

- Real analytical SQL, including joins, CTEs, window functions, and date functions.
- Runs entirely in the browser; no server or database in v0.1.
- Columnar engine is fast on small analytical datasets.
- Good fit for CSV/Parquet and for teaching PostgreSQL-compatible SQL.

**Trade-offs:** initial bundle size, single-threaded by default, 4 GB WebAssembly memory ceiling, and some dialect differences from PostgreSQL. The curriculum avoids dialect-specific tricks in canonical solutions and documents differences.

### Why Pyodide

- Real Python and real pandas, not a simulation.
- Runs in a worker, so the UI stays responsive.
- No server-side code execution in the prototype.
- Same code the learner would write in a notebook.

**Trade-offs:** large first load, memory limits, slower startup, CDN dependency, and no native filesystem/network isolation guarantee. Production moves authoritative execution to a sandbox.

---

## 4. Frontend architecture

```text
app/
├── index.html                  # includes /theme-init.js before CSS
├── package.json
├── vite.config.ts
├── tsconfig.json
├── public/
│   ├── theme-init.js           # pre-paint theme bootstrap
│   ├── data/<dataset>/<table>.csv
│   ├── duckdb/                 # self-hosted WASM + workers
│   └── pyodide/pyodide-worker.mjs
└── src/
    ├── main.tsx
    ├── App.tsx                 # ThemeProvider + ProgressProvider + ToastProvider
    ├── styles/
    │   ├── tokens.css          # light/dark semantic tokens
    │   ├── base.css
    │   ├── components.css
    │   ├── pages.css
    │   └── workspace.css
    ├── content/
    │   └── curriculum.json
    ├── lib/
    │   ├── engine/duckdb.ts
    │   ├── engine/pyodide.ts
    │   ├── artifact.ts         # self-contained portfolio HTML
    │   ├── chart.ts
    │   ├── content.ts
    │   ├── datasets.ts
    │   ├── format.ts
    │   ├── grader.ts
    │   ├── highlight.ts
    │   ├── progress.tsx        # route, profile, progress, readouts, projects
    │   ├── storage.ts          # versioned qf:v1 keys
    │   ├── theme.tsx           # light/dark provider
    │   └── types.ts
    ├── components/
    │   ├── Shell.tsx           # nav, Continue, theme toggle, mobile menu
    │   ├── Logo.tsx
    │   ├── ThemeToggle.tsx
    │   ├── RouteToggle.tsx
    │   ├── CodeEditor.tsx
    │   ├── CodeBlock.tsx
    │   ├── ResultTable.tsx
    │   ├── ChartView.tsx
    │   ├── CheckPanel.tsx
    │   ├── HintLadder.tsx
    │   ├── Readout.tsx
    │   ├── SchemaBrowser.tsx
    │   ├── ProgressMeasure.tsx
    │   ├── Overlay.tsx
    │   ├── Toast.tsx
    │   ├── CommandPalette.tsx
    │   ├── CompareRoutes.tsx   # dual-proof drawer
    │   ├── Markdown.tsx
    │   └── Icons.tsx
    └── pages/
        ├── Landing.tsx
        ├── Onboarding.tsx
        ├── Desk.tsx
        ├── PathPage.tsx
        ├── LessonPage.tsx
        ├── ProblemPage.tsx
        ├── CaseFiles.tsx
        ├── DatasetDetail.tsx
        ├── Projects.tsx
        ├── ProjectDetail.tsx
        ├── Evidence.tsx
        ├── Pricing.tsx
        ├── Settings.tsx
        └── NotFound.tsx
```

### State boundaries

| State | Owner | Persistence |
|---|---|---|
| Active route | `ProgressProvider` | localStorage (`qf:v1:route`) |
| Theme | `ThemeProvider` | localStorage (`qf:theme`) + `prefers-color-scheme` |
| Profile / onboarding | `ProfileProvider` | localStorage (prototype); API (production) |
| Progress / attempts / readouts | `ProgressProvider` | localStorage (prototype); Postgres (production) |
| Engine lifecycle | `ProblemPage` local state + engine modules | In-memory; service worker cache later |
| Editor code | `ProblemPage` local state | localStorage per problem + route |
| Toasts | `ToastProvider` | Ephemeral |
| Command palette | `Shell` | Ephemeral |
| Dual proof | Derived from both route states | No extra storage; requires both routes solved |
| Last verified result | `ProgressProvider` per route | localStorage (max 80 rows + checks) |

Keep server state out of global contexts in production; use TanStack Query with query keys and optimistic updates for progress and submissions.

### Routing

```text
/                     Landing
/start                Onboarding
/desk                 Learner desk
/path                 Learning path (route-aware)
/lesson/:slug         Lesson
/problem/:slug        Workroom
/case-files           Dataset index
/case-files/:slug     Dataset detail
/projects             Project index
/projects/:slug       Project brief
/evidence             Skills + portfolio (nav label: Progress)
/pricing              Pricing
/settings             Profile, appearance, data

`overview.html` is a standalone static atlas, not an app route.
```

Use `BrowserRouter` with an nginx `try_files` fallback. In the prototype, Vite handles the fallback. For static hosting without rewrites, use hash routing or a 404 fallback; document the choice.

### Theme bootstrap

1. `index.html` loads `/theme-init.js` synchronously before the stylesheet and app bundle.
2. The script reads `qf:theme`; if absent, it resolves `prefers-color-scheme`.
3. It sets `data-theme` and `color-scheme` on `<html>` and updates `theme-color`.
4. `ThemeProvider` reads the applied attribute, exposes `theme`, `setTheme`, and `toggleTheme`, and persists later changes.
5. The app never flashes light before dark, because the attribute is set before first paint.

The script lives in `public/` because the production build strips inline scripts from `index.html`.

### Dual proof derivation

`Dual proof` is derived, not stored:

```ts
const sqlSolved = isProblemSolved(problem.id, 'sql');
const pandasSolved = isProblemSolved(problem.id, 'pandas');
const dual = sqlSolved && pandasSolved;
```

`CompareRoutes` receives both `ProblemRouteState` objects. It renders the learner's saved code and readout, plus a verification state per route. If a route is unsolved, the drawer shows a locked invitation and a switch action instead of the comparison. No model solution is shown.

### Result snapshots

On a passing run, `recordRun` stores `lastResult` on the route state:

- `columns`, first 80 rows, true `rowCount`, `durationMs`, `capturedAt`, `truncated`, and the check list.
- A failed run does not overwrite the last verified snapshot.
- On mount or route switch, `ProblemPage` hydrates `result`, a synthetic passing `GradeReport` from the stored checks, and a suggested chart if none was saved.
- The result tab shows a **Saved result** notice with capture time and truncation; **Re-run to refresh** replaces it.
- Legacy solved states without a snapshot keep the explicit replay prompt.

### Readout review

`Readout` evaluates four criteria: direct answer, numeric evidence, next step, and caveat. It renders a 0–4 score, a one-line verdict, and specific guidance for each missing criterion. The checks are stored in `readoutRubric`; the prose is derived so it stays current.

### Portfolio artifact

`lib/artifact.ts` builds a self-contained HTML document:

- brief, skills, route, date, and verification state;
- learner code;
- result table (first 40 rows) and a pure-SVG chart from the saved snapshot;
- readout and synthetic-data footer;
- print CSS, no external assets.

Downloads are available from the Frame complete bar and from each Progress artifact card. The file is named `query-and-frame-<slug>-<route>.html`.

### Component rules

- No component fetches data directly except page-level containers.
- No raw hex values in components; use CSS variables.
- Every interactive component has hover, focus, active, disabled, and loading states.
- Every async surface has loading, empty, error, and success states.
- No layout component owns business logic.
- Charts are pure functions of the result data and chart spec.
- The editor is uncontrolled at the DOM level for performance, with controlled sync on route change.
- `CompareRoutes` reads only the learner's own persisted states; it never reveals a model solution for an unsolved route.
- Theme changes go through `ThemeProvider`; components never read `qf:theme` directly.
- The pre-paint theme bootstrap must remain an external static script (`/theme-init.js`); Vite strips inline scripts from the production HTML.

---

## 5. Execution engines

### 5.1 SQL: DuckDB-WASM

**Boot sequence**

1. Learner presses Run for the first time on a SQL problem.
2. Dynamically import `@duckdb/duckdb-wasm`.
3. Select a bundle (self-hosted preferred; jsDelivr fallback).
4. Create a worker and instantiate `AsyncDuckDB`.
5. Register the dataset CSV files in DuckDB’s virtual filesystem.
6. Create tables with `read_csv_auto`.
7. Execute the learner’s query with a row limit and timeout.
8. Convert the Arrow result to plain JSON rows.
9. Normalize and compare.

**Sketch**

```ts
import * as duckdb from '@duckdb/duckdb-wasm';

let db: duckdb.AsyncDuckDB | null = null;
let conn: duckdb.AsyncDuckDBConnection | null = null;

export async function bootDuckDB(dataset: Dataset) {
  const bundle = await duckdb.selectBundle(duckdb.getJsDelivrBundles());
  const workerUrl = URL.createObjectURL(
    new Blob([`importScripts("${bundle.mainWorker}");`], { type: 'text/javascript' }),
  );
  const worker = new Worker(workerUrl);
  db = new duckdb.AsyncDuckDB(new duckdb.ConsoleLogger(), worker);
  await db.instantiate(bundle.mainModule, bundle.pthreadWorker);
  URL.revokeObjectURL(workerUrl);
  conn = await db.connect();

  for (const table of dataset.tables) {
    const csv = await fetch(`/data/${dataset.id}/${table.file}`).then(r => r.text());
    await db.registerFileText(table.file, csv);
    await conn.query(`
      CREATE OR REPLACE TABLE ${table.name} AS
      SELECT * FROM read_csv_auto('${table.file}', header = true, auto_detect = true)
    `);
  }
}

export async function runSQL(sql: string) {
  if (!conn) throw new Error('DuckDB is not ready');
  const result = await conn.query(sql);
  return arrowToRows(result);
}
```

**Operational rules**

- Reject multiple statements; only a single `SELECT`/`WITH` is allowed in the learner editor.
- Append `LIMIT 5001` to the query at the engine boundary if the learner has no limit; show “showing first 1,000 rows.”
- Timeout at 10 seconds; terminate and rebuild the worker on timeout.
- Do not allow `ATTACH`, `COPY`, `INSTALL`, `LOAD`, `CREATE SECRET`, `EXPORT`, or filesystem access in learner queries. The prototype uses a client-side keyword guard as a UX measure, not a security boundary.
- Normalize `BigInt` counts to `Number` when safe; preserve as string if above `Number.MAX_SAFE_INTEGER`.
- Normalize dates/timestamps to ISO strings at the engine boundary.

### 5.2 pandas: Pyodide

**Boot sequence**

1. Learner presses Run for the first time on a pandas problem.
2. Spawn `public/pyodide/pyodide-worker.mjs` as a module worker.
3. The worker imports Pyodide from a pinned CDN version.
4. Load `pandas` (and `numpy`, its dependency).
5. Receive the dataset CSV files from the main thread.
6. Write them to Pyodide’s virtual filesystem under `/data`.
7. Execute the learner’s code.
8. Require a DataFrame assigned to `result`.
9. Serialize with `result.to_json(orient="split", date_format="iso")`.
10. Return `{ columns, rows, dtypes, rowCount }`.

**Worker protocol**

```ts
type Request =
  | { id: string; type: 'init' }
  | { id: string; type: 'load-dataset'; datasetId: string; files: Record<string, string> }
  | { id: string; type: 'run'; code: string };

type Response =
  | { id: string; type: 'status'; status: 'booting' | 'loading-pandas' | 'ready' | 'running' }
  | { id: string; type: 'result'; columns: string[]; rows: unknown[][]; rowCount: number }
  | { id: string; type: 'error'; message: string; traceback?: string };
```

**Learner contract**

```python
# Starter code
import pandas as pd

accounts = pd.read_csv("/data/accounts.csv")
subscriptions = pd.read_csv("/data/subscriptions.csv")

# Your code here
result = ...
```

**Operational rules**

- Timeout at 20 seconds.
- On timeout or runaway code, terminate the worker and recreate it.
- Limit displayed rows to 1,000; report the full row count.
- Do not load matplotlib/seaborn in the first version; charts are rendered by the app from the result table. This keeps the engine smaller and the chart grammar consistent.
- Catch `SyntaxError`, `NameError`, and pandas exceptions; show a short message plus the first useful traceback line.
- Never send secrets, auth tokens, or user PII to the worker.

### 5.3 Loading strategy

| Asset | Size | When |
|---|---|---|
| App shell | < 180 KB gzipped | First paint |
| Fonts | < 120 KB | First paint, `font-display: swap` |
| Dataset CSVs | < 5 MB each | On problem open |
| DuckDB-WASM | ~6–10 MB | First SQL run |
| Pyodide core | ~10 MB | First pandas run |
| pandas | ~30 MB | First pandas run |
| Matplotlib | not loaded | Deferred |

Show a determinate progress state for Pyodide where possible. Cache engine assets via HTTP cache and a service worker in production. Do not preload Pyodide on the landing page.

### 5.4 Engine abstraction

Both engines implement:

```ts
interface ExecutionEngine {
  status: 'idle' | 'booting' | 'ready' | 'running' | 'error';
  boot(dataset: Dataset): Promise<void>;
  run(code: string): Promise<QueryResult>;
  dispose(): Promise<void>;
}

interface QueryResult {
  columns: string[];
  rows: Record<string, unknown>[];
  rowCount: number;
  durationMs: number;
}
```

This keeps the grader, result table, chart builder, and readout independent of the engine.

---

## 6. Grading and normalization

### 6.1 Expected results

Each problem stores a canonical expected result:

```json
{
  "columns": ["plan", "active_accounts"],
  "rows": [["Starter", 42], ["Growth", 71], ["Scale", 28], ["Enterprise", 9]],
  "ordered": true,
  "numericTolerance": 0.01
}
```

Expected results are generated from canonical SQL and validated against the pandas solution during the content build. A mismatch fails CI.

### 6.2 Normalization

1. Trim column names; compare case-insensitively, but display the canonical case.
2. Convert numeric strings to numbers where the expected column is numeric.
3. Round floats to the problem’s precision (default 4 decimals).
4. Normalize dates to `YYYY-MM-DD` and timestamps to ISO 8601.
5. Normalize nulls to `null`.
6. Trim strings and collapse inner whitespace.
7. If the problem is not order-sensitive, sort both result sets by all columns before comparison.
8. If order-sensitive, compare row order.

### 6.3 Checks

| Check | What it verifies | User message |
|---|---|---|
| `runs` | No syntax/runtime error | “The query ran.” |
| `columns` | Expected column names present | “Column `conversion_rate` is missing.” |
| `row_count` | Same number of rows | “Your result has 4 rows; expected 5.” |
| `values` | Cell values match within tolerance | “2 rows differ. Check the date boundary.” |
| `order` | Row order matches for ordered problems | “The rows are right, but the ranking order is off.” |

Partial credit is diagnostic, not a score. Completion requires all required checks.

### 6.4 Security posture

The prototype checker runs entirely in the browser and is **not tamper-proof**. A determined learner can inspect the bundle. This is acceptable for a learning prototype.

Production must not trust client results for paid credentials or public certificates. Options:

- **Server-authoritative execution** in a sandbox with no network, read-only dataset mounts, CPU/memory/time limits, and a non-root user.
- **Result attestation** with randomized hidden fixtures and a server-issued nonce.
- **Spot checks** for suspicious patterns, combined with server execution for high-stakes assessments.

The recommended production path is server-authoritative execution for SQL and Python, with the client used only for preview.

---

## 7. Content pipeline

```mermaid
flowchart LR
  A[Authoring source<br/>JSON + Markdown] --> B[Schema validation]
  B --> C[Dataset generation<br/>deterministic seed]
  C --> D[Solution runner<br/>SQL + pandas]
  D --> E[Expected results]
  E --> F[Consistency checks]
  F --> G[Build artifact<br/>curriculum.json + CSVs]
  G --> H[App bundle / CDN]
  F -->|fail| I[CI failure + report]
```

### Source of truth

- `content/curriculum.json` — the published content artifact consumed by the app. Author in `scripts/content_spec.py` (module 1 and shared config) and `scripts/m2.py`–`m6.py`.
- `content/datasets.json` — dataset metadata, table schemas, data dictionary.
- `content/datasets/<id>/*.csv` — synthetic data.
- `scripts/generate_datasets.py` — deterministic generation.
- `scripts/validate_content.py` — schema, references, solutions, expected results, route parity.
- `scripts/build_content.py` — copies validated content into `app/src/content/` and `app/public/data/`.

### Content validation rules

- Every problem references an existing module and dataset.
- Every problem has exactly three hints.
- Every problem has both SQL and pandas starters and solutions.
- SQL and pandas solutions return the same canonical result.
- Expected result columns are unique and non-empty.
- No solution uses a table or column missing from the dataset.
- All Markdown links resolve locally or are explicitly external.
- All problems have a readout prompt and rubric.
- All lessons have learning objectives and a checkpoint.
- Difficulty is one of `foundation`, `working`, `stretch`.
- Estimated minutes are between 8 and 60.

### Versioning

- Content has a `contentVersion` (semver).
- Attempts store the content version and problem revision.
- Expected results are immutable per revision; a content change creates a new revision.
- In production, published content is snapshotted; learners mid-problem keep the version they started.

---

## 8. Production API

See `api_spec.md` for the full contract. Summary:

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/v1/health` | Liveness/readiness |
| `POST` | `/v1/auth/google` | Exchange OIDC code |
| `POST` | `/v1/auth/logout` | Clear session |
| `GET` | `/v1/me` | Profile + entitlements |
| `PATCH` | `/v1/me` | Update profile/preferences |
| `GET` | `/v1/catalog` | Tracks, modules, lessons, problems |
| `GET` | `/v1/lessons/:slug` | Lesson content |
| `GET` | `/v1/problems/:slug` | Problem, dataset metadata, starters, hints |
| `POST` | `/v1/attempts` | Run/grade a submission |
| `POST` | `/v1/readouts` | Submit readout for rubric feedback |
| `GET` | `/v1/progress` | Learner progress + evidence |
| `PUT` | `/v1/progress/lessons/:id` | Mark lesson complete |
| `GET` | `/v1/projects` | Project catalog |
| `POST` | `/v1/projects/:slug/submissions` | Submit project artifact |
| `POST` | `/v1/ai/hint` | Optional AI hint (rate limited) |
| `GET` | `/v1/portfolio/:handle` | Public artifact page |
| `POST` | `/v1/billing/checkout` | Start subscription |
| `POST` | `/v1/webhooks/stripe` | Billing webhook |

### Request/response conventions

- JSON, UTF-8.
- Errors use `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, `code`.
- Idempotency keys for submission and billing endpoints.
- Cursor pagination for catalog and portfolio lists.
- API version in the path; breaking changes require a new version.
- No secrets or expected answers in problem payloads; solutions are delivered only after an authorized reveal event.

---

## 9. Production data and storage

- **PostgreSQL 16** for users, content metadata, attempts, progress, evidence, projects, subscriptions, audit.
- **Redis 7** for sessions, rate limits, idempotency keys, short-lived grading cache, queues.
- **S3-compatible object storage** for dataset files, exported artifacts, and public share images.
- **CDN** for static assets and public portfolio pages.
- **Backups:** nightly logical backup + WAL archiving; restore tested monthly.

See `data_schema.md` for DDL and indexes.

---

## 10. Deployment architecture

### Local

```text
npm run dev  →  Vite dev server  →  browser engines
```

Optional Podman compose for a production-like local stack:

```yaml
services:
  web:
    build: ./app
    ports: ["8080:8080"]
  api:
    build: ./api
    env_file: .env
    depends_on: [db, redis]
  db:
    image: postgres:16-alpine
    volumes: ["pgdata:/var/lib/postgresql/data"]
  redis:
    image: redis:7-alpine
```

### Production on AlmaLinux

```mermaid
flowchart LR
  Internet --> Caddy[Caddy / nginx<br/>TLS + reverse proxy]
  Caddy --> Web[Static web container<br/>nginx-unprivileged]
  Caddy --> API[API container<br/>FastAPI + uvicorn]
  API --> PG[(PostgreSQL 16<br/>volume)]
  API --> Redis[(Redis 7<br/>volume)]
  API --> MinIO[(MinIO / S3)]
  API --> Worker[Worker container]
  Worker --> Sandbox[Sandboxed executor]
  Podman[Podman rootless] --- Web
  Podman --- API
  Podman --- PG
  Podman --- Redis
```

- Rootless Podman, systemd Quadlet units, dedicated service user.
- SELinux labels `:Z` on volumes.
- No published database port; internal Podman network only.
- Secrets via Podman secrets or systemd `EnvironmentFile` with `0600`; never in images.
- Health checks for web, API, DB, Redis.
- Resource limits on all containers.
- Read-only root filesystems where possible; `tmpfs` for `/tmp`.
- Logs to journald; metrics via node_exporter / OpenTelemetry collector.
- Backups to off-host object storage; encryption at rest.

See `deployment.md` for commands and runbook.

---

## 11. Performance

### Budgets

| Surface | Metric | Budget |
|---|---|---|
| Landing | LCP (p75, mobile) | < 2.5s |
| App shell | TTI | < 2.5s |
| Initial JS | gzipped | < 180 KB |
| Fonts | total | < 120 KB |
| Problem open | dataset fetch + render | < 800ms |
| SQL first run | boot + query | < 2.5s on 20 Mbps |
| SQL subsequent run | query | < 1s |
| pandas first run | boot + load + query | < 12s on 20 Mbps |
| pandas subsequent run | query | < 2s |
| Chart render | 1,000 rows | < 150ms |

### Techniques

- Route-level code splitting.
- Lazy-load engines only on first run.
- Preload the next problem’s dataset on hover/focus.
- Compress CSVs with gzip/brotli at the CDN.
- Use `content-visibility` for long path lists.
- Virtualize result tables above 200 rows.
- Cache Pyodide assets with a service worker in production.
- Avoid layout shift: reserve editor, table, and chart dimensions.
- Use system font fallbacks that match metrics.
- Debounce editor persistence; do not re-render on every keystroke.
- Measure with real-user monitoring in production.

---

## 12. Observability

### Client events

- Engine boot start/success/failure, duration.
- Query run: engine, duration, row count, error type.
- Check: pass/fail, failing check, attempt number.
- Hint: level, problem, time since start.
- Readout: submitted, length, rubric outcome.
- Route switch: from/to, problem.
- Error boundary: route, message, stack hash.

### Server metrics

- Request rate, latency, error rate by route.
- Grading queue depth and duration.
- Sandbox startup and execution duration.
- AI hint latency, cost, refusal rate.
- Auth success/failure.
- Billing webhook failures.
- DB connection pool saturation.

### Alerts

- API 5xx > 1% for 5 minutes.
- Grading queue > 100 for 5 minutes.
- Sandbox failure rate > 2%.
- DB disk > 80%.
- Backup age > 26 hours.
- Certificate expiry < 14 days.

---

## 13. Failure modes and recovery

| Failure | Impact | Detection | Recovery |
|---|---|---|---|
| DuckDB bundle fails | SQL unusable | Engine boot error | Retry; CDN fallback; self-hosted bundle |
| Pyodide CDN fails | pandas unusable | Worker error | Retry; suggest SQL; self-host later |
| Worker crash | Run fails | Timeout / error | Terminate and recreate worker |
| Out of memory | Run fails | Engine OOM | Row limit; smaller dataset; clear error |
| Dataset 404 | Problem cannot run | Fetch error | Retry; fallback to cached dataset |
| localStorage full | Progress not saved | Quota error | Prune old code; warn; server persistence in production |
| Content mismatch | Wrong check | CI / runtime check | Revise expected result; version bump |
| API down | App read-only | Health check | Serve cached catalog; queue submissions |
| DB down | No persistence | Health check | Fail closed for writes; status page |
| Payment webhook lost | Entitlement wrong | Reconciliation job | Replay webhook; manual fix |

---

## 14. Testing and CI

```text
lint → typecheck → unit → content validation → build → e2e → accessibility → deploy preview
```

- **Unit:** normalization, grader, chart data transforms, storage migrations.
- **Content:** schema, references, solution parity, expected results, hint quality checks.
- **Component:** editor, result table, check panel, readout, route toggle.
- **E2E:** onboarding → first run → check → readout → completion; route switch; hint ladder; reload persistence.
- **Accessibility:** axe on key pages; keyboard-only flow; screen-reader smoke test.
- **Performance:** Lighthouse CI budgets.
- **Visual:** screenshot diffs for landing, desk, path, workroom, evidence.
- **Security:** dependency audit, CSP check, engine keyword guard, no secrets in bundle.

See `test.md` for the full matrix.

---

## 15. Architecture decisions

| Decision | Choice | Rationale | Revisit when |
|---|---|---|---|
| Frontend | React + Vite + TypeScript | Fast, static, custom design, small team | SEO needs full SSR at scale |
| SQL engine | DuckDB-WASM | Real analytical SQL, no backend | Server latency becomes acceptable and security needs rise |
| pandas engine | Pyodide | Real pandas, no backend | Startup cost dominates drop-off |
| Prototype persistence | localStorage | No DB in v1 | Production beta |
| Production DB | PostgreSQL 16 | Reliable, relational, strong ecosystem | Never for core app data |
| API | FastAPI | Python grading ecosystem, typed, fast | Team standardizes on Node |
| Grading | Deterministic expected results | Explainable, fast, testable | Freeform/LLM-graded work at scale |
| Content | JSON + validation scripts | Versionable, reviewable, CI-friendly | Non-technical authors need a CMS |
| Deployment | Podman rootless on AlmaLinux | User requirement, security, portability | Managed platform becomes cheaper |
| Auth | Google OIDC | User requirement, low friction | Enterprise SSO demand |
| Design | Signal & Ink | Differentiation, memorability | Never; evolve, don’t replace |

---

## 16. Open technical questions

1. Should production grading execute code server-side for every submission, or only for paid/high-stakes work?
2. Can we self-host Pyodide assets within the Podman deployment to remove the CDN dependency?
3. Do we need a service worker for engine caching, or is HTTP cache sufficient?
4. Should charts be generated from result data on the client or rendered server-side for share cards?
5. What is the smallest sandbox that is defensible for Python: gVisor, nsjail, Firecracker, or a separate disposable VM?
6. How do we version expected results when a dataset changes?
7. Do we need a public API for teams, or is export enough?
8. How do we reconcile local progress with server progress when a learner signs in for the first time?
