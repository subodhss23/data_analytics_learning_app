# Design System — Signal & Ink

**Product:** Query & Frame  
**Version:** 0.1  
**Implementation:** `app/src/styles/`  
**Design source of truth:** `design.md` for creative direction; this file for tokens, components, and rules.

---

## 1. Purpose

Signal & Ink is the product’s visual and interaction system. It exists to make a dense analytical workspace feel calm, editorial, and trustworthy — not like a generic analytics dashboard.

The system is deliberately small. It should be easy for one designer and one engineer to keep coherent. New components are added only when an existing pattern cannot carry the meaning.

---

## 2. System principles

1. **The work is the brightest thing.** Code, result, chart, and readout have the highest contrast.
2. **Structure is felt, not seen.** Rules, alignment, and whitespace create order before borders and boxes.
3. **One accent, used with intent.** Vermilion marks the live, the current, the action, and the completed stamp.
4. **Paper and ink, not glass and gradients.** Surfaces are warm, flat, and tactile. The code plate is the one dark object.
5. **Motion is mechanical and editorial.** It orients and confirms. It does not bounce, float, or decorate.
6. **Every state is designed.** Empty, loading, error, partial, success, locked, and reduced-motion.

---

## 3. Tokens

### 3.1 Color

| Token | Value | Role |
|---|---|---|
| `--paper` | `#F3EFE6` | Page background |
| `--paper-2` | `#EAE4D7` | Secondary surface, callout, table stripe |
| `--paper-3` | `#DFD7C7` | Muted surface, pressed state |
| `--ink` | `#141311` | Primary text, solid action |
| `--ink-soft` | `#4C4842` | Body secondary |
| `--ink-mute` | `#6B655C` | Metadata, captions |
| `--rule` | `#D2C8B8` | Hairline |
| `--rule-strong` | `#B8AC98` | Emphasized border |
| `--vermilion` | `#C13D25` | Accent, live, current, run |
| `--vermilion-dark` | `#A62F1A` | Hover, small text |
| `--vermilion-wash` | `#F3D9D1` | Error wash, accent wash |
| `--forest` | `#1E3B32` | Success, secondary data |
| `--forest-wash` | `#DCE6DF` | Success wash |
| `--ochre` | `#B07A23` | Warning, data series |
| `--ochre-wash` | `#F1E4C9` | Warning wash |
| `--sky` | `#4F7180` | Info, scatter series |
| `--sky-wash` | `#DBE5E9` | Info wash |
| `--code-bg` | `#171614` | Editor and code plate |
| `--code-bg-2` | `#1E1D1A` | Editor header/status |
| `--code-ink` | `#EDE7DA` | Code text |
| `--code-mute` | `#8E877B` | Code metadata |
| `--code-rule` | `#302D28` | Code border |
| `--focus` | `#2F6B8A` | Focus ring |

**Rules**

- Do not introduce a new hex without adding it here. Derive a shade from an existing token when possible.
- Vermilion is never a large background except the Run button and the final CTA.
- Small text in vermilion uses `--vermilion-dark`, not `--vermilion`.
- Data series use forest, ochre, sky, vermilion, and plum. Do not use rainbow palettes.

### 3.2 Type

| Role | Family | Weight | Size / line | Use |
|---|---|---|---|---|
| Display XL | Fraunces | 300–400 | clamp(3.6rem, 8.4vw, 7.4rem) / 0.9 | Landing hero |
| Display L | Fraunces | 300–400 | clamp(2.4rem, 5vw, 4.6rem) / 0.98 | Page titles |
| Display M | Fraunces | 400–500 | 28–38px / 1.05 | Section titles, problem titles |
| Heading | Fraunces | 500 | 20–24px / 1.15 | Module, card, drawer titles |
| Body | Instrument Sans | 400 | 16px / 1.6 | Reading |
| Body S | Instrument Sans | 400 | 13–14px / 1.55 | UI, briefs |
| Label | Instrument Sans | 600–700 | 10–11px / 1.2, tracking 0.12–0.16em | Kickers |
| Data | IBM Plex Mono | 400–500 | 11–14px, tabular | Tables, counts |
| Code | IBM Plex Mono | 400 | 12–13px / 1.65 | Editor, code blocks |

**Rules**

