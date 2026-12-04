# Analytics — Query & Frame

**Version:** 0.1  
**Purpose:** Measure whether learners activate, persist, and build real evidence — without turning the product into a surveillance dashboard.

---

## 1. Principles

1. **Measure the learning loop, not clicks.**
2. **Activation is a submitted readout, not a page view.**
3. **Evidence beats time-on-site.**
4. **No PII in event properties.**
5. **No ad pixels, session recording, or third-party behavioral tracking in v1.**
6. **Instrument decisions, not vanity.**

---

## 2. Funnel

```text
Visit → Route chosen → Onboarding complete → First run → First check →
First readout → D1 return → First module complete → Dual proof → Project → Paid
```

### Activation definition

> A learner runs code against a real dataset, receives a check, and saves a readout that passes the completeness heuristic.

**Activation window:** 24 hours from first visit.

---

## 3. Event taxonomy

### Acquisition

| Event | Properties | When |
|---|---|---|
| `landing_view` | `referrer`, `utm_source`, `utm_medium`, `utm_campaign`, `route_preview` | Landing page view |
| `route_selected` | `route`, `surface` (`hero`, `onboarding`, `workroom`) | Route chosen |
| `start_clicked` | `cta` | Primary CTA |

### Onboarding

| Event | Properties | When |
|---|---|---|
| `onboarding_started` | `entry` | First step |
| `onboarding_step_completed` | `step`, `goal`, `experience`, `minutes` | Each step |
| `onboarding_completed` | `route`, `goal`, `experience`, `minutes`, `landing` | Finish; `landing` is `first_brief` in the prototype |
| `demo_loaded` | — | Demo desk |

### Learning

| Event | Properties | When |
|---|---|---|
| `lesson_opened` | `lessonId`, `moduleId`, `route` | Lesson view |
| `lesson_completed` | `lessonId`, `minutes` | Mark complete |
| `problem_opened` | `problemId`, `moduleId`, `route`, `source` | Workroom open |
| `continue_clicked` | `from`, `nextItemType`, `nextItemId` | Persistent Continue |
| `path_next_up_clicked` | `problemId`, `hasPrepLesson` | Next up banner |
| `workroom_step_clicked` | `problemId`, `step` | Step rail |
| `next_brief_clicked` | `problemId`, `nextProblemId` | Frame complete bar |
| `replay_run_clicked` | `problemId`, `route` | Completed-frame replay |
| `result_restored` | `problemId`, `route`, `rowCount`, `truncated` | Saved snapshot hydrated |
| `readout_reviewed` | `problemId`, `route`, `score`, `missing` | Review recomputed (debounced) |
| `artifact_downloaded` | `problemId`, `route`, `source` | Workroom or Progress export |
| `problem_run` | `problemId`, `route`, `durationMs`, `rowCount`, `status`, `errorKind` | Query/cell executed |
| `problem_checked` | `problemId`, `route`, `passed`, `failingCheck`, `attemptNumber` | Check completed |
| `hint_opened` | `problemId`, `route`, `level`, `source` | Hint drawer |
| `hint_revealed` | `problemId`, `route`, `level` | Hint unlocked |
| `solution_revealed` | `problemId`, `route`, `reason` | Model solution |
| `readout_started` | `problemId`, `route` | Readout tab |
| `readout_saved` | `problemId`, `route`, `wordCount`, `rubric` | Save |
| `route_switched` | `from`, `to`, `problemId` | Toggle |
| `dual_proof_earned` | `problemId` | Both routes solved |
| `dual_proof_opened` | `problemId`, `state` | `state` is `locked` or `complete` |
| `project_opened` | `projectId` | Project page |
| `project_notes_saved` | `projectId`, `wordCount` | Save notes |
| `portfolio_artifact_viewed` | `problemId`, `route` | Artifact card |

### Return and habit

| Event | Properties | When |
|---|---|---|
| `desk_viewed` | `route`, `nextItemType`, `nextItemId` | Desk |
| `activity_day` | `minutes`, `problemsSolved`, `lessonsCompleted` | End of session |
| `streak_extended` | `days` | New day |
| `streak_repaired` | `days` | Repair |
| `path_viewed` | `route`, `moduleId` | Path |
| `case_file_viewed` | `datasetId` | Dataset |
| `progress_viewed` | `route`, `tab` | Progress |
| `theme_toggled` | `from`, `to`, `source` | `source` is `masthead`, `mobile_menu`, or `settings` |

### Commerce

