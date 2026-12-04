# User Journey — Query & Frame

**Purpose:** Define the end-to-end experience for the learner and the service behind it. This is the source of truth for screen design, copy, state, and instrumentation.

**Experience promise:** In the first 15 minutes, a learner should feel the difference between *knowing syntax* and *doing the work* — and want to come back tomorrow.

---

## 1. Journey principles

1. **One obvious next action.** Every screen answers “what now?” without a decision tree.
2. **Momentum before mastery.** The first win is small, real, and complete.
3. **Struggle is respected.** Hints are available but not intrusive. The answer is never the first affordance.
4. **The work stays in view.** Brief, data, code, and result share one field of attention.
5. **Progress is evidence.** Show what the learner produced, not just what they opened.
6. **The product has a point of view.** The copy, layout, and feedback sound like a demanding but generous editor, not a chatbot.

---

## 2. Journey map — first 30 days

| Stage | Learner goal | What they see | What they do | Emotional state | Design response | Success metric |
|---|---|---|---|---|---|---|
| **Discover** | “Is this for someone like me?” | Editorial landing page, real brief preview, route comparison | Scans, opens a sample brief | Curious, skeptical | Specific copy, no generic hero, visible proof of work | Landing → start rate |
| **Choose** | “Which route should I start with?” | Two route panels with honest descriptions | Picks SQL or pandas | Uncertain, relieved | Recommend based on experience; allow switch later | Route selected |
| **Onboard** | “Will this waste my time?” | Three short questions, then the first brief | Goal, experience, daily time | Impatient | Under 60 seconds; skip option; no account wall; land directly in the workroom | Onboarding completion |
| **First frame** | “Can I actually do this?” | Guided brief, schema, starter code, run button, three-step rail | Inspects, edits, runs | Focused, nervous | Tiny first task; clear schema; forgiving editor; explicit next step | First run |
| **First result** | “Did it work?” | Result table, check status, chart preview | Reads result, checks | Relief, curiosity | Immediate feedback; highlight what passed | First check |
| **First readout** | “What does it mean?” | One-paragraph memo prompt with sentence starters | Writes 2–4 sentences | Vulnerable, proud | Rubric, example, no public sharing by default | Activation |
| **Return** | “What should I do today?” | Desk with “Your next step” | Starts next item | Motivated | One recommendation; time estimate; persistent Continue | D1 return |
| **Deepen** | “Am I getting better?” | Path progress, Next up banner, skill evidence, dual proof | Completes module, tries other route | Growing confidence | Evidence marks, difficulty ramp, compare-routes drawer | Module completion |
| **Prove** | “Can I show this?” | Portfolio artifact, readout, chart | Exports or shares | Pride, readiness | Beautiful artifact; control over visibility | Portfolio export |
| **Convert** | “Is Pro worth it?” | Paywall at a natural boundary, clear comparison | Starts trial or subscribes | Considered | No dark patterns; show exactly what unlocks | Trial / paid |

---

## 3. First 15 minutes — the script

### 0:00–0:02 — Landing

**Headline:** Two tools. One analysis mind.  
**Subhead:** A practice studio for people who know a little SQL and pandas — and want to become the analyst a team can trust.  
**Primary CTA:** Start with a real problem.  
**Secondary CTA:** See the path.

Below the hero, a dark **How it works** strip makes the loop explicit: read the brief, run the analysis, write the readout. It replaces the earlier decorative workroom mock — the hero already shows the real thing.

The hero includes a small, real-looking brief:

> “Trial conversion dropped 6 points last quarter. Is it the channel mix, or are we attracting worse-fit accounts?”

A route toggle shows the same first lines of SQL and pandas. This is the product thesis in one interaction: same question, two tools.

**Do not:** use a stock photo, a generic dashboard mockup, or a feature grid of icons.

### 0:02–0:04 — Route choice

Two large, editorial panels:

- **SQL** — “Start where the data lives. Filter, join, aggregate, and window your way to an answer.”
- **pandas** — “Start where the analysis moves. Load, reshape, merge, and narrate in Python.”

Each panel lists what the route is good for, what will be hard, and the estimated first session. The learner can switch later; the choice is not permanent.

### 0:04–0:05 — Onboarding

Three questions:

1. What are you working toward? (First analyst role / Promotion / Interview prep / Confidence)
2. How would you describe your SQL and pandas today? (Rusty / Working / Confident)
3. How much time can you give this on a normal day? (10 / 20 / 30 / 45+ minutes)

No password. No email. A name field is optional for the demo profile.

