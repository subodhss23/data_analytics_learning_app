# Design — Signal & Ink

**Product:** Query & Frame  
**Creative direction:** Signal & Ink — an editorial data newsroom for people learning to think like analysts.  
**Design owner:** Creative Director / Principal Product Designer  
**Status:** v0.1, implemented in the prototype

---

## 1. The creative idea

Most analytics learning products look like dashboards. Most dashboards look like every other dashboard: a field of rounded cards, a blue accent, a sidebar of icons, and a number in a box.

Query & Frame should look like a **printed analysis journal that happens to run code**.

The screen is a page. The layout is set in columns and rules. The typography carries hierarchy. The data is set in tabular mono. A single vermilion accent marks the live, the current, the important. When the learner runs a query, a dark code plate sits inside the paper page like a letterpress block. When they finish, a stamp marks the page — not confetti.

**Design sentence:** *A serious, warm, editorial workspace where the learner’s thinking is the brightest thing on the page.*

---

## 2. Audience and emotional target

The learner is a working adult who has some technical knowledge and a lot of self-doubt. They do not need to be talked down to, and they do not need to be entertained. They need to feel:

- **Capable** — the interface never makes them feel stupid.
- **Focused** — the next action is clear, and the noise is low.
- **Trusted** — the product gives them real data and real checks, not toy exercises.
- **Momentum** — every session ends with something produced.
- **Proud** — the work looks good enough to show someone.

The design should feel like a demanding editor who believes in you: precise, warm, occasionally dry, never gushy.

---

## 3. Design principles

### 3.1 The work is the brightest thing

The editor, the result, and the learner’s readout carry the highest contrast. Navigation, chrome, and metadata recede. If a decorative element competes with the work, remove it.

### 3.2 Structure is felt, not seen

Use alignment, rules, and spacing to create order. Avoid boxing everything. A page can have five sections without five cards. Let the grid do the work.

### 3.3 Print logic, screen motion

The composition borrows from editorial print: mastheads, issue numbers, columns, captions, margin notes, hairline rules, folios. Motion is used to orient and confirm, not to decorate.

### 3.4 One accent, used with intent

Vermilion is the signal color. It marks the current item, the run action, the live state, and the completed stamp. It is not used for large surfaces or generic decoration.

### 3.5 Asymmetry with balance

The hero is 7/5, not 50/50. The workroom is 38/62. The desk has a wide main column and a narrow margin. Asymmetry creates editorial rhythm; the grid keeps it from feeling accidental.

### 3.6 Every state is designed

Empty, loading, error, partial success, success, locked, and reduced-motion states are part of the design, not afterthoughts.

### 3.7 Accessible by construction

Contrast, focus, keyboard order, semantic headings, and reduced motion are decisions made at the token and component level.

---

## 4. Visual identity

### 4.1 Logo and wordmark

The wordmark is set in the display serif: **QUERY & FRAME**, with a hairline rule above and the issue line below:

```text
────────────────────────────
QUERY & FRAME
THE ANALYSIS PRACTICE JOURNAL · ISSUE 01
```

On compact screens, use **Q&F** in a small vermilion square, or the full wordmark at 14px with tracking. Do not create a separate icon unless it is drawn from the editorial mark: a bracket `[ ]` and a frame corner.

### 4.2 Palette

The system ships a warm charcoal dark mode that mirrors the same semantic roles; see `design_system.md` §3.7. The page is never pure black, and the code plate remains the darkest surface.

| Token | Hex | Use |
|---|---|---|
| `--paper` | `#F3EFE6` | Primary background |
| `--paper-2` | `#EAE4D7` | Secondary surfaces, table stripes |
| `--paper-3` | `#DFD7C7` | Pressed / muted surfaces |
| `--ink` | `#141311` | Primary text, solid buttons |
| `--ink-soft` | `#4C4842` | Body secondary |
| `--ink-mute` | `#6B655C` | Metadata, captions |
| `--rule` | `#D2C8B8` | Hairlines, borders |
| `--rule-strong` | `#B8AC98` | Emphasized rules |
| `--vermilion` | `#C13D25` | Primary accent, live state, current item |
| `--vermilion-dark` | `#A62F1A` | Hover, pressed |
| `--vermilion-wash` | `#F3D9D1` | Accent wash, error background |
| `--forest` | `#1E3B32` | Success, secondary data |
| `--forest-wash` | `#DCE6DF` | Success wash |
| `--ochre` | `#B07A23` | Warning, data series |
| `--sky` | `#4F7180` | Data series, info |
| `--code-bg` | `#171614` | Editor surface |
| `--code-ink` | `#EDE7DA` | Editor text |
| `--code-mute` | `#8E877B` | Editor line numbers |
| `--code-rule` | `#302D28` | Editor borders |
| `--focus` | `#2F6B8A` | Focus ring (must meet contrast on paper) |