| Event | Properties | When |
|---|---|---|
| `pricing_viewed` | `source` | Pricing |
| `trial_started` | `plan`, `interval` | Checkout |
| `checkout_started` | `plan`, `interval` | Checkout |
| `subscription_activated` | `plan`, `interval` | Webhook |
| `subscription_canceled` | `plan`, `reason` | Webhook |
| `paywall_viewed` | `feature`, `source` | Gate |

### System

| Event | Properties | When |
|---|---|---|
| `engine_boot_started` | `engine`, `route` | First run |
| `engine_boot_completed` | `engine`, `durationMs` | Boot |
| `engine_boot_failed` | `engine`, `errorKind` | Boot error |
| `engine_timeout` | `engine`, `phase` | Timeout |
| `client_error` | `route`, `messageHash`, `stackHash` | Error boundary |
| `api_error` | `endpoint`, `status`, `code` | Server |

---

## 4. Property rules

- `problemId`, `lessonId`, `moduleId`, `projectId`, `datasetId` are stable slugs or IDs.
- `route` is `sql` or `pandas`.
- `durationMs` is an integer; bucket server-side if needed.
- `errorKind` is a small enum: `syntax`, `name`, `type`, `timeout`, `network`, `unknown`.
- `rubric` is a small object of booleans, not free text.
- Never send code, readout text, email, name, IP, or free-text search queries.
- Never send the learner’s exact result values.

---

## 5. Core metrics

### Activation

- Landing → start rate.
- Start → onboarding completion.
- Onboarding → first run.
- First run → first check.
- First check → first readout.
- **Activation rate** (readout saved / unique visitors).
- Median time to activation.

### Engagement

- Problems started per active learner per week.
- Problems completed per active learner per week.
- Lessons completed per week.
- Median session minutes.
- D1 / D7 / D30 retention.
- Route switch rate.
- Hint usage rate.
- Solution reveal rate.

### Learning

- Check pass rate by problem.
- Attempts to pass (median).
- Hint-to-solve rate.
- Readout rate after pass.
- Readout rubric score distribution.
- Dual-proof rate.
- Module completion rate.
- Skill coverage per learner.
- Time to first portfolio artifact.

### Quality

- Engine boot failure rate.
- Query timeout rate.
- Checker false-positive/negative reports.
- Content error reports per 1,000 attempts.
- Support tickets per 1,000 learners.
- Accessibility issue reports.

### Commercial

- Pricing view → trial start.
- Trial → paid.
- Free → paid conversion.
- Churn and refund rate.
- ARPU.
- CAC (later).

---

## 6. Dashboards

### Activation dashboard

- Funnel by source and route.
- Time to activation distribution.
- Drop-off by onboarding step.
- First problem and first failure reason.
- Activation by device.

### Learning dashboard

- Problems started/completed by module.
- Pass rate and attempts by problem.
- Hint usage and solution reveal by problem.
- Readout completion and rubric pass rate.
- Dual proof by module.
- Content flags: high fail rate, high hint rate, low readout rate.

### Retention dashboard

- Weekly cohorts.
- D1/D7/D30 by route and goal.
- Activity days per learner.
- Streak behavior.
- Return source (desk, email, direct).

### Commercial dashboard

- Free/Pro funnel.
- Trial conversion.
- Plan mix.
- Churn reasons.
- Refunds.

---

## 7. Experimentation

Start with a small number of high-leverage experiments:

1. Default route: SQL vs ask-first.
2. First problem: lesson-first vs problem-first.
3. Readout timing: required immediately vs optional first.
4. Hint presentation: drawer vs inline.
5. Free boundary: module 2 vs 12 problems.
6. Demo seed: on vs off.

**Guardrails:** activation, D7, check pass rate, support tickets. Do not optimize for time-on-site.

---

## 8. Privacy

- Pseudonymous `anonymousId` before sign-in.
- Link to user ID after sign-in.
- Pseudonymize user ID after 90 days in analytics.
- No PII in event names or properties.
- No free-text code or readouts in analytics.
- Respect Do Not Track / Global Privacy Control where required.
- Provide an opt-out for product analytics where legally required.
- Retention: 24 months, then aggregate.
- Document subprocessors.

---

## 9. Implementation notes

- Client event queue with batching and retry.
- Server-side enrichment: user ID, session, request ID, route.
- Event schema versioned.
- Block unknown properties in development.
- Use a typed event map in TypeScript.
- Do not block the UI on analytics.
- Sample high-volume events at 10–25% with a consistent sample key.
- Test events in staging with a debug view.

---

## 10. Open questions

1. Is time-to-activation or readout quality the better north star?
2. Does dual proof improve retention or create anxiety?
3. Which event predicts paid conversion best?
4. How much analytics is appropriate for a learning product?
5. Do we need cohort-level content analytics for authors?
