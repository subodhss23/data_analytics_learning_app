# Test Strategy — Query & Frame

**Version:** 0.1  
**Scope:** Prototype, content pipeline, production beta  
**Principle:** A result is not “done” because it renders. It is done when the content, the checker, the route, and the learner state all agree.

---

## 1. Test layers

| Layer | What it protects | Tooling | When |
|---|---|---|---|
| Content schema | Structure, references, metadata | Python validation script | Every content build |
| Solution parity | SQL and pandas return the same result | Python + DuckDB + pandas | Every content build |
| Starter integrity | A starter must not already pass | Python + grader logic | Every content build |
| Unit | Normalization, formatting, chart transforms, storage | Vitest (recommended) | Every PR |
| Component | Editor, table, check panel, readout, route toggle | Testing Library | Every PR |
| End-to-end | Onboarding → run → check → readout → evidence | Playwright | Every PR / nightly |
| Accessibility | Keyboard, labels, contrast, live regions | axe + manual | Every release |
| Performance | Bundle, LCP, engine boot, query latency | Lighthouse + custom metrics | Every release |
| Security | Auth, CSP, sandbox, secrets, dependencies | Review + scanners | Every release |
| Visual regression | Landing, desk, path, workroom, evidence | Playwright screenshots | Every release |

---

## 2. Prototype commands

```bash
cd "app"
npm run typecheck
npm run build
npm run dev
```

Content build and validation:

```bash
cd ..
PYTHONPATH=/tmp/qf-deps python3 scripts/build_content.py
```

The content build fails if:

- A problem references a missing module, dataset, or table.
- SQL and pandas solutions do not match.
- A starter already passes the expected result.
- A hint count is not exactly three.
- Expected columns are empty or duplicated.
- A solution uses an unknown table or column.

---

## 3. Content test matrix

For every problem:

| Check | Expected |
|---|---|
| SQL solution runs | Yes |
| pandas solution runs | Yes |
| SQL and pandas result columns match | Exact |
| Row counts match | Exact |
| Values match within tolerance | Yes |
| Order matches when `ordered` is true | Yes |
| Starter SQL does not pass | Yes |
| Starter pandas does not pass | Yes |
| Hints are progressive and do not reveal the full answer | Review |
| Readout prompt is answerable from the result | Review |
| Chart hint is appropriate for the result shape | Review |
| Skills map to the problem’s actual cognitive work | Review |
| No PII or real organization data | Yes |
| Estimated minutes are realistic | Review |

For every dataset:

| Check | Expected |
|---|---|
| Deterministic generation with fixed seed | Yes |
| All tables load in DuckDB and pandas | Yes |
| Stated grain is correct | Yes |
| Relationships and keys documented | Yes |
| Intentional quality issues documented | Yes |
| File size under 5 MB | Yes |
| No real people or sensitive attributes | Yes |

For every lesson:

| Check | Expected |
|---|---|
| Objectives are specific and measurable | Yes |
| Content is route-specific | Yes |
| Code example is valid for the route | Yes |
| Checkpoint has a defensible answer | Yes |
| Related problem applies the lesson | Yes |
| Estimated minutes are realistic | Yes |

---

## 4. Critical end-to-end flows

### E2E-01 — First frame (SQL)

1. Visit `/`.
2. Choose SQL.
3. Complete onboarding.
4. Confirm the app lands directly in the first brief, not the desk.
5. Read the brief and schema.
6. Run the starter (expected to fail).
7. Request hint 1.
8. Fix the query.
9. Run and pass.
10. Open readout, write 80+ characters, save.
11. Return to desk and verify evidence.

**Pass:** check passes, readout saved, evidence appears, no console errors.

### E2E-02 — First frame (pandas)

Same as E2E-01 with the pandas route. Verify:

- First run shows Python/pandas loading state.
- Worker progress does not freeze the UI.
- Result matches the SQL expected result.
- A Python error shows a readable message and preserves code.

### E2E-03 — Route switch

1. Solve a problem in SQL.
2. Switch to pandas.
3. Verify starter or saved pandas code loads.
4. Solve in pandas.
5. Verify dual proof appears on the path and progress page, and opens the comparison drawer.

### E2E-04 — Persistence

1. Type code.
2. Wait for debounce.
3. Reload.
4. Verify code, hints, chart, and readout are restored.
5. Switch routes and verify both are preserved.

### E2E-05 — Hint and solution

1. Fail a check.
2. Open hints.
3. Reveal all three.
4. Verify model solution unlocks.
5. Open solution, switch solution route, close.
6. Verify hint drawer is closed and no overlay stacking.

### E2E-06 — Mobile

1. Visit landing at 390px.
2. Open onboarding and complete.
3. Open a problem.
4. Verify no horizontal page overflow.
5. Scroll to editor; run; verify result.
6. Open hints and readout.
7. Verify touch targets and tabs.

### E2E-07 — Case file

1. Open case files.
2. Open SaaS Growth.
3. Verify tables, grain, columns, preview.
4. Verify preview does not lead with internal sandbox accounts.
5. Open a brief from the case.

### E2E-08 — Project

