# API Specification — Query & Frame

**Version:** v1 (production beta)  
**Base URL:** `https://api.queryandframe.com/v1`  
**Format:** JSON, UTF-8  
**Auth:** Google OIDC → server session cookie; bearer tokens only for service-to-service calls.

The prototype has no API. This contract defines the production boundary between the React app, the FastAPI service, and the grading workers.

---

## 1. Conventions

- All timestamps are ISO 8601 UTC.
- All IDs are UUID v4 unless they are content slugs.
- Errors use `application/problem+json`.
- Mutating endpoints accept `Idempotency-Key`.
- Cursor pagination uses opaque cursors.
- Rate limits are per user and per IP.
- No expected answers are returned before an authorized reveal.
- All requests require `X-Request-Id` or the server generates one.

### Error shape

```json
{
  "type": "https://queryandframe.com/errors/validation",
  "title": "Validation failed",
  "status": 422,
  "detail": "The code field is required.",
  "instance": "/v1/attempts",
  "code": "VALIDATION_ERROR",
  "requestId": "req_01J..."
}
```

### Common status codes

| Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 204 | No content |
| 400 | Bad request |
| 401 | Not authenticated |
| 403 | Not authorized / entitlement missing |
| 404 | Not found |
| 409 | Conflict / duplicate |
| 422 | Validation failed |
| 429 | Rate limited |
| 500 | Internal error |
| 503 | Dependency unavailable |

---

## 2. Authentication

### `POST /v1/auth/google`

Exchange a Google authorization code for a server session.

**Request**

```json
{
  "code": "4/0A...",
  "state": "opaque-state",
  "codeVerifier": "pkce-verifier",
  "redirectUri": "https://app.queryandframe.com/auth/callback"
}
```

**Response 200**

```json
{
  "user": {
    "id": "uuid",
    "email": "avery@example.com",
    "name": "Avery Chen",
    "avatarUrl": "https://...",
    "role": "learner"
  },
  "isNewUser": false
}
```

Sets `__Host-qf_session` (`HttpOnly`, `Secure`, `SameSite=Lax`).

### `POST /v1/auth/logout`

Revokes the session. Returns `204`.

### `GET /v1/auth/session`

Returns the current session and CSRF token.

```json
{
  "user": { "...": "..." },
  "csrfToken": "opaque",
  "expiresAt": "2026-12-02T00:00:00Z"
}
```

---

## 3. Profile and entitlements

### `GET /v1/me`

```json
{
  "user": {
    "id": "uuid",
    "email": "avery@example.com",
    "name": "Avery Chen",
    "role": "learner",
    "createdAt": "2026-11-01T12:00:00Z"
  },
  "profile": {
    "goal": "first_role",
    "experienceLevel": "working",
    "dailyMinutes": 30,
    "preferredRoute": "sql",
    "timezone": "America/Los_Angeles",
    "onboardingCompletedAt": "2026-11-01T12:01:00Z"
  },
  "entitlements": {
    "plan": "free",
    "features": ["modules.1-2", "problems.free", "chart", "readout"]
  }
}
```

### `PATCH /v1/me`

```json
{
  "name": "Avery Chen",
  "goal": "promotion",
  "experienceLevel": "confident",
  "dailyMinutes": 45,
  "preferredRoute": "pandas",
  "timezone": "America/New_York"
}
```

Returns the updated profile. `403` if the account is suspended or deleted.

---

## 4. Catalog

### `GET /v1/catalog`

Returns the published catalog, optionally filtered.

Query params:

- `route=sql|pandas`
- `module=m1`
- `dataset=saas_growth`
- `difficulty=foundation|working|stretch`
- `cursor`
- `limit` (max 100)

```json
{
  "contentVersion": "0.1.0",
  "modules": [
    {
      "id": "m1",
      "slug": "frame-the-question",
      "number": 1,
      "title": "Frame the Question",
      "domain": "SaaS growth",
      "datasetId": "saas_growth",
      "summary": "...",
      "outcomes": ["..."],
      "lessonCount": 4,
      "problemCount": 6
    }
  ],
  "nextCursor": null
}
```

### `GET /v1/lessons/:slug`

Returns lesson content for the authenticated user’s route. Does not include expected answers.

```json
{
  "id": "m1-sql-shape",
  "slug": "sql-shape-of-a-table",
  "moduleId": "m1",
  "route": "sql",
  "title": "The shape of a table",
  "estimatedMinutes": 8,
  "objectives": ["..."],
  "contentMd": "...",
  "codeExample": "...",
  "checkpoint": "...",
  "relatedProblemSlug": "active-base",
  "progress": { "status": "not_started", "completedAt": null }
}
```

### `GET /v1/problems/:slug`

