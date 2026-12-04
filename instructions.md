# Contributor Instructions — Query & Frame

**Audience:** Engineers, designers, content authors, and coding agents working on this repository.  
**Rule:** Read this before changing code or content. Do not invent product decisions that are already documented.

---

## 1. What this project is

Query & Frame is a practice-first data analysis studio. The prototype is a static React app with real SQL (DuckDB-WASM) and real pandas (Pyodide). There is no backend in v0.1. Production adds FastAPI, PostgreSQL, Google OIDC, and server-side grading.

Read in this order:

1. `README.md`
2. `prd.md`
3. `design.md`
4. `technical_design.md`
5. `content_authoring.md`
6. This file

---

## 2. Local setup

Prerequisites:

- Node.js 20+ (24+ recommended)
- npm 10+ (bundled with Node)
- Python 3.12+ (for content build)
- DuckDB Python package (`pip install duckdb`) for content validation
- A modern browser

Install:

```bash
cd app
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

Build:

```bash
npm run typecheck
npm run build
npm run preview
```

Content:

```bash
cd ..
python3 scripts/generate_datasets.py
PYTHONPATH=/tmp/qf-deps python3 scripts/build_content.py
```

The content build needs `duckdb`. If it is not installed:

```bash
python3 -m pip install --target /tmp/qf-deps duckdb
```

---

## 3. Repository map

```text
app/                 React/Vite prototype
  src/pages/         Route-level screens
  src/components/    Reusable UI
  src/lib/           engines, grading, storage, content helpers
  src/styles/        tokens, base, components, pages, workspace
  public/data/       CSV datasets
  public/duckdb/     self-hosted DuckDB-WASM bundles
  public/pyodide/    Pyodide worker
  public/theme-init.js  pre-paint light/dark bootstrap