**Microcopy:** “This shapes your first week. You can change it later.”

### 0:05–0:07 — First brief

Onboarding now lands directly in the first brief. There is no dashboard detour between choosing a route and doing the work.

> **The active base**  
> SaaS growth · 12 min · SQL  
> How many accounts were active on March 31, split by plan?

The brief fills the left pane; the editor, result, and readout live on the right. A three-step rail above the workroom says exactly where the learner is:

1. **Read the brief**
2. **Run and check**
3. **Write the readout**

The desk is the returning-session surface, not the first-run surface.

### 0:07–0:12 — Workroom: first attempt

The workspace has three zones plus the step rail:

1. **The brief** (left, 38%): business context, question, deliverable, constraints, data dictionary.
2. **The editor** (right, 62%): schema browser above, code editor, run button.
3. **The result** (below the editor): table, check status, chart tab, readout tab.
4. **The step rail** (above both): current step highlighted; completed steps marked; readout step unlocks after a passing result.

The first problem is pre-filled with a partial query:

```sql
SELECT
  plan,
  COUNT(DISTINCT account_id) AS active_accounts
FROM subscriptions
WHERE ...
GROUP BY plan
ORDER BY active_accounts DESC;
```

The learner must fill in the definition of active. This is deliberate: the first task is judgment, not typing.

When they run, the result appears in under a second. The check panel says:

- ✓ Query runs
- ✓ Returns the right columns
- ✗ 2 rows are off — check the date boundary
- Hint available

### 0:12–0:15 — First readout

After a correct result, the readout drawer opens:

> **The readout**  
> One paragraph. Answer the question, cite one number, name one next step.

Sentence starters:

- “The active base is …”
- “The largest shift is …”
- “I would …”

A four-part review shows a 0–4 score and names the missing piece:

- Answers the question directly
- Cites at least one number
- Names a next step
- Names a caveat or limit

On submit: a restrained vermilion stamp — **FRAMED** — rotates into place. No confetti. The copy says:

> “You just did the job. Tomorrow, we’ll make the definition harder.”

After the readout is saved, a **Frame complete** bar offers **Next brief**, **Download artifact**, or **Back to the path**. The learner sees the model readout only after submitting their own.

---

## 4. Home — the desk (returning session)

The desk is an editorial front page, not a KPI dashboard. Primary navigation uses plain labels: **Home, Learn, Datasets, Projects, Progress**; the page heading still speaks of “the desk.”

### Above the fold

- **Your next step** — the single next action, with time estimate and route. A **Start here** badge appears for a learner with no solved brief.
- **Route progress** — a thin measure, module name, and “3 of 8 this module.”
- **This week** — four small marks: days active, frames completed, minutes, evidence added.

### Below the fold

- **Continue the thread** — the last problem, with a “resume” action.
- **Skills** — three skills recently demonstrated, each with the artifact that proves it.
- **A note from the editor** — one short teaching note tied to the learner’s current module. This is where the product’s voice lives.

### Empty state

If no work has been done:

> “The desk is clear. Your first frame is waiting.”  
> Start the first frame →

No fake charts, no fake numbers.

---

## 5. Learn — the path

The path is a table of contents, not a game board.

- A **Next up** banner names the next brief, its module, time estimate, and difficulty. It offers **Start this brief** and, when relevant, a prep lesson from the same module only.
- The next unfinished problem carries a **Start here** marker.
- Six numbered modules, each with a business domain and a question.
- Each module expands into route-specific lessons and shared problems.
- Lesson rows show estimated time and a completion mark.
- Problem rows show difficulty, dataset, and route proof (SQL, pandas, or dual).
- The current module is expanded; other modules are one click away.
- A route toggle at the top switches the path lens without losing progress.
- The global **Continue** action is visible on this page and resolves to the same next brief.

### Module anatomy

```text
01 / FRAME THE QUESTION
SaaS growth · 4 lessons · 6 problems · ~2.5 hours

  Lesson   The shape of a table                 8 min   ✓
  Lesson   Filtering with a business definition 10 min  ✓
  Problem  The active base                      12 min  SQL ✓
  Problem  Trial conversion by source           18 min  —
  Problem  The noisy top ten                    10 min  —
  ...
```

---

## 6. The workroom — states and interactions

### 6.1 Loading

- **SQL engine:** “Booting the query engine…” with a thin animated rule. Usually under 2 seconds.
- **pandas engine:** “Loading pandas in your browser… about 30 MB, once per session.” A progress bar and a “Use SQL for this one” escape hatch.
- If loading fails: “The engine didn’t start. Check your connection and try again.” Retry button. Never a dead spinner.

