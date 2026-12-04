# Accessibility — Query & Frame

**Standard:** WCAG 2.2 AA  
**Scope:** Marketing pages, learner workspace, charts, editor, overlays, and content.  
**Status:** Designed for accessibility; automated and manual audits are beta gates.

---

## 1. Commitments

1. A learner can complete the first frame with a keyboard only.
2. Every chart has a data-table equivalent.
3. Color is never the only signal for pass/fail, route, difficulty, or status.
4. Focus is always visible and follows a logical order.
5. Motion respects `prefers-reduced-motion`.
6. Text meets contrast requirements at every size.
7. Touch targets are at least 44×44px.
8. Errors identify the field, the problem, and the fix.

---

## 2. Keyboard map

| Surface | Keys | Behavior |
|---|---|---|
| Skip link | Tab | Moves focus to main content |
| Masthead | Tab / Shift+Tab | Moves through nav, search, Continue, route, theme, profile |
| Route toggle | Arrow keys | Changes route; `aria-checked` updates |
| Tabs | Arrow keys | Moves between Result / Chart / Readout |
| Workroom step 3 | Enter / Space | Opens the readout after a passing result |
| Dual proof | Enter / Space | Opens the comparison or locked invitation |
| Theme toggle | Enter / Space | Switches light/dark; label announces the destination mode |
| Editor | Tab | Inserts two spaces |
| Editor | Cmd/Ctrl+Enter | Runs the query/cell |
| Hint drawer | Escape | Closes and returns focus |
| Solution drawer | Escape | Closes and returns focus |
| Dual proof drawer | Escape | Closes and returns focus |
| Continue / Next up | Enter | Opens the next unfinished brief |
| Command palette | Cmd/Ctrl+K | Opens |
| Command palette | Arrow keys | Moves through results |
| Command palette | Enter | Navigates |
| Command palette | Escape | Closes |
| Modal | Escape | Closes |

---

## 3. Screen reader behavior

- Page titles are unique and descriptive.
- The route toggle uses `role="radiogroup"` / `role="radio"`.
- Workroom tabs use `role="tablist"` / `role="tab"`.
- The check panel is a polite live region; pass/fail is announced in text.
- The step rail exposes the current step as text, not color alone.
- The readout review announces its verdict and score changes politely; missing-piece guidance is text.
- The Saved result notice names the capture time and truncation in text.
- Every artifact download control has an accessible name, including per-artifact buttons on Progress.
- Dual proof panes have accessible names (`SQL route`, `pandas route`); the proof strip states both routes are verified.
- The theme toggle’s accessible label names the mode it will switch to.
- The editor has a visible label and an accessible name.
- Errors are announced via `role="alert"` or a live region.
- Charts use `role="img"` with a summary and a `<desc>`.
- The result table is the chart’s text alternative.
- Drawers use `role="dialog"`, `aria-modal="true"`, and a labelled title.
- Decorative SVG is `aria-hidden="true"`.
- Native `<details>` and `<summary>` are used for progressive disclosure where possible.

---

## 4. Contrast

| Pair | Ratio | Use |
|---|---:|---|
| `#141311` on `#F3EFE6` | 16.4:1 | Primary text |
| `#4C4842` on `#F3EFE6` | 7.9:1 | Secondary text |
| `#6B655C` on `#F3EFE6` | 5.0:1 | Metadata |
| `#6B655C` on `#EAE4D7` | 4.55:1 | Metadata on callouts |
| `#A62F1A` on `#F3EFE6` | 6.0:1 | Small accent text |
| `#C13D25` on `#F3EFE6` | 4.6:1 | Accent text / UI |
| White on `#C13D25` | 4.6:1 | Run/complete buttons |
| `#F2ECE1` on `#1B1A17` | 14.8:1 | Dark-mode primary text |
| `#A89E90` on `#1B1A17` | 6.6:1 | Dark-mode metadata |
| `#1B1A17` on `#E8664A` | 5.3:1 | Dark-mode accent button text |

Rules:

- Body text ≥ 4.5:1; large text ≥ 3:1.
- Small accent text uses `--vermilion-dark`.
- The vermilion is not used for long body copy.
- Focus ring `#2F6B8A` is visible against paper and code.

---

## 5. Motion

- Page enter 220ms, drawer 220ms, rule 320ms, chart 480ms.
- No parallax, scroll-jacking, flashing, or infinite decoration.
- `prefers-reduced-motion` removes transforms and shortens durations.
- The success stamp rotates only when motion is allowed.
- Loading pulses are gentle and do not flash.

---

## 6. Responsive and touch

- 360px minimum width.
- 44×44px minimum target.
- No horizontal page scroll; code and tables scroll within their own surfaces.
- Mobile workroom uses document flow, not a squeezed split.
- Sticky actions never cover the focused field.
- Text remains readable at 200% zoom.

---

## 7. Forms and errors

- Every input has a visible label.
- Errors are adjacent to the field and summarized at the top for long forms.
- Placeholder text is not the only label.
- Disabled controls are announced and explain why.
- The readout character counter is text, not color-only.

---

## 8. Charts

- Title states the claim.
- Subtitle includes the time window and denominator.
- Axis labels include units.
- Data table is always available.
- Do not rely on color alone to distinguish series.
- Limit bars to 18 categories.
- Provide a summary for screen readers.

---

## 9. Testing plan

### Automated

- axe-core on landing, desk, path, workroom, evidence, pricing, settings, and the dual-proof drawer.
- Lighthouse accessibility score ≥ 95.
- Keyboard tab-order snapshot.
- Contrast token check.

### Manual

- VoiceOver on macOS: landing → onboarding → problem → run → check → readout.
- Keyboard-only: complete the first frame.
- 200% zoom: workroom and path.
- Reduced motion: no transforms.
- Mobile screen reader: landing, problem, and dual proof.
- Dual proof: keyboard open/close, pane order, locked state.
- Artifact export: keyboard trigger, downloaded HTML heading order and table headers.
- Theme: toggle in masthead, mobile menu, and Settings; no wrong-theme flash.
- High contrast / forced colors: check editor and buttons.

### Beta gate

- Zero critical or serious issues.
- No keyboard traps.
- No unlabeled controls.
- All P0 flows keyboard-complete.
- Charts have table alternatives.

---

## 10. Known gaps

- No automated axe run in the prototype CI yet.
- The editor uses a transparent textarea overlay; high-contrast mode needs a manual check.
- The chart tooltip is native `<title>`; a richer focusable tooltip is a later enhancement.
- The mobile workroom is long; a collapsible brief would improve the experience.
- The documentation atlas is not yet audited with a screen reader.
- The dual-proof drawer has been checked visually but not with VoiceOver/NVDA yet.
- The completed-frame replay prompt is not persisted as a result snapshot; it is a recovery state.