content/             generated curriculum + datasets
scripts/             dataset generation and content build
docs (root *.md)     product, design, technical, security, SEO, tests
overview.html        visual architecture atlas
```

---

## 4. Coding standards

### TypeScript

- Strict mode is on. Do not use `any` unless there is no typed alternative, and comment why.
- Prefer explicit types at module boundaries.
- Do not disable errors with `@ts-ignore`; use `@ts-expect-error` only for a real library bug, with a comment.
- Keep components small and composable.
- Do not fetch data in presentational components.
- Use the existing `useProgress` context for learner state.
- Dual proof is derived from both route states; do not add a separate dual-proof flag or storage key.
- Result snapshots live on the route state, capped at 80 rows; do not store the full result.
- Artifact HTML is generated on demand by `lib/artifact.ts`; do not persist generated HTML.
- Readout review copy is derived from the four booleans; do not store prose.
- The global Continue action is hidden inside the workroom and lesson; the local step rail owns the next action there.

### React

- No business logic in styles or route components beyond orchestration.
- Every async surface has loading, empty, error, and success states.
- Every interactive element has a label, focus state, and keyboard behavior.
- Use semantic elements before ARIA.
- Do not add a dependency for something a small component can do.

### CSS

- Use tokens from `tokens.css`. No raw hex. New surfaces must work in both light and dark modes.
- Theme state lives in `ThemeProvider`; never read `qf:theme` directly in a component.
- No `!important` except for a documented accessibility override.
- No new breakpoint without updating the responsive map.
- Prefer rules and spacing over cards and shadows.
- Check 390px, 768px, 1024px, and 1440px.

### Content

- Do not hand-edit `content/curriculum.json`; edit the authored source and rebuild.
- Every problem must pass SQL/pandas parity and starter incompleteness.
- Do not change expected results silently. Increment `contentVersion`.
- Use synthetic data only.

---

## 5. Adding a page

1. Create `app/src/pages/YourPage.tsx`.
2. Add a route in `app/src/App.tsx`.
3. Add nav only if it belongs in the primary index.
4. Use `page-masthead` for the header.
5. Add responsive styles in `pages.css`.
6. Add empty/loading/error states.
7. Add a screenshot to the visual review.
8. Update `features.md` and `README.md` if the page is user-facing.

---

## 6. Adding a component

1. Search for an existing pattern first.
2. Define its anatomy, states, and accessibility behavior.
3. Add it to `design_system.md`.
4. Add it to the component inventory.
5. Use tokens, not raw values.
6. Test keyboard and screen-reader behavior.
7. Add it to the visual regression set if it is a primary surface.
8. Add light and dark variants to the screenshot set.

---

## 7. Changing the engine layer

- DuckDB is lazy-loaded. Do not import the WASM package at module top level.
- Pyodide runs in a module worker. Do not run it on the main thread.
- Every engine call must handle timeout, worker crash, and dataset load failure.
- Normalize rows at the engine boundary; the grader should receive plain JSON.
- Do not send auth tokens or PII to the worker.
- Self-hosted DuckDB assets live in `public/duckdb/`; update them deliberately.

---

## 8. Changing the checker

- The expected result is canonical. Do not special-case a learner’s output.
- Column names are case-insensitive; values are not.
- Numeric tolerance is per problem.
- Order-sensitive problems must declare it.
- Do not reveal expected values in failure messages.
- Add a test for every new normalization rule.

---

## 9. Git and PR checklist

- [ ] `npm run typecheck` passes.
- [ ] `npm run build` passes.
- [ ] Content build passes.
- [ ] Core flow tested manually or with Playwright.
- [ ] No console errors.
- [ ] No new raw hex or generic card patterns.
- [ ] Both light and dark themes checked.
- [ ] Dual proof checked from both routes and the locked state.
- [ ] Saved result restores after reload; failed attempts do not erase it.
- [ ] Readout review gives specific missing-piece feedback.
- [ ] Artifact download opens standalone with chart and readout.
- [ ] Mobile checked at 390px.
- [ ] Keyboard path checked.
- [ ] Docs updated.
- [ ] README screenshots refreshed if a primary surface changed.
- [ ] No secrets or PII.
- [ ] Commit message explains the why, not just the what.

### Commit style

```text
feat: add route-switch persistence
fix: prevent duplicate subscription periods
content: add SLA breach problem
design: tighten workroom hierarchy
docs: define production API contract
```

---

## 10. Design review before merge

Ask:

1. Does it look like Query & Frame, not a template?
2. Is the next action obvious?
3. Is any decoration competing with the work?
4. Are all states designed?
5. Does it work at 390px and 1440px?
6. Is it keyboard operable?
7. Is contrast sufficient?
8. Does motion have meaning?
9. Is the copy specific?
10. Would a Principal Product Designer ship it?

If any answer is no, iterate.

---

## 11. AI agent rules

- Treat the user’s request as the source of truth, but ask before inventing product decisions.
- Do not silently change content, datasets, or architecture.
- Read the relevant doc before editing.
- Run the build and tests after changes.
- Do not claim a feature works unless you verified it in the browser or a test.
- Do not add dependencies without a clear reason.
- Do not remove safety, accessibility, or validation checks to make a test pass.
- When unsure, stop and ask.

---

## 12. Troubleshooting

| Problem | Fix |
|---|---|
| `npm: command not found` | Install Node.js 20+ and use the npm bundled with it |
| DuckDB bundle 404 | Check `public/duckdb/` files |
| Pyodide fails to load | Check network/CDN; retry; SQL fallback |
| Content build fails on parity | Compare SQL and pandas outputs; fix logic, not expected |
| Starter passes | Add a missing judgment call |
| Type error in JSON import | Rebuild content; check schema |
| Mobile horizontal scroll | Check long code/tables, add `min-width: 0` and overflow guards |
| Toast overlaps a drawer | Reposition or reduce duration; never stack two drawers |
| Progress not persisting | Check localStorage quota and version |
| CSS change not appearing | Vite HMR; hard refresh; check selector specificity |