### 6.2 Running

- Run button becomes a vermilion “Running” state with a subtle pulse.
- Editor is not disabled; the learner can keep typing.
- Result area shows a skeleton table, not a full-page spinner.
- `Cmd/Ctrl + Enter` runs.

### 6.3 Correct

- Check panel lists passed checks in green-black, with a thin rule.
- The readout tab gets a small vermilion dot.
- The chart tab becomes available.
- The passing result and chart are saved as a snapshot for this route.
- A quiet success line: “Result matches. Now write the readout.”
- On return, the result table and chart restore with a **Saved result** notice; re-running refreshes them.

### 6.4 Incorrect

- Check panel shows the first failing check, not a wall of red.
- “Your result has 4 rows; expected 5.”
- “Column `conversion_rate` is missing. Check your alias.”
- Hint button becomes prominent but not automatic.
- The learner can compare their result to the expected shape after two attempts.

### 6.5 Hint ladder

1. **Nudge** — a question that points at the concept.
2. **Strategy** — the pattern, without the exact code.
3. **Reveal** — the specific clause or function, still not the full solution.

Hints are logged. Using a hint does not reduce a score; it changes the evidence note (“solved with support”).

### 6.6 Solution

Available after one failed check or three hints. The button says “Show model solution,” not “Give up.” The solution appears in a drawer with:

- The code.
- A three-line explanation of why it works.
- A “try a variation” prompt.

### 6.7 Error states

| State | Copy | Recovery |
|---|---|---|
| SQL syntax error | “The engine stopped at line 4. Check the `FROM` clause.” | Error line highlighted; docs link |
| Python error | “NameError: `df` is not defined. Did you load the table?” | Show traceback summary; starter reset |
| Timeout | “That took too long. Try a smaller result or simplify the query.” | Cancel and reset engine |
| Empty result | “The query ran, but returned no rows. Is the filter too narrow?” | Show filter values; hint |
| Engine unavailable | “The engine didn’t load. Your code is safe.” | Retry; use other route |

---

## 7. Route switch journey

**Trigger:** a compact toggle in the workroom header or path header.

**What happens:**

1. A small inline confirmation: “Switch to pandas? Your SQL is saved.”
2. The editor swaps to the pandas starter or the learner’s saved pandas code.
3. The brief, dataset, result, and readout stay.
4. The check target stays the same.
5. On completion, the problem records proof for the new route.
6. If both routes are solved, a **DUAL PROOF** mark appears on the problem and progress page.

**Why this matters:** the learner experiences the same analytical idea through two mental models. The product should make the comparison explicit, not pretend the tools are interchangeable.

**Microcopy:** “Same question. Different instrument.”

---

## 8. Project journey

A project is a multi-step case, not a longer problem.

1. **Brief** — a stakeholder request with ambiguity and a deadline.
2. **Scope** — the learner chooses the questions and the metric definitions.
3. **Analysis** — 4–6 tasks, each producing a result or chart.
4. **Readout** — a one-page memo with an executive summary, evidence, and recommendation.
5. **Artifact** — a shareable portfolio card with the question, method, chart, and readout.

The project workspace adds a **notebook** panel: a running list of findings the learner can pin. This is the bridge between individual problems and real analysis.

---

## 9. Progress

### Progress page

- **Portfolio artifacts:** each card opens the source workroom and has a download action for a self-contained HTML artifact.
- **Skill map:** 24 skills grouped into six categories (framing, shaping, combining, time, comparison, communication).
- **Proof:** each skill lists the problems and projects that demonstrate it.
- **Route proof:** SQL, pandas, and dual.
- **Dual proof:** a badge on each artifact; opening the source problem exposes the Dual proof comparison.
- **Readout quality:** self-assessed and, later, AI-reviewed.
- **Portfolio:** completed artifacts, with visibility controls.

### Streak

- A four-day mark, not a flame.
- A missed day can be repaired by completing a 5-minute drill within 48 hours.
- Copy: “A streak is a rhythm, not a debt.”

### Time

- Show minutes practiced, not “hours wasted.”
- Show time-to-solve trend, with a note that speed is not the goal.

---

## 10. Mobile journey

Mobile is a first-class reading and review experience, and a constrained writing experience.

