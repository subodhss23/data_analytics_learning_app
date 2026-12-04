# Feature Catalog — Query & Frame

**Version:** 0.1  
**Status:** Prototype implemented; production features marked  
**Source of truth for scope:** `prd.md`

Legend: **P** = prototype complete, **B** = beta / next, **L** = later.

---

## 1. Acquisition and onboarding

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-01 | Editorial landing page | P | Route-aware hero, real brief preview, product thesis, three-step explanation, path, progress, pricing | A first-time visitor can explain the product in one sentence; CTAs work |
| F-02 | Route choice at first visit | P | SQL or pandas before account creation | Choice persists and sets path default |
| F-03 | Lightweight onboarding | P | Goal, experience, daily minutes, name; lands in the first brief | Saves locally; can be changed in settings; no dashboard detour |
| F-04 | Demo desk | P | One-click seed of a realistic profile with four days of evidence | Demo is clearly labeled; reset available |
| F-05 | Google Sign-In | B | OIDC with secure server session | User can sign in, link demo progress, sign out |
| F-06 | Returning-user routing | P | Returning profile lands on desk; start page offers return/reset | No accidental progress reset |
| F-07 | Pricing page | P | Free/Pro comparison and FAQ | Buttons are honest about prototype limits |
| F-08 | Public SEO pages | B | Indexable curriculum, routes, and article templates | Metadata, canonical, structured data pass |

## 2. Learning path and content

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-09 | Six-module path | P | Route-aware modules with lessons and problems | Progress visible; current module open |
| F-10 | 24 lessons | P | Route-specific lessons with objectives, prose, code, checkpoint | Mark complete; next item suggested |
| F-11 | 36 problems | P | Realistic briefs with deterministic checks | Every problem passes SQL/pandas parity validation |
| F-12 | Route switching per problem | P | Same brief, different starter and saved code | Code for each route preserved; no data loss |
| F-13 | Dual proof | P | Solve the same brief in both routes | Badge and evidence update; comparison available after both routes solve (F-72) |
| F-14 | Two portfolio projects | P | Multi-step briefs with tasks, rubric, notes | Notes saved; project appears in evidence |
| F-15 | Six case files | P | Dataset explorer with table grain, data dictionary, preview | Preview loads; internal accounts excluded |
| F-16 | Recommended next action | P | Persistent Continue, Next up banner, and Start here marker resolve to the first unfinished brief | One primary CTA; hidden inside task pages where the local step rail owns the next action |
| F-17 | Nothing locked | P | Exploration is allowed; path is a recommendation | No false gates in prototype |
| F-18 | Content versioning | P | Curriculum has a version and revision | Version shown in settings |
| F-19 | Parameterized variants | L | Generate new datasets/problems from a template | Solver and expected results validated automatically |

## 3. Workroom

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-20 | SQL execution | P | DuckDB-WASM in the browser | Real query; p95 under 1.5s after boot |
| F-21 | pandas execution | P | Pyodide worker with pandas | Real DataFrame; error surfaced clearly |
| F-22 | Lazy engine loading | P | Engines load on first run | Initial JS under 180KB gzip |
| F-23 | Schema browser | P | Tables, grain, row counts, columns, notes | Used tables highlighted |
| F-24 | Code editor | P | Line numbers, syntax highlighting, Tab, Cmd/Ctrl+Enter | Editor remains responsive while running |
| F-25 | Result table | P | Sortable, paginated, export CSV, null formatting | 1,000+ rows display without freezing |
| F-26 | Chart studio | P | Bar, line, scatter; x/y controls | Chart derives from result; table remains |
| F-27 | Deterministic check | P | Columns, row count, values, order | Partial feedback; no expected values leaked |
| F-28 | Three-level hints | P | Nudge, strategy, reveal | Sequential; usage tracked |
| F-29 | Model solution | P | SQL and pandas model, explanation | Unlocks after failed check or 3 hints |
| F-30 | Analysis readout | P | Prompt, rubric, four-part review, save | 80+ chars; 0–4 review with missing-piece feedback; saved with route |
| F-31 | Route-aware persistence | P | Code, hints, readout, chart, support state, and last verified result per route | Reload restores saved state, including result and chart; legacy frames without a snapshot offer replay |
| F-32 | Mobile workroom | P | Full brief, editor, result; mobile Run | No horizontal page overflow |
| F-33 | Server-authoritative grading | B | Do not trust client result for paid proof | Sandboxed execution; result hash |
| F-34 | AI hint coach | B | Context-aware Socratic hint | Never reveals solution; rate limited |
| F-35 | Collaborative notes | L | Shared annotations for teams | Permissions; audit |