Data series should use forest, ochre, sky, vermilion, and a muted plum `#6C4B5E`. Avoid rainbow palettes and gradients.

### 4.3 Typography

| Role | Family | Weight | Size / line | Notes |
|---|---|---|---|---|
| Display XL | Fraunces | 300–500 | clamp(56px, 8vw, 112px) / 0.92 | Hero, issue covers |
| Display L | Fraunces | 400 | clamp(36px, 5vw, 64px) / 1.0 | Page titles |
| Display M | Fraunces | 500 | 28–36px / 1.1 | Section titles |
| Heading | Fraunces | 500 | 22–26px / 1.2 | Module titles, problem titles |
| Body | Instrument Sans | 400 | 16px / 1.6 | Long-form reading |
| Body S | Instrument Sans | 400 | 14px / 1.55 | UI, cards |
| Label | Instrument Sans | 600 | 11–12px / 1.2 | Uppercase, tracking 0.10em |
| Data | IBM Plex Mono | 400–500 | 13–14px / 1.5 | Tables, numbers, code |
| Code | IBM Plex Mono | 400 | 13px / 1.65 | Editor |

**Rules:**

- Display serif is for hierarchy, not for UI controls.
- Body copy maximum measure: 68ch. Brief copy: 58ch.
- Numerals in tables are tabular. Use `font-variant-numeric: tabular-nums`.
- Do not letterspace body copy. Tracking is for labels and the wordmark only.
- Do not use all-caps for sentences.

### 4.4 Type scale

```css
--text-xs: 0.75rem;   /* 12 */
--text-sm: 0.875rem;  /* 14 */
--text-md: 1rem;      /* 16 */
--text-lg: 1.125rem;  /* 18 */
--text-xl: 1.375rem;  /* 22 */
--text-2xl: 1.75rem;  /* 28 */
--text-3xl: 2.25rem;  /* 36 */
--text-4xl: 3rem;     /* 48 */
--text-5xl: 4rem;     /* 64 */
--text-6xl: 5.5rem;   /* 88 */
```

### 4.5 Spacing and layout

Base unit: 4px. Spacing scale:

```css
--space-1: 4px;
--space-2: 8px;
--space-3: 12px;
--space-4: 16px;
--space-5: 24px;
--space-6: 32px;
--space-7: 48px;
--space-8: 64px;
--space-9: 96px;
--space-10: 128px;
```

- Page gutter: 24px mobile, 40px tablet, 64px desktop, 96px wide.
- Max content width: 1440px.
- Editorial measure: 720px for reading, 960px for lesson content, full width for workroom.
- 12-column grid with 24px gap on desktop.
- Asymmetric splits: 7/5 hero, 5/7 feature, 38/62 workroom.
- Sections separated by 1px rules, not floating cards.
- Vertical rhythm: 8px baseline, 24px paragraph gap, 48–64px section gap.

### 4.6 Surfaces, borders, radius

- No large rounded cards. Panels are defined by rules, background shifts, or inset borders.
- Radius: `0` for editorial panels and tables; `2px` for buttons and inputs; `8px` for modals and drawers; `999px` only for the route toggle and status pills.
- Shadows: almost none. Use one soft shadow for overlays: `0 24px 60px rgba(20,19,17,0.18)`.
- Hover lift: `translateY(-1px)` with a 1px rule darkening, not a shadow bloom.
- Paper texture: a 2–3% opacity SVG grain overlay on large backgrounds. Never on text.
- Dark code plate: 1px `--code-rule` border, 0 radius, inset top highlight.

### 4.7 Iconography

