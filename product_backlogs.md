# Product Backlog — Query & Frame

**Version:** 0.1  
**Planning horizon:** prototype → private beta → public beta → paid growth  
**Estimation:** S (≤1 day), M (2–3 days), L (4–7 days), XL (1.5–3 weeks)

Priorities: **P0** = required for the next release gate, **P1** = important, **P2** = later.

---

## 1. Now / Next / Later

### Now — prototype hardening (v0.1)

- Finish and validate all 36 problems and 24 lessons. **Done.**
- Polish the workroom across desktop, tablet, and mobile. **Done.**
- Add content validation for starters and expected results. **Done.**
- Complete the architecture atlas and documentation. **Done.**
- Ship clear-path navigation: Continue, Next up, Start here, and the workroom step rail. **Done.**
- Ship light and dark themes with a persisted preference. **Done.**
- Ship Dual Proof comparison after both routes are solved. **Done.**
- Preserve verified results across reloads. **Done.**
- Add specific readout review feedback. **Done.**
- Add self-contained portfolio artifact export. **Done.**
- Run usability tests with five target learners. **Open.**

### Next — private beta (v0.2)

- Google Sign-In and PostgreSQL persistence.
- Server-authoritative grading for SQL and Python.
- Content admin for a two-person editorial team.
- Analytics and activation instrumentation.
- Podman deployment on AlmaLinux with TLS and backups.

### Later — public beta and growth (v1.0)

- Billing and entitlements.
- Portfolio share cards and public profiles.
- Interview mode.
- Teams and custom briefs.
- 100+ problems via a parameterized content pipeline.
- Accessibility audit and performance RUM.

---

## 2. Epics and stories

### E1 — Foundation and design system

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-101 | Establish Signal & Ink tokens | P0 | M | Color, type, spacing, motion documented and implemented |
| QF-102 | Build application shell | P0 | M | Masthead, nav, footer, mobile menu, skip link |
| QF-103 | Build typographic and editorial primitives | P0 | M | Kicker, display, prose, rule, callout, stamp |
| QF-104 | Build overlay system | P0 | M | Modal and drawer with focus, Escape, scroll lock |
| QF-105 | Build toast system | P0 | S | Accessible, dismissible, auto-expiring |
| QF-106 | Build command palette | P1 | M | Cmd/Ctrl+K, search, keyboard navigation |
| QF-107 | Add reduced-motion support | P0 | S | All non-essential motion removed |
| QF-108 | Add print styles for artifacts | P2 | M | Readout and chart print cleanly |
| QF-109 | Light and dark themes | P0 | M | Semantic tokens, system default, persisted toggle, no flash |
| QF-110 | Plain-language navigation and Continue | P0 | S | Home/Learn/Datasets/Projects/Progress; Continue on non-task pages |

### E2 — Identity and onboarding

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-201 | Route selection at first visit | P0 | S | SQL/pandas choice persists |
| QF-202 | Three-step onboarding | P0 | M | Goal, experience, time, name; skip demo |
| QF-203 | Local profile and settings | P0 | M | Edit name/time/route; reset/export |
| QF-204 | Demo desk seed | P0 | S | Realistic progress; clearly labeled |
| QF-205 | Google OIDC | P1 | L | PKCE, callback, session, logout |
| QF-206 | Merge local progress on sign-in | P1 | M | No lost work; conflict rules documented |
| QF-207 | Account deletion flow | P1 | M | Revoke sessions; hard delete within 30 days |
| QF-208 | Onboarding lands in first brief | P0 | S | No dashboard detour after profile creation |

### E3 — Curriculum and content

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-301 | Six-module curriculum | P0 | L | 24 lessons and 36 problems authored |
| QF-302 | Six synthetic datasets | P0 | L | Deterministic, documented, no PII |
| QF-303 | Content JSON build | P0 | M | App consumes versioned curriculum |
| QF-304 | Schema and reference validation | P0 | M | Build fails on broken references |
| QF-305 | SQL/pandas parity validation | P0 | M | Build fails on mismatch |
| QF-306 | Starter incompleteness validation | P0 | S | Build fails if starter passes |
| QF-307 | Data dictionary in UI | P0 | M | Grain, columns, notes visible |
| QF-308 | Two project briefs | P0 | M | Tasks, rubric, notes, artifact |
| QF-309 | Content admin | P1 | XL | Draft/review/publish and audit |
| QF-310 | Problem variant generator | P2 | XL | Parameterized datasets and checks |
| QF-311 | Editorial review workflow | P1 | M | Two-person review before publish |
| QF-312 | Localization framework | P2 | L | String extraction and RTL |