```json
{
  "id": "p1-01",
  "slug": "active-base",
  "moduleId": "m1",
  "number": 1,
  "title": "The active base",
  "datasetId": "saas_growth",
  "difficulty": "foundation",
  "estimatedMinutes": 12,
  "briefMd": "...",
  "questionMd": "...",
  "deliverableMd": "...",
  "constraints": ["..."],
  "tablesUsed": ["accounts", "subscriptions"],
  "starter": { "sql": "...", "pandas": "..." },
  "hints": ["..."],
  "readoutPrompt": "...",
  "readoutRubric": ["..."],
  "chartHint": "...",
  "skills": ["business-definition"],
  "checks": ["..."],
  "expectedColumns": ["plan", "active_accounts"],
  "progress": {
    "sql": { "status": "in_progress", "attempts": 1, "hintsUsed": 1 },
    "pandas": { "status": "not_started", "attempts": 0, "hintsUsed": 0 }
  }
}
```

**Important:** `expected.rows` and `solution` are **not** returned here. They are returned only by the reveal endpoint after the gate.

### `POST /v1/problems/:slug/reveal`

Requires one failed check or three hints.

```json
{
  "route": "sql",
  "reason": "three_hints"
}
```

```json
{
  "solution": "SELECT ...",
  "explanation": "...",
  "modelReadoutStructure": ["..."]
}
```

---

## 5. Attempts and grading

### `POST /v1/attempts`

Server-authoritative grading. The client may send its preview result for comparison, but the server executes the code.

**Headers:** `Idempotency-Key: uuid`

```json
{
  "problemId": "p1-01",
  "route": "sql",
  "code": "SELECT ...",
  "clientDurationMs": 412,
  "hintsUsed": 1,
  "solutionViewed": false,
  "contentVersion": "0.1.0"
}
```

**Response 200**

```json
{
  "attemptId": "uuid",
  "status": "passed",
  "checks": [
    { "id": "runs", "label": "Code runs", "passed": true, "message": "..." },
    { "id": "columns", "label": "Columns", "passed": true, "message": "..." },
    { "id": "row_count", "label": "Rows", "passed": true, "message": "..." },
    { "id": "values", "label": "Values", "passed": true, "message": "..." },
    { "id": "order", "label": "Order", "passed": true, "message": "..." }
  ],
  "resultPreview": {
    "columns": ["plan", "active_accounts"],
    "rows": [["Starter", 99]],
    "truncated": true
  },
  "durationMs": 380,
  "evidenceAdded": ["business-definition", "filtering"]
}
```

If the code errors:

```json
{
  "attemptId": "uuid",
  "status": "error",
  "error": {
    "kind": "syntax",
    "message": "The query stopped at line 4.",
    "line": 4,
    "hint": "Check the FROM clause."
  }
}
```

### `GET /v1/attempts/:id`

Returns attempt metadata, checks, and a bounded `resultPreview` (first 80 rows) for the learner's own verified attempt. Does not return hidden expected values.

### `GET /v1/attempts?problemId=...&route=...`

Cursor-paginated attempt history for the current user.

### Portfolio artifacts

Artifacts are rendered client-side from the learner's own attempt data:

- code and readout from the attempt;
- `resultPreview` for the table and chart;
- problem metadata and skills;
- verification state.

No server-side HTML artifact endpoint exists in v1. A future PDF renderer can reuse the same data without changing the attempt contract.

### `GET /v1/problems/:slug/dual-proof`

Returns the learner's own verified work for both routes so the client can render the Dual proof comparison. Requires both routes to be solved; otherwise `409 dual_proof_incomplete`.

```json
{
  "problemId": "p1-01",
  "slug": "active-base",
  "title": "The active base",
  "skills": ["business-definition", "filtering", "aggregation"],
  "routes": {
    "sql": {
      "status": "solved",
      "code": "SELECT ...",
      "readout": "The active base is ...",
      "attemptId": "uuid",
      "verifiedAt": "2026-12-01T20:35:00.000Z"
    },
    "pandas": {
      "status": "solved",
      "code": "import pandas as pd ...",
      "readout": "The pandas route returns ...",
      "attemptId": "uuid",
      "verifiedAt": "2026-12-01T20:41:00.000Z"
    }
  }
}
```

Rules:

- Only the authenticated learner's attempts are returned.
- No hidden expected values or model solutions are included.
- The endpoint is read-only and idempotent.
- The prototype derives the same view locally from `qf:v1:progress`; no network call exists yet.

---

## 6. Readouts

### `POST /v1/readouts`

```json
{
  "problemId": "p1-01",
  "route": "sql",
  "bodyMd": "The active base is ...",
  "attemptId": "uuid"
}
```

**Response 201**

```json
{
  "id": "uuid",
  "wordCount": 42,
  "rubric": {
    "answer": true,
    "evidence": true,
    "action": false,
    "caveat": false
  },
  "aiFeedback": null
}
```

### `POST /v1/readouts/:id/feedback`

Requests optional AI feedback. Rate-limited to 5 per day on Free, 50 on Pro.

```json
{
  "consent": true
}
```

Returns a rubric-aligned response, never a rewritten readout.

---

## 7. Hints

### `POST /v1/hints`

```json
{
  "problemId": "p1-01",
  "route": "sql",
  "level": 1,
  "code": "SELECT ...",
  "attemptId": "uuid"
}
```