- Body measure: 66–68ch. Brief measure: 58ch.
- Display serif is not used for buttons, labels, or controls.
- Uppercase only for labels and stamps. Never set a sentence in all caps.
- Use `font-variant-numeric: tabular-nums` for numeric columns.
- Minimum reading size on mobile: 15px; body copy remains 16px where possible.

### 3.3 Spacing

Base unit: 4px.

`4, 8, 12, 16, 24, 32, 48, 64, 96, 128`

- Page gutter: 24px mobile, 48px desktop.
- Section gap: 64–112px.
- Component gap: 8–24px.
- Vertical rhythm: 8px baseline; 1.1em paragraph gap.

### 3.4 Radius and elevation

| Token | Value | Use |
|---|---|---|
| `--radius-sm` | 2px | Buttons, inputs, panels |
| `--radius-md` | 4px | Modals, small surfaces |
| `--radius-lg` | 8px | Drawers only |
| `--radius-pill` | 999px | Route toggle, status pills |

- No large rounded cards. Editorial panels use rules and background shifts.
- Only overlays receive large shadows. A 1px rule is the default separation.
- Hover lift is 1px, not a shadow bloom.

### 3.5 Motion

| Interaction | Duration | Easing |
|---|---|---|
| Page enter | 220ms | `cubic-bezier(0.2, 0.7, 0.2, 1)` |
| Drawer/modal | 220ms | `cubic-bezier(0.2, 0.7, 0.2, 1)` |
| Rule draw | 320ms | ease-out |
| Chart draw | 480ms | ease-out |
| Hover | 120ms | ease |
| Stamp | 360ms | `cubic-bezier(0.2, 0.8, 0.2, 1)` |

- No parallax, scroll-jacking, cursor followers, or infinite decoration.
- `prefers-reduced-motion` removes transforms and sets durations to 0.01ms.
- Motion must communicate: orientation, change, confirmation.

### 3.6 Layout
### 3.7 Theme modes

Signal & Ink ships in light and dark modes. The dark mode is a warm charcoal reading environment, not a neon terminal. The same semantic roles apply; only the values change.

| Role | Light | Dark |
|---|---|---|
| Page | `#F3EFE6` | `#1B1A17` |
| Secondary surface | `#EAE4D7` | `#23211D` |
| Primary text | `#141311` | `#F2ECE1` |
| Secondary text | `#4C4842` | `#D1C8BA` |
| Muted text | `#6B655C` | `#A89E90` |
| Accent | `#C13D25` | `#E8664A` |
| Success | `#1E3B32` | `#8FC5A8` |
| Code plate | `#171614` | `#0E0D0C` |

**Rules**

- Dark mode is selected by `data-theme="dark"` on `<html>`.
- The preference is stored in `qf:theme`; first visit follows `prefers-color-scheme`.
- A small inline script applies the theme before paint to prevent a flash.
- The toggle is in the masthead, the mobile menu, and Settings. It is labeled “Switch to dark mode” or “Switch to light mode,” naming the destination.
- Inverted surfaces (field notes, Pro pricing, how-it-works, CTA) use explicit `--invert-bg` / `--cta-bg` tokens so they stay dark in both modes.
- Inputs, result tables, chart canvases, and hover tints use semantic tokens, never hardcoded white alpha.
- Both modes must pass the same contrast and keyboard checks.


- Max width: 1440px. Workroom max: 1620px.
- 12-column grid, 24px gap on desktop.
- Asymmetric splits: hero 7/5, workroom 38/62, lesson 1fr/300px, desk 1fr/274px.
- Breakpoints: 480, 768, 1024, 1280, 1536.
- Mobile: one column, bottom-safe actions, no squeezed split panes.
- Tables scroll horizontally; do not collapse into unreadable cards.

---

## 4. Components

### 4.1 Button

**Variants:** `btn--ink` (primary), `btn--vermilion` (run/complete), `btn--ghost` (secondary), `text-btn` (inline).

**States:** default, hover (1px lift), active, focus-visible (2px focus ring), disabled (42% opacity), loading (label change + pulse).

**Rules**

- Every button uses a verb: “Run query,” “Check result,” “Write readout.”
- One primary action per screen. The workroom’s primary is Run.
- Do not use icon-only buttons for primary actions.
- Minimum touch target: 44×44px on mobile.