- 1.5px line, 20px and 24px grid, round terminals only where natural.
- Use icons sparingly: navigation, run, check, hint, route, streak, external. No decorative icon rows.
- Icons never replace a label in primary actions.
- Custom set drawn in the same visual weight as the type; no mixed icon libraries.

### 4.8 Imagery and data art

No stock photography. No 3D blobs. No generic abstract gradients.

Hero and section art is **data made visible**: a small multiple, a scatter with an annotation, a dot matrix, a line that draws. Use the product’s own chart grammar. The landing hero can show a real result from the sample dataset, not a fake dashboard.

---

## 5. Page compositions

### 5.1 Landing

```text
┌──────────────────────────────────────────────────────────────┐
│ QUERY & FRAME     HOME  LEARN  DATASETS  PROJECTS  PROGRESS │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  THE ANALYSIS PRACTICE JOURNAL                    ISSUE 01   │
│                                                              │
│  Two tools.                    ┌───────────────────────────┐ │
│  One analysis mind.            │ THE BRIEF                 │ │
│                                │ Trial conversion dropped… │ │
│  A practice studio for         │                           │ │
│  people who know a little      │ SELECT …                  │ │
│  SQL and pandas — and want     │                           │ │
│  to become the analyst a       │ [result preview]          │ │
│  team can trust.               └───────────────────────────┘ │
│                                                              │
│  [ Start with a real problem ]  [ See the path ]             │
│                                                              │
│  ── 01 ───────────────────────────────────────────────────   │
│  PRACTICE, NOT PASSIVITY                                     │
│  …                                                           │
└──────────────────────────────────────────────────────────────┘
```

- Hero type is large and left-aligned; the brief card is offset to the right and slightly below the baseline.
- The route toggle is visible in the nav and in the hero card.
- Primary navigation uses plain labels: Home, Learn, Datasets, Projects, Progress.
- No centered hero, no gradient blob, no three-column feature cards.
- The hero type scale is reduced from the first draft; the interface, not the headline, is the proof.
- Below the fold: a dark **How it works** strip (three clear moves), “Two routes” (asymmetric), “Learn” (table of contents), “Progress” (a real artifact), “Pricing” (editorial comparison), final CTA, footer. The earlier decorative workroom mock was removed; the hero already shows the real interface.

### 5.2 Onboarding

Full-bleed paper with an inverted left aside, centered form column, and step numbers `01 / 03` in mono. Large type. Route choice uses two tall panels with a visible sample of each language. Finishing onboarding lands directly in the first brief, not the desk.

### 5.3 Desk

```text
┌──────────────────────────────────────────────────────────────┐
│ MASTHEAD                                                     │
├───────────────┬──────────────────────────────────┬───────────┤
│ THIS WEEK     │ YOUR NEXT STEP                   │ FIELD NOTE│
│ 4 marks       │ The active base                  │ …         │
│ 3 frames      │ SaaS growth · 12 min · SQL       │           │
│ 72 min        │ [ Continue ]                     │           │
│               │                                  │           │
│ ROUTE         │ ── CONTINUE THE THREAD ───────── │           │
│ SQL           │ …                                │           │
│ ▓▓▓░░ 38%     │                                  │           │
│               │ ── EVIDENCE ──────────────────── │           │
│               │ …                                │           │
└───────────────┴──────────────────────────────────┴───────────┘
```

- Three columns on desktop: 220px margin, fluid main, 260px margin. On laptop, two columns; on mobile, one.
- The main column is editorial, not a card grid.
- The margin notes are small, monospaced labels with short teaching notes.
- A new learner sees a **Start here** badge; a returning learner sees **Your next step** and a persistent **Continue** in the masthead.

### 5.4 Path

A vertical table of contents. Module number in large serif at left, content in the middle, progress at right. A single vermilion rule marks the current item. No horizontal card carousel.

A **Next up** banner sits above the list with the next brief, module, time, and a **Start this brief** action. The next unfinished problem carries a **Start here** chip. A prep-lesson link is shown only when that lesson belongs to the same module.

### 5.5 Workroom