### E4 — Workroom and execution

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-401 | DuckDB-WASM boot and query | P0 | L | Self-hosted bundle; real SQL |
| QF-402 | Pyodide worker and pandas | P0 | L | Worker; progress; error handling |
| QF-403 | Lazy engine loading | P0 | M | Initial JS <180KB gzip |
| QF-404 | Code editor | P0 | L | Highlight, line numbers, shortcuts |
| QF-405 | Schema browser | P0 | M | Tables, grain, columns, used state |
| QF-406 | Result table | P0 | M | Sort, paginate, export, nulls |
| QF-407 | Chart studio | P0 | L | Bar/line/scatter, controls, a11y summary |
| QF-408 | Route switch with code preservation | P0 | M | Per-route state; no loss |
| QF-409 | Mobile workroom | P0 | L | Full brief, editor, mobile run, no overflow |
| QF-410 | Query statement guard | P0 | S | SELECT/WITH only; no DDL/DML |
| QF-411 | Timeout and worker recovery | P0 | M | Clear error; engine resets |
| QF-412 | Server-side execution sandbox | P1 | XL | No network; limits; read-only data |
| QF-413 | Workroom step rail | P0 | S | Brief → Run and check → Readout; step 3 unlocks after pass |
| QF-414 | Completion next action | P0 | S | Next brief or path after readout save |
| QF-415 | Completed-frame replay | P0 | S | Explain empty result; re-run saved code |
| QF-416 | Verified result snapshots | P0 | M | 80-row cap; restore result and chart; failed runs do not erase |

### E5 — Grading and feedback

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-501 | Result normalization | P0 | M | Columns, dates, numbers, nulls |
| QF-502 | Deterministic checker | P0 | M | Runs, columns, rows, values, order |
| QF-503 | Partial feedback | P0 | S | First failing check clear |
| QF-504 | Hint ladder | P0 | M | Three levels; usage tracked |
| QF-505 | Model solution gating | P0 | S | Failed check or 3 hints |
| QF-506 | Readout rubric | P0 | M | Heuristic checks + self-assessment |
| QF-507 | AI hint coach | P1 | L | Socratic; no answer; rate limit |
| QF-508 | AI readout feedback | P2 | M | Rubric-aligned; optional |
| QF-511 | Specific readout review | P0 | S | 0–4 score; missing-piece guidance; four booleans stored |
| QF-509 | Anti-cheat / hidden fixtures | P1 | L | Randomized variants; server checks |

### E6 — Progress and evidence

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-601 | Versioned local progress | P0 | M | Migrations; reset; export |
| QF-602 | Desk next-action logic | P0 | M | One recommendation |
| QF-603 | Weekly activity and streak | P0 | M | Real dates; repair later |
| QF-604 | Skill evidence map | P0 | M | Proof links to problems |
| QF-605 | Dual-proof tracking | P0 | S | Both routes required |
| QF-610 | Dual-proof comparison | P1 | M | Side-by-side code, verification, readouts; locked invite |
| QF-606 | Portfolio artifact cards | P0 | M | Readout + route + problem |
| QF-607 | PostgreSQL progress service | P1 | L | RLS; idempotent writes |
| QF-608 | Public share card | P2 | M | Visibility and no PII |
| QF-609 | Streak repair | P2 | M | Short drill; no guilt |

### E7 — Projects and portfolio

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-701 | Project index | P0 | S | Two briefs |
| QF-702 | Project detail and tasks | P0 | M | Brief, tasks, rubric |
| QF-703 | Project notes persistence | P0 | S | Saved locally |
| QF-704 | Portfolio artifact renderer | P1 | L | Chart, readout, method |
| QF-705 | Export to PDF / image | P1 | M | Clean typographic output |
| QF-707 | Portfolio artifact export | P0 | M | Self-contained HTML with brief, code, result, chart, readout |
| QF-706 | Project review workflow | P2 | L | Human review; score |

### E8 — Billing and entitlements

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-801 | Free/Pro entitlement model | P1 | M | Server-enforced feature flags |
| QF-802 | Checkout and portal | P1 | L | Provider integration |
| QF-803 | Webhooks and reconciliation | P1 | L | Idempotent; replay safe |
| QF-804 | Trial and cancellation | P1 | M | No dark patterns |
| QF-805 | Teams seats | P2 | XL | Admin, SSO, invoices |