**Response 200**

```json
{
  "level": 1,
  "hint": "Start from subscriptions, not accounts. Which rows were live on March 31?",
  "hintsRemaining": 2
}
```

**Guards**

- Level must be 1–3.
- Level must be sequential.
- Server records usage.
- AI hints are optional; the authored hints are the source of truth.
- Never return the model solution.

---

## 8. Progress and evidence

### `GET /v1/progress`

```json
{
  "lessons": {
    "m1-sql-shape": { "status": "completed", "completedAt": "..." }
  },
  "problems": {
    "p1-01": {
      "sql": { "status": "solved", "attempts": 2, "hintsUsed": 1, "completedAt": "..." },
      "pandas": { "status": "not_started", "attempts": 0, "hintsUsed": 0 }
    }
  },
  "streak": { "current": 4, "longest": 6, "lastActiveDate": "2026-12-01" },
  "activity": [{ "date": "2026-12-01", "minutes": 26, "problemsSolved": 1 }]
}
```

### `PUT /v1/progress/lessons/:lessonId`

```json
{ "status": "completed", "route": "sql", "minutes": 8 }
```

Idempotent.

### `GET /v1/evidence`

```json
{
  "skills": [
    {
      "slug": "business-definition",
      "name": "Business definition",
      "category": "framing",
      "proofCount": 2,
      "routes": ["sql", "pandas"],
      "sources": [
        { "type": "problem", "slug": "active-base", "title": "The active base" }
      ]
    }
  ],
  "dualProofCount": 1,
  "readoutCount": 4
}
```

### `GET /v1/portfolio/:handle`

Public read-only artifact page. Returns `404` if the profile or artifact is not public. No email or PII.

---

## 9. Projects

### `GET /v1/projects`

Returns the two project briefs with progress.

### `GET /v1/projects/:slug`

Returns brief, tasks, rubric, and the user’s notes.

### `PUT /v1/projects/:slug/notes`

```json
{ "notes": "Metric definition: ..." }
```

### `POST /v1/projects/:slug/submissions`

```json
{
  "memoMd": "...",
  "artifact": {
    "chartSpec": { "type": "bar", "x": "department", "y": "median_wait_min" },
    "resultPreview": { "columns": ["..."], "rows": [["..."]] }
  },
  "visibility": "private"
}
```

Returns a submission ID and a status (`submitted`, `reviewed`, `published`).

---

## 10. Billing

### `POST /v1/billing/checkout`

```json
{ "plan": "pro", "interval": "monthly" }
```

Returns a provider checkout URL.

### `POST /v1/billing/portal`

Returns a provider portal URL. Requires an active subscription.

### `POST /v1/webhooks/stripe`

Signature-verified. Idempotent. Handles:

- `checkout.session.completed`
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.payment_failed`

Returns `200` quickly; processing is queued.

---

## 11. Analytics

### `POST /v1/events`

Batch endpoint.

```json
{
  "events": [
    {
      "name": "problem_run",
      "anonymousId": "anon_uuid",
      "properties": {
        "problemId": "p1-01",
        "route": "sql",
        "durationMs": 380,
        "rowCount": 4
      },
      "timestamp": "2026-12-01T20:00:00Z"
    }
  ]
}
```

Server enriches with user ID, session, and request ID. Rejects PII in properties.

---

## 12. Rate limits

| Endpoint | Free | Pro |
|---|---|---|
| `POST /v1/attempts` | 60/hour | 300/hour |
| `POST /v1/hints` | 30/hour | 150/hour |
| `POST /v1/readouts` | 30/hour | 150/hour |
| `POST /v1/readouts/:id/feedback` | 5/day | 50/day |
| `POST /v1/ai/hint` | 10/day | 100/day |
| `POST /v1/auth/*` | 10/minute/IP | 10/minute/IP |

`429` includes `Retry-After`.

---

## 13. Idempotency

- `POST /v1/attempts` requires `Idempotency-Key`.
- `POST /v1/readouts` accepts it.
- `POST /v1/billing/checkout` requires it.
- Webhooks use the provider event ID.
- Replays return the original response for 24 hours.

---

## 14. Webhooks and async jobs

- AI feedback: queued; client polls or receives a server-sent event.
- Portfolio rendering: queued; artifact status is `processing` until ready.
- Billing: queued; entitlement updates are idempotent.
- Email: queued with retries and a dead-letter queue.

---

## 15. API versioning

- Version in the path (`/v1`).
- Additive changes are allowed within a version.
- Breaking changes require `/v2` and a migration window.
- Deprecation: 90 days notice, `Sunset` header, changelog.
- Content version is separate from API version.

---

## 16. Open questions

1. Should the server execute every attempt, or only paid/high-stakes ones?
2. Do we expose a public read-only API for teams?
3. How do we attest client-side preview results without trusting them?
4. What is the maximum code size and execution time?
5. Do we need WebSocket/SSE for long pandas runs?
6. How do we handle content-version drift for in-flight attempts?