```text
┌──────────────────────────────────────────────────────────────┐
│ ← Learn  PROBLEM 01.03  [Dual proof] [SQL | pandas] [Run]   │
├──────────────────────────────────────────────────────────────┤
│ 1 Read the brief → 2 Run and check → 3 Write the readout    │
├──────────────────────────────┬───────────────────────────────┤
│ THE BRIEF                    │ SCHEMA  accounts  subscriptions│
│ Trial conversion by source   │ ┌───────────────────────────┐ │
│                              │ │ SELECT …                  │ │
│ Context…                     │ │                           │ │
│ Question…                    │ └───────────────────────────┘ │
│ Deliverable…                 │ [Result] [Chart] [Readout]    │
│ Constraints…                 │ ┌───────────────────────────┐ │
│ Data dictionary…             │ │ result table              │ │
│                              │ └───────────────────────────┘ │
└──────────────────────────────┴───────────────────────────────┘
```

- Left brief: 38%, scrolls independently. Right work: 62%.
- A three-step rail spans the workspace: Read the brief, Run and check, Write the readout. The current step is marked; the readout step unlocks after a passing result.
- When one route is solved, a **Dual proof 1/2** action opens a locked invitation to the other route. When both are solved, **Dual proof** opens a 980px comparison drawer.
- The editor is a dark plate; the result area is paper with a hairline top rule.
- Tabs are numbered or labeled in mono, not pill buttons.
- On tablet, the brief becomes a collapsible drawer; on mobile, the workroom becomes document flow, not tabs.
- The run button is the only vermilion-filled control on the screen.
- A passing run saves a bounded result snapshot. Returning to the frame shows a **Saved result** notice, the result table, and the chart; **Re-run to refresh** is secondary.
- The readout review is a 0–4 completeness score with one specific missing-piece line per criterion — not a grade of analytical quality.

### 5.6 Lesson

A reading page with a 68ch measure, a wide margin for code and notes, and a sticky “mark complete” footer. Code examples sit in dark plates that break the measure to the right, creating editorial rhythm. A “work pattern” callout is set as a margin note, not a rounded box.

### 5.7 Progress

A ledger, not a dashboard. Skills listed as rows; evidence as small stacked marks; route proof as `SQL`, `PD`, `DUAL`. A portfolio strip at the bottom with artifact cards that look like covers, not social posts. Dual-proof artifacts invite the comparison view from the source problem. Each artifact card also exposes a download icon for a self-contained HTML portfolio piece.

### 5.8 Dual proof

A wide drawer, 980px on desktop, with two equal panes. Each pane holds the route label, its mental model, the learner’s saved code in a dark plate, the readout, and a link back to that workroom. A proof strip above names both verified routes; a closing note explains the difference in thinking. With only one route solved, the drawer narrows to 560px and becomes a focused invitation to the missing route.

### 5.9 Theme

Light and dark share one semantic token system. Dark mode is warm charcoal (`#1B1A17`), never pure black. Inverted surfaces — field notes, Pro pricing, How it works, onboarding aside, final CTA — stay dark in both modes. The sun/moon toggle lives in the masthead, mobile menu, and Settings → Appearance.

---

## 6. Motion

Motion is **editorial and mechanical**, not bouncy.

| Interaction | Duration | Easing | Notes |
|---|---|---|---|
| Page enter | 220ms | `cubic-bezier(0.2, 0.7, 0.2, 1)` | 8px rise + opacity |
| Page exit | 120ms | ease-in | Opacity only |
| Rule draw | 320ms | ease-out | Current item underline |
| Run button | 140ms | ease | Background + label change |
| Result appear | 180ms | ease-out | 4px rise, no scale |
| Chart draw | 480ms | ease-out | Line path / bar height |
| Success stamp | 360ms | `cubic-bezier(0.2, 0.8, 0.2, 1)` | Rotate from -3deg, scale 0.96→1 |
| Hint reveal | 180ms | ease-out | Height + opacity |
| Modal | 200ms | ease-out | 8px rise + overlay fade |
| Hover | 120ms | ease | 1px lift, rule darken |

No parallax. No scroll-jacking. No cursor followers. No infinite decorative animation.

`prefers-reduced-motion: reduce` removes transforms and shortens durations to 0.01ms.

---

## 7. Responsive behavior

### Breakpoints