1. Open a project.
2. Read tasks and rubric.
3. Write notes and save.
4. Reload and verify notes.
5. Verify project appears in evidence.

### E2E-09 — Pricing

1. Open pricing.
2. Verify free/Pro comparison is readable.
3. Click Pro CTA.
4. Verify honest prototype message, not a fake checkout.

### E2E-10 — Command palette

1. Press Cmd/Ctrl+K.
2. Search “join”.
3. Use arrow keys and Enter.
4. Verify navigation and focus restoration.

### E2E-11 — Clear-path navigation

1. Open `/desk`.
2. Confirm the masthead Continue button resolves to the next unfinished brief.
3. Open `/path` and confirm the Next up banner names the same brief and shows Start here on it.
4. Open a brief and confirm Continue is hidden; the step rail owns the next action.
5. Complete a readout and confirm the Frame complete bar offers the next brief.

**Pass:** no duplicate or ambiguous next action on any screen.

### E2E-12 — Dual proof

1. Solve a brief in SQL only.
2. Confirm the workroom shows **Dual proof 1/2** and a locked invitation to pandas.
3. Switch route and solve the same brief in pandas.
4. Confirm **Dual proof** opens the wide drawer with both code panes, verification states, and readouts.
5. Switch theme and repeat; confirm both modes remain readable.

**Pass:** no model solution is exposed for an unsolved route; no horizontal overflow; drawer closes with Escape and returns focus.

### E2E-13 — Theme

1. Clear `qf:theme`, emulate a dark system, reload.
2. Confirm `<html data-theme="dark">` before first paint.
3. Toggle to light; reload; confirm light persists.
4. Open Settings → Appearance and switch back.
5. Check landing, desk, path, workroom, chart, pricing, and settings in both modes.

**Pass:** no flash, no missing text, no light-on-light surfaces, `theme-color` updates.

### E2E-14 — Completed-frame replay (legacy fallback)

1. Use a solved state with no `lastResult` snapshot.
2. Reload the page.
3. Confirm the result tab explains that the frame is complete and offers **Run saved code**.
4. Run it; confirm the result table and chart return.

**Pass:** no empty result table sits next to a solved check.

### E2E-15 — Verified result snapshot

1. Solve a fresh brief.
2. Confirm localStorage contains `lastResult` with columns, rows, rowCount, capturedAt, and checks.
3. Reload.
4. Confirm the result table and chart restore without re-running.
5. Confirm the Saved result notice names the capture time and any truncation.
6. Fail a later attempt; confirm the snapshot is not erased.

**Pass:** the snapshot is bounded to 80 rows, the true row count is preserved, and the chart still renders.

### E2E-16 — Readout review

1. Open the readout on a solved brief.
2. Type a short answer with no number, action, or caveat.
3. Confirm the score is low and all four missing-piece messages appear.
4. Add a number, a next step, and a caveat.
5. Confirm the score reaches 4/4 and the verdict changes.

**Pass:** feedback is specific, not just red/green; the saved readout stores four booleans.

### E2E-17 — Portfolio artifact export

1. Complete a brief and save the readout.
2. Download the artifact from the Frame complete bar.
3. Open the HTML file in a browser.
4. Confirm the brief, code, result table, chart, readout, route, and date are present.
5. Repeat from a Progress artifact card.
6. Confirm the file has no external asset dependency.

**Pass:** the chart is embedded SVG; missing snapshots degrade gracefully with a note.

---

## 5. Unit and component tests

### Normalization

- Column name casing and whitespace.
- Numeric strings vs numbers.
- Dates and timestamps.
- Nulls and empty strings.
- Order-insensitive comparison.
- Numeric tolerance.
- Duplicate columns.

### Grader

- All checks pass.
- Missing column fails columns check.
- Extra rows fail row count.
- One wrong value fails values.
- Wrong order fails order only when ordered.
- Partial feedback names the first failure.
- No expected values leak in messages.

### Storage

- Version migration.
- Corrupt JSON fallback.
- Quota exceeded fallback.
- Reset clears code, profile, and progress.
- Demo seed is idempotent.

### Chart

- Suggest line for date + numeric.
- Suggest bar for category + numeric.
- Suggest scatter for two numeric.
- No chart for text-only result.
- Axis ticks are finite.
- Long category labels truncate.
- Table remains the source of truth.

### Theme

- Light is the default when the system is light.
- Dark is the default when the system is dark and no preference is stored.
- Toggling updates the page immediately, persists across reload, and updates `theme-color`.
- No flash of the wrong theme on first paint.
- Both modes pass contrast, keyboard, chart, and workroom smoke tests.
- Theme toggle is reachable in the masthead, mobile menu, and Settings.
- `theme-init.js` is present in the production build and runs before CSS.

### Readout

- Under 80 characters cannot save.
- Evidence heuristic requires a number.
- Action heuristic recognizes recommendation language.
- Caveat heuristic recognizes limitation language.
- Saved readout is attached to the correct route.

---

## 6. Accessibility tests