- **Landing:** full editorial layout, route panels stack.
- **Onboarding:** one question per screen, large tap targets.
- **Desk:** single column; “Your next step” first.
- **Learn:** accordion modules; Next up banner and progress visible.
- **Lesson:** readable measure, code blocks horizontally scrollable.
- **Workroom:** document flow rather than tabs; full brief, collapsible schema, editor, result, and readout. Run stays in the workroom top bar; the step rail scrolls horizontally.
- **Readout:** full-width composer with sentence starters.
- **Dual proof:** full-width drawer; panes stack.
- **Theme:** sun/moon toggle in the header, plus the mobile menu.
- **Charts:** responsive SVG, tap for values.

**Explicit copy:** “Deep work is easier on a laptop. The editor is here when you need it.”

---

## 11. Theme

Light and dark are first-class modes, not a developer setting.

- First visit follows the operating system (`prefers-color-scheme`).
- The sun/moon toggle lives in the masthead, the mobile menu, and Settings → Appearance.
- The choice persists in `qf:theme`; a pre-paint script applies it before first paint.
- Dark mode is warm charcoal, not pure black. Inverted surfaces (field notes, Pro pricing, how-it-works, CTA) stay dark in both modes.
- The toggle is labeled “Switch to dark mode” / “Switch to light mode.”

## 12. Accessibility journey

- Keyboard-only learner can: choose route, navigate path, open a problem, edit code, run, check, request hints, write a readout, and complete.
- Screen reader announces: engine status, check results, errors, and success.
- Focus moves to the result after a run, but not aggressively.
- Color is never the only signal; icons and text accompany pass/fail.
- Reduced motion removes stamp rotation, chart draw, and page slide.
- Code editor has a plain-text alternative and visible line numbers.
- All charts have a data table equivalent.

---

## 13. Service blueprint

| Learner action | Frontstage | Backstage | Supporting system |
|---|---|---|---|
| Choose route | Route panels, recommendation | Save preference | LocalStorage / profile service |
| Start problem | Brief, schema, starter | Load dataset, issue content version | Static content / API |
| Run query | Editor, result table | Boot DuckDB, register CSV, execute | DuckDB-WASM |
| Run pandas | Editor, progress state | Boot Pyodide, load pandas, execute | Pyodide worker |
| Submit check | Check panel | Normalize result, compare expected, compute evidence | Grader / server later |
| Request hint | Hint drawer | Retrieve hint level, log usage | Content / API |
| Write readout | Memo composer | Rubric check, save artifact | Local / Postgres |
| Return next day | Desk recommendation | Compute next item, streak, review queue | Progress service |
| Convert to Pro | Pricing, trial | Entitlement, payment | Billing provider |

---

## 14. Edge cases

- **Learner switches route mid-code.** Preserve each route’s code separately; warn once.
- **Learner reloads during pandas boot.** Show cached status; do not lose code.
- **Learner submits a correct result but bad readout.** Result is solved; readout remains incomplete; evidence notes “result only.”
- **Learner reveals solution immediately.** Gate at one failed check or three hints; log the reveal.
- **Learner uses SQL in pandas route.** Allowed in the editor only if they write Python; otherwise show a gentle nudge.
- **Dataset fails to load.** Show dataset error, not a blank table; allow retry.
- **No network for Pyodide.** Explain, offer SQL, retry.
- **Small screen.** Use tabs; never squeeze a 60/40 split.
- **Reduced motion.** Disable non-essential animation.
- **Returning after 30 days.** Do not guilt. Offer a 5-minute re-entry drill.

---

## 15. Copy voice

**Principles:** direct, literate, specific, never cute at the expense of clarity.

- Prefer “Write the readout” over “Share your insights!”
- Prefer “That result is close. Check the date boundary.” over “Oops! Something went wrong.”
- Prefer “You just did the job.” over “Congrats! +50 XP!”
- Prefer “A streak is a rhythm, not a debt.” over “Don’t lose your streak!”
- Never use “unlock your potential,” “supercharge,” or “revolutionize.”

---

## 16. Journey metrics

| Moment | Metric | Target |
|---|---|---|
| Landing → start | Start rate | 18% |
| Start → route chosen | Route completion | 80% |
| Route → onboarding complete | Onboarding completion | 75% |
| Onboarding → first run | First-run rate | 70% |
| First run → first check | Check rate | 85% |
| First check → readout | Readout rate | 60% |
| Readout → D1 return | D1 retention | 35% |
| D1 → D7 return | D7 retention | 25% |
| Module 1 → module 2 | Progression | 45% |
| Problem solved → dual proof | Dual-proof rate | 12% |
| Free → trial | Trial start | 15% |
| Trial → paid | Conversion | 30% |