### 4.2 Route toggle

**Anatomy:** pill container, two options, active ink fill.

**Behavior:** radio semantics; keyboard arrows; persists globally; confirms code preservation on switch.

**Rules**

- Never present it as a permanent account setting only. It is a lens on the work.
- On mobile, it remains visible in the workroom top bar.

### 4.3 Kicker

Uppercase label with optional 24px vermilion rule. Used for section context, not for every heading.

**Rules:** no more than one kicker per block; no decorative duplication.

### 4.4 Progress measure

5px track (3px compact), forest fill, optional label and value.

**Rules:** show a real numerator and denominator. Do not use a progress bar for a fake loading state; use the loading pattern.

### 4.5 Stamp

Rotated 2px outline stamp for completion: `FRAMED`, `READOUT SAVED`, `DUAL PROOF`.

**Rules:** use once per completion moment. Do not animate it repeatedly. Respect reduced motion.

### 4.6 Schema browser

Accordion of tables with grain, row count, columns, and notes. The first used table opens on desktop; all collapsed on mobile.

**Rules:** keep the schema in the brief pane, not a separate page. Highlight the tables used by the current problem.

### 4.7 Code editor

Dark plate with line numbers, syntax highlighting, visible caret, and a translucent selection.

**Anatomy:** gutter, highlight layer, textarea, header (file name, reset, mobile run), status bar.

**Rules**

- The editor is the highest-contrast object.
- `Cmd/Ctrl + Enter` runs.
- Tab inserts two spaces.
- Never auto-run on mount.
- Do not block typing while a query runs.
- Show engine state, row count, and duration below the editor.
- Cap height at 380px desktop / 320px mobile; scroll inside.

### 4.8 Code block

Static code plate with language label and copy action. Long lines wrap in lesson and drawer contexts; hero and workroom snippets may scroll.

### 4.9 Result table

Monospace, sticky header, sortable columns, numeric right alignment, row numbers, export CSV.

**Rules**

- Show the first 80 rows with “Show all.”
- Result table is the source of truth; the chart is a view.
- Nulls display as `—`.
- Do not hide the table behind the chart tab.

### 4.10 Chart studio

Bar, line, scatter. Controls for type, x, and y. Responsive SVG with accessible summary and native tooltips.

**Rules**

- One axis, one idea. Do not overlay unrelated scales.
- Zero baseline for bars. Lines may start at zero; label the axis.
- Limit bars to 18 sorted categories.
- Always provide the result table equivalent.

### 4.11 Check panel

Shows pass/fail checks for runs, columns, row count, values, and order. Includes hint and model-solution actions.

**Rules**

- One failing check is more useful than a wall of red.
- Never reveal expected values in the failure message; name the row and column.
- A correct result is not completion until the readout is saved.
- Model solution unlocks after one failed check or three hints.

### 4.12 Hint ladder

Three levels: nudge, strategy, reveal. Each is unlocked sequentially.

**Rules**

- Hints never reduce a score, but they change the evidence note to “solved with support.”
- Do not auto-open hints.
- Do not reveal the full solution in hint 3.

### 4.13 Readout

A short memo composer with prompt, rubric, review, and save.

**Rules**

- Minimum 80 characters to save.
- Show a 0–4 review: answer, evidence, action, caveat.
- Missing criteria get a specific next move, not just a red dot.
- Announce score/verdict changes politely.
- Do not publicly share by default.
- Model structure, not model prose.

### 4.14 Drawer / modal

Right-side drawer for hints and solutions; centered modal for confirmations. Escape closes, overlay click closes, body scroll locks, focus moves into the panel.

**Rules:** use a drawer for contextual work, a modal for decisions. Never stack two drawers without closing the first.

### 4.15 Toast

Brief confirmation at bottom left, auto-dismiss 3.8s, dismissible, `aria-live="polite"`.

**Rules:** do not use a toast for information that must persist. Do not duplicate the check panel’s success message more than once.

### 4.16 Primary navigation

**Labels:** Home, Learn, Datasets, Projects, Progress. The product can still use “desk,” “path,” and “case file” inside page copy, but the primary navigation uses plain language.

**Rules**

- One persistent Continue action on non-task pages, resolving to the next unfinished brief.
- Hide the global Continue inside the workroom and lesson reader; the page’s own step rail or footer CTA owns the next action.
- On mobile, the same Continue action appears inside the menu.
- The current page is underlined in vermilion; the rest recede.