## 4. Progress and evidence

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-36 | Local progress | P | localStorage with versioned schema | Survives refresh; reset available |
| F-37 | Desk metrics | P | Problems, lessons, streak, weekly activity, dual proof | All derived from real state |
| F-38 | Progress page | P | Skill map with proofs and routes | Each skill links to source problems |
| F-39 | Portfolio artifacts | P | Readout cards from completed briefs | Open artifact returns to problem |
| F-40 | Export result CSV | P | Download result table | CSV has headers and exact values |
| F-77 | Verified result snapshots | P | Last successful result + checks per route | Reopens solved frame with result and chart; 80-row cap explained |
| F-78 | Readout review | P | 0–4 review of answer, evidence, next step, caveat | Specific missing-piece guidance; live region |
| F-79 | Portfolio artifact export | P | Self-contained HTML with brief, code, result, chart, readout | Downloads from workroom and Progress; no external assets |
| F-41 | Export progress JSON | P | Download local progress | Valid JSON; import later |
| F-42 | Streak repair | B | Repair a missed day with a short drill | No punitive loss loop |
| F-43 | Public portfolio share card | B | Share a single artifact | Visibility controls; no PII |
| F-44 | PostgreSQL persistence | B | Server progress and evidence | Merge local progress on first sign-in |
| F-45 | Cross-device sync | B | Resume on another device | Conflict resolution defined |
| F-46 | Certificates | L | Verified completion | Only after server-authoritative work |

## 5. Content operations

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-47 | Content schema validation | P | Every problem/lesson/dataset checked | Build fails on schema error |
| F-48 | SQL/pandas parity validation | P | Both solutions must match | Build fails on mismatch |
| F-49 | Starter validation | P | A starter must not already pass | Build fails if starter passes |
| F-50 | Dataset generation | P | Deterministic synthetic data | Same seed produces same CSVs |
| F-51 | Data dictionary | P | Table grain, columns, notes | Visible in case file and workroom |
| F-52 | Admin CMS | B | Draft/review/publish, audit | Non-engineer can publish a problem |
| F-53 | Automated content QA | B | Link checks, hint review, readability | Report in CI |
| F-54 | Localization | L | Interface and content locale | RTL support; translated content strategy |

## 6. Growth and commerce

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-55 | Free core | P | Modules 1–2, 12 briefs | No account wall in prototype |
| F-56 | Pro pricing | P | $24/mo or $180/year hypothesis | UI honest; no fake checkout |
| F-57 | Subscription billing | B | Stripe or merchant of record | Webhooks, entitlements, refunds |
| F-58 | Team seats | L | Shared progress and custom briefs | SSO, admin, invoicing |
| F-59 | Referral loop | L | Share a free brief | Abuse-resistant |
| F-60 | Interview mode | L | Timed, hidden-test practice | Server-side assessment |

## 7. Platform and operations

| ID | Feature | Status | Description | Acceptance |
|---|---|---|---|---|
| F-61 | Static build | P | Vite production bundle | Build passes; assets cacheable |
| F-62 | Podman deployment | B | Rootless containers on AlmaLinux | Health checks, TLS, backups |
| F-63 | Google OIDC | B | Production auth | PKCE, secure cookies, CSRF |
| F-64 | PostgreSQL schema | B | Production relational model | Migrations tested; RLS |
| F-65 | Observability | B | Logs, metrics, errors, traces | Alerts for grading and engine failures |
| F-66 | Analytics | B | Event taxonomy and dashboards | Privacy-respecting; no PII |
| F-67 | Accessibility audit | B | WCAG 2.2 AA | Zero critical/serious issues |
| F-68 | Performance budgets | P/B | JS, LCP, engine boot | Measured in CI and RUM |
| F-69 | Security review | B | Threat model and sandbox | No high/critical findings |
| F-70 | Backup and restore | B | DB and object storage | Restore tested monthly |
| F-71 | Light and dark modes | P | Persisted theme, system default, no flash | Both modes pass contrast and are keyboard reachable |
| F-72 | Dual proof comparison | P | Side-by-side SQL/pandas code, readouts, and verification state | Unlocks only after both routes are solved; locked state invites the second route |
| F-73 | Workroom step rail | P | Read the brief, Run and check, Write the readout | Current step distinct; step 3 unlocks after a passing result |
| F-74 | Completion next action | P | Next brief or back to path after readout save | Appears only after solved plus saved readout |
| F-75 | Completed-frame replay | P | Explains why the result is empty and re-runs saved code | No misleading empty table on a solved frame |
| F-76 | Theme toggle | P | Masthead, mobile menu, and Settings | Persists; accessible label; no flash |

---

## 8. Deliberately not building

- Video courses or a content marketplace.
- A general-purpose notebook.
- Multiplayer editing in v1.
- A social feed or leaderboard.
- AI that writes the full answer before an attempt.
- Native mobile apps in the first year.
- R or Julia routes in v1.
- Enterprise SSO in the first release.