| Area | Test | Pass |
|---|---|---|
| Keyboard | Complete first frame without a mouse | Yes |
| Focus | Visible focus on all interactive elements | Yes |
| Route toggle | Arrow keys change route; `aria-checked` correct | Yes |
| Tabs | Arrow keys; `aria-selected`; panel association | Yes |
| Drawer | Focus enters; Escape closes; focus returns | Yes |
| Editor | Label, instructions, error announcement | Yes |
| Check panel | `role="status"` announces pass/fail | Yes |
| Chart | Summary and table alternative | Yes |
| Contrast | Body ≥ 4.5:1; large text ≥ 3:1 | Yes |
| Reduced motion | No transforms; no stamp rotation | Yes |
| Touch | Targets ≥ 44×44px | Yes |
| Zoom | 200% zoom without loss of functionality | Yes |
| Screen reader | VoiceOver smoke test on landing, problem, evidence | Yes |

---

## 7. Performance tests

| Metric | Budget | Method |
|---|---|---|
| Initial JS | < 180KB gzip | Build output |
| Landing LCP | < 2.5s p75 mobile | Lighthouse / RUM |
| App TTI | < 2.5s | Lighthouse |
| SQL first run | < 2.5s on 20 Mbps | Playwright timing |
| SQL subsequent run | < 1s | Playwright timing |
| pandas first run | < 12s on 20 Mbps | Playwright timing |
| pandas subsequent run | < 2s | Playwright timing |
| Chart render | < 150ms for 1,000 rows | Unit benchmark |
| Result table | 1,000 rows without freeze | Manual / component test |
| Layout shift | CLS < 0.1 | Lighthouse |

**Engine budgets**

- DuckDB-WASM chunk: ~45KB gzip (self-hosted WASM separate).
- Pyodide core + pandas: ~30MB first load; must show progress and cache.
- No Pyodide preload on landing.

---

## 8. Security tests

- SQL guard rejects `ATTACH`, `COPY`, `INSTALL`, `LOAD`, `CREATE`, `DROP`, `ALTER`, multiple statements.
- SQL guard allows `SELECT` and `WITH`.
- Python worker cannot read auth tokens or cookies.
- No secrets in client bundle.
- CSP has no `unsafe-eval` in production (Pyodide may require WASM allowances; document).
- OAuth state and PKCE verified.
- Session cookie `HttpOnly`, `Secure`, `SameSite=Lax`.
- CSRF on state-changing endpoints.
- Rate limits on auth, hints, submissions.
- Dependency audit has no high/critical.
- Container runs non-root, read-only root FS, no network for executors.
- Dataset files are read-only in production.

---

## 9. Cross-browser and device matrix

| Browser | Versions | Priority |
|---|---|---|
| Chrome / Edge | Current, current-1 | P0 |
| Safari | Current, current-1 | P0 |
| Firefox | Current | P1 |
| Mobile Safari | iOS current | P0 |
| Chrome Android | Current | P1 |

Devices:

- 390×844 (iPhone 14/15 class)
- 768×1024 (iPad)
- 1280×800 (laptop)
- 1440×900 (desktop)
- 1920×1080 (large desktop)

Minimum supported: 360px wide, 2GB RAM, 20 Mbps.

---

## 10. Visual regression

Capture and compare:

- Landing (desktop, mobile)
- Onboarding step 1
- Desk (with demo progress)
- Path (module open)
- Lesson
- Workroom (SQL pass, pandas pass, failure, hints, solution, readout, replay, saved result)
- Dual proof (wide, locked, light, dark)
- Theme (landing, workroom, settings)
- Portfolio artifact (HTML opened in browser)
- Datasets and detail
- Projects and detail
- Evidence
- Pricing
- Settings

Review for:

- Typography hierarchy and line breaks.
- Alignment to the grid.
- Rule weights and spacing.
- Overflow and clipping.
- Color contrast.
- Empty/loading/error states.
- Motion and reduced motion.

---

## 11. Release gate

A release cannot ship if any of these is true:

- Content build fails.
- A starter passes.
- SQL/pandas parity fails.
- TypeScript errors.
- Console errors on core routes.
- A P0 flow fails on desktop or mobile.
- Continue/Next up/step rail disagree about the next action.
- Dual proof or its locked state fails.
- A saved result snapshot is lost, unbounded, or renders an empty table.
- Readout review gives no specific missing-piece feedback.
- Artifact export misses the chart, result, or readout.
- Either theme has a contrast, overflow, or missing-surface failure.
- A keyboard-only flow is blocked.
- A serious/critical accessibility issue is open.
- A high/critical security issue is open.
- The production bundle exceeds the performance budget without a documented exception.
- A backup restore has not been tested in the last 30 days (production).

---

## 12. Known prototype gaps

- No server-authoritative grading; client checks are tamperable.
- No real auth; local profile only.
- No cross-device sync.
- No automated visual regression in CI yet.
- No automated axe run in CI yet.
- No RUM; performance is lab-only.
- No load test of a real grading queue.
- No Safari-specific test pass recorded yet.
- Legacy solved frames without a result snapshot still ask the learner to re-run saved code.

These are beta blockers where marked in `product_backlogs.md`.