### 4.17 Next-step components

**Continue** — a compact primary button in the masthead, 34px tall. It resolves to the next unfinished brief. Hidden inside the workroom and lesson reader.

**Next up** — a bordered banner on Learn: 130px label column, fluid brief body, actions at right. Includes the brief number, title, module, time, difficulty, **Start this brief**, and an optional prep-lesson link. Stacks at 980px.

**Start here** — a small vermilion chip with accent-foreground text. Used only on the first unfinished problem and the first-run desk card.

**Step rail** — three equal segments above the workroom: Read the brief, Run and check, Write the readout. Completed steps use a forest circle; the active step uses vermilion; step 3 is disabled until the result passes. Scrolls horizontally on mobile.

**Completion bar** — appears only after a passing result plus a saved readout. Offers **Next brief**, **Download artifact**, and **Back to the path**.

**Saved result** — a compact notice above the result, with capture time, true row count, and truncation. **Re-run to refresh** replaces it. Legacy solved frames without a snapshot use the replay state.

**Portfolio artifact** — a self-contained HTML download. Workroom trigger sits in the completion bar; Progress exposes a per-card download icon with an accessible name.

### 4.18 Dual proof

A comparison drawer for a brief solved in both routes.

- Trigger: **Dual proof** in the workroom header; **Dual proof 1/2** with a lock when only one route is solved.
- Width: 980px when both routes are solved; 560px for the locked invitation.
- Content: proof strip, two equal panes (SQL and pandas), code plate, readout, verified state, and a closing mental-model note.
- Locked state: completed route marked, missing route waiting, one action to switch.
- Mobile: full-width drawer, panes stacked.

### 4.19 Empty, loading, error states

| State | Pattern |
|---|---|
| Empty | Invitation + one action, never fake data |
| Loading | Inline progress, skeleton table, engine label, escape hatch |
| Error | What happened, what to do, code preserved |
| Partial | Show passed checks and the first failure |
| Success | Quiet confirmation, next action |
| Locked | Explain why and what unlocks it |

---

## 5. Content design rules

- Sentence case for UI; uppercase only for labels.
- No “Submit.” Use the object: “Save the readout.”
- No “Oops.” Use “The query stopped at line 4.”
- No exclamation marks in system messages.
- Units always: `$1.2M`, `12.4%`, `46 min`.
- Voice: direct, literate, specific, generous. Never cute at the cost of clarity.

---

## 6. Accessibility

- WCAG 2.2 AA.
- All text ≥ 4.5:1; body text target 7:1.
- Focus-visible 2px ring, 2px offset.
- Route toggle uses radiogroup semantics; tabs use `role="tablist"`.
- Check results use `role="status"` and are not color-only.
- Charts have `role="img"`, a summary, and a table equivalent.
- Editor has a label, instructions, and an error live region.
- Touch targets ≥ 44×44px.
- Reduced motion respected.
- No autoplay, no flashing, no text in images.

---

## 7. Implementation map

| Token / component | File |
|---|---|
| Colors, type, spacing, motion | `app/src/styles/tokens.css` |
| Reset, base type, prose, buttons, fields | `app/src/styles/base.css` |
| Shell, overlays, code, tables, chart, check, hints, readout, command | `app/src/styles/components.css` |
| Landing, onboarding, desk, path, lesson, case files, projects, evidence, pricing, settings | `app/src/styles/pages.css` |
| Workroom split, editor, output, solution | `app/src/styles/workspace.css` |

**Rules**

- No raw hex in components; use variables.
- No inline styles except computed widths/heights and SVG coordinates.
- No new component without a state matrix.
- No new font family.

---

## 8. Design review checklist

Before merge:

1. Does it look like Query & Frame, not a template?
2. Is the next action obvious within three seconds?
3. Is any decoration competing with the work?
4. Are empty, loading, error, partial, success, and locked states present?
5. Does it work at 390px, 768px, 1024px, and 1440px?
6. Is it keyboard operable?
7. Is contrast sufficient for small text?
8. Does motion have meaning and respect reduced motion?
9. Is the copy specific and human?
10. Would a Principal Product Designer ship this?

If any answer is no, iterate.