- `--bp-sm: 480px`
- `--bp-md: 768px`
- `--bp-lg: 1024px`
- `--bp-xl: 1280px`
- `--bp-2xl: 1536px`

### Adaptation rules

- **Desktop (≥1280):** full editorial grid, three-column desk, side-by-side workroom.
- **Laptop (1024–1279):** two-column desk, 36/64 workroom, narrower margins.
- **Tablet (768–1023):** top nav, two-column path, workroom stacks brief above the editor; no independent scroll panes.
- **Mobile (<768):** single column, menu navigation, full brief, collapsible schema, document-flow workroom, horizontal scroll only inside code/tables/charts. The step rail scrolls horizontally.
- Do not simply shrink type. Display sizes clamp; body remains 16px minimum for reading.
- Tables become horizontally scrollable with sticky first column; do not collapse into unreadable cards.

---

## 8. Accessibility

- WCAG 2.2 AA minimum.
- Body text contrast ≥ 7:1 where possible; all text ≥ 4.5:1.
- Vermilion on paper is used for large text and UI, not small body copy; `--vermilion-dark` for small text.
- Focus ring: 2px `--focus` with 2px offset; visible on paper and code.
- All interactive elements keyboard-operable. Route toggle uses radio semantics; tabs use `role="tablist"`.
- Editor: visible label, instructions, `aria-describedby`, error announcement via live region.
- Check results: `role="status"` announcement; not color alone.
- Charts: `role="img"` with summary and a data table alternative.
- Motion: reduced-motion support.
- Touch targets ≥ 44×44px.
- No text in images; no autoplay media.
- Error messages identify the field and the fix.

---

## 9. Content design

- Use sentence case for UI labels; uppercase only for editorial labels.
- Every button is a verb: “Run query,” “Check result,” “Write readout,” “Show hint.”
- No “Submit” without a noun in context.
- Empty states are invitations, not apologies.
- Errors describe what happened and what to do next.
- The voice is direct, literate, and specific. No exclamation marks in system messages. No “oops.”
- Data labels use units: `$1.2M`, `12.4%`, `3.2 days`. Never a bare number where a unit matters.
- Avoid jargon in learner-facing copy unless it is the thing being taught, and then define it.

---

## 10. Anti-patterns

Do not ship any of these:

- A dashboard of rounded KPI cards as the home screen.
- A purple/blue gradient hero with abstract blobs.
- Three identical feature cards with line icons.
- A sidebar of 12 icons with no labels.
- Confetti for every action.
- A streak loss modal that shames the learner.
- A chat bubble as the primary interface.
- AI-generated “insights” presented as fact.
- A paywall before the first real result.
- A code editor that hides the schema.
- A result table that takes over the whole screen and hides the brief.
- Excessive `border-radius: 16px` on every surface.
- Decorative charts that do not correspond to data.
- Dark mode as an afterthought; the code plate is dark, the page is paper.
- Generic marketing copy: “Unlock your potential,” “Supercharge your career,” “Learn data science fast.”

---

## 11. Design review gate

Before shipping any screen, answer:

1. **Identity:** Could this screenshot belong to another product? If yes, it is not done.
2. **Hierarchy:** Is the learner’s next action unmistakable within three seconds?
3. **Restraint:** Is there anything decorative that does not serve comprehension or emotion?
4. **Density:** Can a first-time learner understand the screen without a tour?
5. **States:** Are empty, loading, error, partial, and success states designed?
6. **Accessibility:** Can this be completed with a keyboard and a screen reader?
7. **Responsive:** Does the layout make a deliberate decision at tablet and mobile, not just shrink?
8. **Voice:** Does the copy sound like a thoughtful editor, not a chatbot?
9. **Craft:** Are the rules, spacing, and type aligned to the pixel?
10. **Emotion:** Does the learner feel capable, focused, and proud?

If any answer is no, iterate before merging.

---

## 12. What “done” looks like

- A first-time visitor can describe the product in one sentence after five seconds.
- The workroom feels like a place to think, not a form to fill.
- The learner’s result and readout are the most beautiful things on the page.
- The product is recognizable from a cropped screenshot.
- The interface is quiet enough to use for 45 minutes.
- The success moment is restrained enough to feel earned.
- Nothing looks like a template.