### E9 — Admin and operations

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-901 | Content admin shell | P1 | L | List, filter, edit |
| QF-902 | Draft/review/publish | P1 | L | State machine; audit |
| QF-903 | Dataset upload and versioning | P1 | L | Immutable revisions |
| QF-904 | Support impersonation | P2 | M | Audit; time-boxed |
| QF-905 | Feature flags | P1 | M | Safe rollout/rollback |

### E10 — Analytics and growth

| ID | Event / story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-1001 | Event taxonomy | P1 | M | Activation, engine, check, hint, readout |
| QF-1002 | Activation funnel dashboard | P1 | M | Landing → readout |
| QF-1003 | Retention cohorts | P1 | M | D1/D7/D30 |
| QF-1004 | Learning metrics | P1 | M | Hint-to-solve, dual proof |
| QF-1005 | Privacy controls | P1 | S | No PII; pseudonymize |
| QF-1006 | Experiment framework | P2 | L | Assignment, guardrails |

### E11 — Security and compliance

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-1101 | Threat model | P0 | M | STRIDE, data flows, mitigations |
| QF-1102 | Auth hardening | P1 | M | PKCE, cookies, CSRF, rate limits |
| QF-1103 | Execution sandbox | P1 | XL | No network; CPU/memory/time limits |
| QF-1104 | CSP and headers | P1 | S | No inline scripts in production |
| QF-1105 | Dependency and supply chain | P1 | M | Audit, lockfile, pinned images |
| QF-1106 | Privacy policy and DPA | P1 | M | Legal review |
| QF-1107 | Incident response runbook | P1 | M | Contacts, severity, comms |

### E12 — Deployment and reliability

| ID | Story | Priority | Size | Acceptance |
|---|---|---|---|---|
| QF-1201 | Production Containerfiles | P1 | M | Multi-stage, non-root |
| QF-1202 | Podman Quadlet units | P1 | M | Rootless, health checks |
| QF-1203 | nginx/Caddy reverse proxy | P1 | S | TLS, SPA fallback, compression |
| QF-1204 | Postgres backups | P1 | M | Nightly + WAL; restore test |
| QF-1205 | Observability stack | P1 | M | Logs, metrics, errors |
| QF-1206 | Status page | P2 | S | Public incidents |
| QF-1207 | Load and soak tests | P2 | M | Grading queue behavior |

---

## 3. Release gates

### Prototype gate

- All 36 problems pass SQL/pandas parity and starter incompleteness checks.
- App builds; no TypeScript errors; no console errors on core routes.
- Core flow works on desktop and mobile.
- Continue/Next up/step rail are consistent on every route.
- Light and dark themes pass contrast and keyboard checks.
- Dual proof works after both routes are solved, including the locked state.
- Saved results restore after reload; failed attempts do not erase them.
- Readout review gives specific missing-piece feedback.
- Artifact downloads open standalone in a browser.
- Five usability tests completed; activation blockers fixed.
- Docs and overview.html complete.

### Private beta gate

- Google Sign-In and Postgres persistence.
- Server-authoritative grading for at least SQL.
- Sandbox review passed.
- Analytics events firing; activation dashboard live.
- Backup and restore tested.
- Security checklist signed off.

### Public beta gate

- Billing and entitlements.
- Accessibility audit: zero critical/serious.
- Performance budgets met on mid-tier hardware.
- Support runbook and incident response.
- Content review complete for all published problems.

---

## 4. Dependencies and risks

| Dependency | Blocks | Mitigation |
|---|---|---|
| Pyodide CDN availability | pandas route | Self-host assets; retry; SQL fallback |
| DuckDB-WASM memory | Large queries | Row limits; small datasets; error recovery |
| Server sandbox | Authoritative grading | Start with SQL-only, add Python later |
| Content authoring capacity | 100+ problems | Templates, parameterization, contributors |
| Billing provider | Revenue | Use merchant of record; abstract entitlements |
| Google OAuth verification | Sign-in | Start in test mode; complete verification early |
| Solo-team operations | Reliability | Managed Postgres option; automation; runbooks |

---

## 5. Suggested sprint sequence

| Sprint | Focus | Output |
|---|---|---|
| 1 | Prototype hardening | All problems validated, mobile polish, docs |
| 2 | Usability and content QA | Five tests, content fixes, starter rules |
| 3 | Auth and persistence | Google OIDC, Postgres, progress merge |
| 4 | Server grading | SQL sandbox, hidden fixtures, result attestation |
| 5 | Analytics and admin | Activation funnel, content admin |
| 6 | Beta launch | Podman production, backups, support |
| 7 | Billing | Entitlements, checkout, webhooks |
| 8 | Portfolio and growth | Share cards, SEO pages, referral |
