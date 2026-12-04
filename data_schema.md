# Data Schema — Query & Frame

**Version:** 0.1  
**Database:** PostgreSQL 16 (production); localStorage (prototype); CSV (datasets)

This document is the source of truth for persisted data, the content model, and the six teaching datasets. Application code should not invent fields outside these contracts without updating this file.

---

## 1. Design principles

1. **Content and learner data are separate.** Curriculum is versioned and immutable per revision; learner progress references a content revision.
2. **Attempts are append-only.** A learner can retry many times; the best successful attempt is derived, not overwritten.
3. **Evidence is explicit.** A skill is not “completed” because a page was opened; it is demonstrated by a submitted artifact.
4. **Every table has a clear owner.** `users` owns identity, `progress` owns learning state, `attempts` owns execution history, `content` owns curriculum.
5. **No PII in datasets.** Teaching data is synthetic. Production learner PII is limited to identity and account data.
6. **Delete means delete.** A deletion request removes profile data, attempts, readouts, and portfolio artifacts, subject to legal retention.

---

## 2. Entity relationship diagram

```mermaid
erDiagram
  USERS ||--|| PROFILES : has
  USERS ||--o{ ATTEMPTS : makes
  USERS ||--o{ READOUTS : writes
  USERS ||--o{ LESSON_PROGRESS : tracks
  USERS ||--o{ PROBLEM_PROGRESS : tracks
  USERS ||--o{ EVIDENCE : earns
  USERS ||--o{ PROJECT_SUBMISSIONS : submits
  USERS ||--o{ SUBSCRIPTIONS : has
  USERS ||--o{ AUDIT_LOG : acts

  MODULES ||--o{ LESSONS : contains
  MODULES ||--o{ PROBLEMS : contains
  MODULES }o--|| DATASETS : uses
  PROBLEMS ||--o{ ATTEMPTS : receives
  PROBLEMS ||--o{ PROBLEM_PROGRESS : tracks
  PROBLEMS ||--o{ PROBLEM_SKILLS : assesses
  SKILLS ||--o{ PROBLEM_SKILLS : mapped
  SKILLS ||--o{ EVIDENCE : proven_by

  PROJECTS ||--o{ PROJECT_SUBMISSIONS : receives
  PROJECTS }o--|| DATASETS : uses
```

---

## 3. PostgreSQL schema

### 3.1 Extensions and conventions

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- All timestamps are UTC TIMESTAMPTZ.
-- All primary keys are UUIDs unless the table is content-addressable.
-- All tables include created_at; mutable tables include updated_at.
-- Text enums are used instead of PostgreSQL ENUM types for easier migrations.
```

### 3.2 Identity and profile

```sql
CREATE TABLE users (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  google_sub      TEXT UNIQUE,
  email           TEXT UNIQUE,
  email_verified  BOOLEAN NOT NULL DEFAULT FALSE,
  name            TEXT,
  avatar_url      TEXT,
  role            TEXT NOT NULL DEFAULT 'learner'
                  CHECK (role IN ('learner', 'editor', 'admin')),
  status          TEXT NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active', 'suspended', 'deleted')),
  last_seen_at    TIMESTAMPTZ,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE profiles (
  user_id              UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  goal                 TEXT CHECK (goal IN ('first_role', 'promotion', 'interview', 'confidence')),
  experience_level     TEXT CHECK (experience_level IN ('rusty', 'working', 'confident')),
  daily_minutes        INTEGER CHECK (daily_minutes IN (10, 20, 30, 45, 60)),
  preferred_route      TEXT NOT NULL DEFAULT 'sql'
                       CHECK (preferred_route IN ('sql', 'pandas')),
  timezone             TEXT NOT NULL DEFAULT 'UTC',
  onboarding_completed_at TIMESTAMPTZ,
  marketing_opt_in     BOOLEAN NOT NULL DEFAULT FALSE,
  created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE subscriptions (
  id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id              UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  plan                 TEXT NOT NULL CHECK (plan IN ('free', 'pro', 'teams')),
  status               TEXT NOT NULL
                       CHECK (status IN ('trialing', 'active', 'past_due', 'canceled', 'expired')),
  provider             TEXT,
  provider_customer_id TEXT,
  provider_sub_id      TEXT,
  current_period_end   TIMESTAMPTZ,
  cancel_at_period_end BOOLEAN NOT NULL DEFAULT FALSE,
  created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX subscriptions_one_active_per_user
  ON subscriptions (user_id)
  WHERE status IN ('trialing', 'active', 'past_due');
```

### 3.3 Content

```sql
CREATE TABLE content_revisions (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  version       TEXT NOT NULL UNIQUE,
  status        TEXT NOT NULL CHECK (status IN ('draft', 'review', 'published', 'archived')),
  published_at  TIMESTAMPTZ,
  notes         TEXT,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE datasets (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug          TEXT NOT NULL UNIQUE,
  title         TEXT NOT NULL,
  domain        TEXT NOT NULL,
  description   TEXT NOT NULL,
  license       TEXT NOT NULL DEFAULT 'synthetic-educational',
  row_count     INTEGER NOT NULL DEFAULT 0,
  schema_json   JSONB NOT NULL DEFAULT '{}'::jsonb,
  content_revision_id UUID REFERENCES content_revisions(id),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE dataset_tables (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dataset_id    UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
  name          TEXT NOT NULL,
  description   TEXT,
  columns_json  JSONB NOT NULL,
  row_count     INTEGER NOT NULL DEFAULT 0,
  UNIQUE (dataset_id, name)
);

CREATE TABLE modules (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug          TEXT NOT NULL,
  number        INTEGER NOT NULL,
  title         TEXT NOT NULL,
  domain        TEXT NOT NULL,
  summary       TEXT NOT NULL,
  outcomes      JSONB NOT NULL DEFAULT '[]'::jsonb,
  dataset_id    UUID REFERENCES datasets(id),
  content_revision_id UUID NOT NULL REFERENCES content_revisions(id),
  UNIQUE (content_revision_id, slug),
  UNIQUE (content_revision_id, number)
);

CREATE TABLE lessons (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  module_id     UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  slug          TEXT NOT NULL,
  route         TEXT NOT NULL CHECK (route IN ('sql', 'pandas')),
  title         TEXT NOT NULL,
  estimated_minutes INTEGER NOT NULL CHECK (estimated_minutes BETWEEN 3 AND 90),
  objectives    JSONB NOT NULL DEFAULT '[]'::jsonb,
  content_md    TEXT NOT NULL,
  code_example  TEXT,
  checkpoint    TEXT,
  position      INTEGER NOT NULL,
  UNIQUE (module_id, slug, route)
);

CREATE TABLE problems (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  module_id     UUID NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  dataset_id    UUID NOT NULL REFERENCES datasets(id),
  slug          TEXT NOT NULL,
  number        INTEGER NOT NULL,
  title         TEXT NOT NULL,
  difficulty    TEXT NOT NULL CHECK (difficulty IN ('foundation', 'working', 'stretch')),
  estimated_minutes INTEGER NOT NULL CHECK (estimated_minutes BETWEEN 5 AND 120),
  brief_md      TEXT NOT NULL,
  question_md   TEXT NOT NULL,
  deliverable_md TEXT NOT NULL,
  constraints   JSONB NOT NULL DEFAULT '[]'::jsonb,
  tables_used   JSONB NOT NULL DEFAULT '[]'::jsonb,
  starter_sql   TEXT NOT NULL,
  starter_pandas TEXT NOT NULL,
  solution_sql  TEXT NOT NULL,
  solution_pandas TEXT NOT NULL,
  solution_explanation TEXT NOT NULL,
  hints         JSONB NOT NULL CHECK (jsonb_array_length(hints) = 3),
  checks        JSONB NOT NULL,
  expected      JSONB NOT NULL,
  readout_prompt TEXT NOT NULL,
  readout_rubric JSONB NOT NULL DEFAULT '[]'::jsonb,
  chart_hint    TEXT,
  position      INTEGER NOT NULL,
  revision      INTEGER NOT NULL DEFAULT 1,
  UNIQUE (module_id, slug)
);

CREATE TABLE skills (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug          TEXT NOT NULL UNIQUE,
  name          TEXT NOT NULL,
  category      TEXT NOT NULL CHECK (category IN (
                  'framing', 'shaping', 'combining', 'time', 'comparison', 'communication'
                )),
  description   TEXT NOT NULL
);

CREATE TABLE problem_skills (
  problem_id    UUID NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
  skill_id      UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
  weight        NUMERIC(3,2) NOT NULL DEFAULT 1.0 CHECK (weight > 0 AND weight <= 1),
  PRIMARY KEY (problem_id, skill_id)
);

CREATE TABLE projects (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  slug          TEXT NOT NULL UNIQUE,
  title         TEXT NOT NULL,
  dataset_id    UUID NOT NULL REFERENCES datasets(id),
  brief_md      TEXT NOT NULL,
  tasks         JSONB NOT NULL DEFAULT '[]'::jsonb,
  rubric        JSONB NOT NULL DEFAULT '[]'::jsonb,
  estimated_minutes INTEGER NOT NULL,
  content_revision_id UUID NOT NULL REFERENCES content_revisions(id)
);
```

### 3.4 Learning progress

```sql
CREATE TABLE lesson_progress (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id     UUID NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  status        TEXT NOT NULL DEFAULT 'in_progress'
                CHECK (status IN ('in_progress', 'completed')),
  completed_at  TIMESTAMPTZ,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (user_id, lesson_id)
);

CREATE TABLE attempts (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  problem_id    UUID NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
  route         TEXT NOT NULL CHECK (route IN ('sql', 'pandas')),
  code          TEXT NOT NULL,
  status        TEXT NOT NULL CHECK (status IN ('passed', 'failed', 'error', 'timeout')),
  result_preview JSONB,
  checks_passed JSONB NOT NULL DEFAULT '[]'::jsonb,
  error_message TEXT,
  duration_ms   INTEGER,
  hints_used    INTEGER NOT NULL DEFAULT 0,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE problem_progress (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  problem_id    UUID NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
  route         TEXT NOT NULL CHECK (route IN ('sql', 'pandas')),
  status        TEXT NOT NULL DEFAULT 'in_progress'
                CHECK (status IN ('not_started', 'in_progress', 'solved', 'solved_with_support')),
  best_attempt_id UUID REFERENCES attempts(id),
  solution_viewed BOOLEAN NOT NULL DEFAULT FALSE,
  hints_used    INTEGER NOT NULL DEFAULT 0,
  completed_at  TIMESTAMPTZ,
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (user_id, problem_id, route)
);

CREATE TABLE readouts (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  problem_id    UUID NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
  route         TEXT NOT NULL CHECK (route IN ('sql', 'pandas')),
  body_md       TEXT NOT NULL,
  word_count    INTEGER NOT NULL,
  rubric_result JSONB NOT NULL DEFAULT '{}'::jsonb,
  ai_feedback   JSONB,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE evidence (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  skill_id      UUID NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
  source_type   TEXT NOT NULL CHECK (source_type IN ('problem', 'project', 'lesson')),
  source_id     UUID NOT NULL,
  route         TEXT CHECK (route IN ('sql', 'pandas', 'dual')),
  strength      NUMERIC(3,2) NOT NULL DEFAULT 1.0 CHECK (strength > 0 AND strength <= 1),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (user_id, skill_id, source_type, source_id, route)
);

CREATE TABLE streaks (
  user_id       UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  current_days  INTEGER NOT NULL DEFAULT 0,
  longest_days  INTEGER NOT NULL DEFAULT 0,
  last_active_date DATE,
  repair_available_until TIMESTAMPTZ,
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE activity_days (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  activity_date DATE NOT NULL,
  minutes       INTEGER NOT NULL DEFAULT 0,
  problems_solved INTEGER NOT NULL DEFAULT 0,
  lessons_completed INTEGER NOT NULL DEFAULT 0,
  readouts_written INTEGER NOT NULL DEFAULT 0,
  UNIQUE (user_id, activity_date)
);
```

### 3.5 Projects and portfolio

```sql
CREATE TABLE project_submissions (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  project_id    UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  status        TEXT NOT NULL DEFAULT 'draft'
                CHECK (status IN ('draft', 'submitted', 'reviewed', 'published')),
  artifact_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  memo_md       TEXT,
  score         NUMERIC(5,2),
  feedback_md   TEXT,
  visibility    TEXT NOT NULL DEFAULT 'private'
                CHECK (visibility IN ('private', 'unlisted', 'public')),
  public_slug   TEXT UNIQUE,
  submitted_at  TIMESTAMPTZ,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 3.6 AI, analytics, and audit

```sql
CREATE TABLE ai_feedback (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  source_type   TEXT NOT NULL CHECK (source_type IN ('hint', 'readout', 'project')),
  source_id     UUID NOT NULL,
  model         TEXT NOT NULL,
  prompt_version TEXT NOT NULL,
  request_json  JSONB NOT NULL,
  response_md   TEXT NOT NULL,
  tokens_in     INTEGER,
  tokens_out    INTEGER,
  latency_ms    INTEGER,
  safety_flags  JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE analytics_events (
  id            BIGSERIAL PRIMARY KEY,
  user_id       UUID REFERENCES users(id) ON DELETE SET NULL,
  anonymous_id  TEXT,
  name          TEXT NOT NULL,
  properties    JSONB NOT NULL DEFAULT '{}'::jsonb,
  route         TEXT,
  problem_id    UUID,
  session_id    TEXT,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE audit_log (
  id            BIGSERIAL PRIMARY KEY,
  actor_id      UUID REFERENCES users(id) ON DELETE SET NULL,
  action        TEXT NOT NULL,
  entity_type   TEXT NOT NULL,
  entity_id     UUID,
  metadata      JSONB NOT NULL DEFAULT '{}'::jsonb,
  ip_hash       TEXT,
  user_agent    TEXT,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 3.7 Indexes

```sql
CREATE INDEX attempts_user_created_idx ON attempts (user_id, created_at DESC);
CREATE INDEX attempts_problem_route_idx ON attempts (problem_id, route, created_at DESC);
CREATE INDEX problem_progress_user_idx ON problem_progress (user_id, status);
CREATE INDEX readouts_user_created_idx ON readouts (user_id, created_at DESC);
CREATE INDEX evidence_user_skill_idx ON evidence (user_id, skill_id, created_at DESC);
CREATE INDEX analytics_events_name_created_idx ON analytics_events (name, created_at DESC);
CREATE INDEX analytics_events_user_created_idx ON analytics_events (user_id, created_at DESC);
CREATE INDEX audit_log_entity_idx ON audit_log (entity_type, entity_id, created_at DESC);
CREATE INDEX project_submissions_public_idx ON project_submissions (public_slug)
  WHERE visibility = 'public';
```

### 3.8 Row-level security

Enable RLS on all learner-owned tables.

```sql
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE problem_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE lesson_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE readouts ENABLE ROW LEVEL SECURITY;
ALTER TABLE evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE project_submissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity_days ENABLE ROW LEVEL SECURITY;

CREATE POLICY profile_own ON profiles
  FOR ALL USING (user_id = current_setting('app.user_id')::uuid);

CREATE POLICY attempts_own ON attempts
  FOR ALL USING (user_id = current_setting('app.user_id')::uuid);

CREATE POLICY progress_own ON problem_progress
  FOR ALL USING (user_id = current_setting('app.user_id')::uuid);

CREATE POLICY submissions_own ON project_submissions
  FOR ALL USING (user_id = current_setting('app.user_id')::uuid);

-- Public portfolio reads are served through a dedicated view/role,
-- not by weakening the owner policy.
```

The API sets `app.user_id` per request inside a transaction after authentication. Never expose the database directly to the browser.

---

## 4. Content model (JSON)

This is the canonical shape used by `content/curriculum.json`, validated by `scripts/validate_content.py`, and consumed by the app.

```ts
type Route = 'sql' | 'pandas';
type Difficulty = 'foundation' | 'working' | 'stretch';

interface Curriculum {
  contentVersion: string;
  modules: Module[];
  projects: Project[];
  datasets: DatasetMeta[];
}

interface Module {
  id: string;                 // "m1"
  slug: string;               // "frame-the-question"
  number: number;             // 1
  title: string;              // "Frame the Question"
  domain: string;             // "SaaS growth"
  datasetId: string;          // "saas_growth"
  summary: string;
  outcomes: string[];
  lessons: Lesson[];
  problems: Problem[];
}

interface Lesson {
  id: string;                 // "m1-sql-shape"
  slug: string;
  moduleId: string;
  route: Route;
  title: string;
  estimatedMinutes: number;
  objectives: string[];
  contentMd: string;
  codeExample: string;
  checkpoint: string;
  relatedProblemSlug: string;
}

interface Problem {
  id: string;                 // "p1-01"
  slug: string;               // "active-base"
  moduleId: string;
  number: number;             // 1
  title: string;
  datasetId: string;
  difficulty: Difficulty;
  estimatedMinutes: number;
  briefMd: string;
  questionMd: string;
  deliverableMd: string;
  constraints: string[];
  tablesUsed: string[];
  starter: Record<Route, string>;
  hints: [string, string, string];
  solution: {
    sql: string;
    pandas: string;
    explanation: string;
  };
  checks: Check[];
  expected: ExpectedResult;
  readoutPrompt: string;
  readoutRubric: string[];
  chartHint: string;
  skills: string[];           // skill slugs
}

interface Check {
  id: 'runs' | 'columns' | 'row_count' | 'values' | 'order';
  label: string;
  required: boolean;
}

interface ExpectedResult {
  columns: string[];
  rows: unknown[][];
  ordered: boolean;
  numericTolerance: number;   // absolute tolerance for numeric comparisons
}

interface Project {
  id: string;
  slug: string;
  title: string;
  datasetId: string;
  briefMd: string;
  tasks: { id: string; title: string; promptMd: string }[];
  rubric: string[];
  estimatedMinutes: number;
}
```

---

## 5. Prototype localStorage schema

All learner-data keys are namespaced; progress-bearing keys are versioned. `qf:theme` is intentionally unversioned so the pre-paint bootstrap can read it without parsing the app's version scheme. A version mismatch on progress triggers a migration or a reset with a warning.

```text
qf:v1:profile
qf:v1:route
qf:v1:progress
qf:theme
```

Everything else is nested inside `qf:v1:progress`: code, hints, support state, chart specs, readouts, project notes, activity, and streak. There are no separate `qf:v1:code` or `qf:v1:activity` keys.

### `qf:v1:profile`

```json
{
  "version": 1,
  "name": "Avery Chen",
  "goal": "first_role",
  "experienceLevel": "working",
  "dailyMinutes": 30,
  "preferredRoute": "sql",
  "createdAt": "2026-12-01T20:00:00.000Z",
  "onboardingCompletedAt": "2026-12-01T20:02:00.000Z"
}
```

### `qf:theme`

```json
"dark"
```

Allowed values are `"light"` and `"dark"`. The key is intentionally unversioned so the pre-paint bootstrap can read it before the app bundle loads. On first visit, the value is derived from `prefers-color-scheme`; once the learner toggles, the explicit choice wins.

### `qf:v1:progress`

```json
{
  "version": 1,
  "lessons": {
    "m1-sql-shape": { "completedAt": "2026-12-01T20:20:00.000Z", "route": "sql" }
  },
  "problems": {
    "p1-01": {
      "lastRoute": "sql",
      "sql": {
        "status": "solved",
        "attempts": 2,
        "hintsUsed": 1,
        "code": "SELECT ...",
        "readout": "The active base is ...",
        "readoutRubric": [true, true, true, true],
        "chart": { "type": "bar", "x": "plan", "y": "active_accounts" },
        "solutionViewed": false,
        "completedAt": "2026-12-01T20:35:00.000Z"
      },
      "pandas": {
        "status": "in_progress",
        "attempts": 0,
        "hintsUsed": 0,
        "code": ""
      }
    }
  },
  "streak": {
    "current": 4,
    "longest": 6,
    "lastActiveDate": "2026-12-01",
    "repairAvailableUntil": null
  },
  "activity": [
    { "date": "2026-12-01", "minutes": 24, "problemsSolved": 1, "lessonsCompleted": 1 }
  ]
}
```

### Verified result snapshot

Each route state can hold a `lastResult`:

```json
{
  "columns": ["plan", "active_accounts"],
  "rows": [{ "plan": "Starter", "active_accounts": 99 }],
  "rowCount": 4,
  "durationMs": 25,
  "capturedAt": "2026-12-01T20:35:00.000Z",
  "truncated": false,
  "checks": [
    { "id": "columns", "label": "Returns the required columns", "passed": true, "message": "All required columns are present.", "required": true }
  ]
}
```

Rules:

- Captured only when a run passes; a later failed run does not erase the last verified snapshot.
- At most 80 rows are stored. `rowCount` preserves the true size; `truncated` tells the UI to explain the cap.
- The snapshot powers the result table and chart after reload. It is not a second source of truth; the expected result remains canonical.
- Readout review booleans are stored in `readoutRubric` (four values). The review copy is derived at render time.
- Portfolio artifacts are generated on demand; no artifact HTML is stored in localStorage.

### Dual proof

Dual proof has no separate key. It is derived at render time when both `problems[problemId].sql.status` and `problems[problemId].pandas.status` are `solved` or `solved_with_support`. The comparison drawer reads the saved `code` and `readout` from both route states; no additional persistence is required.

### Migration policy

- Every stored object has `version`.
- On boot, run migrations in order (v1 → v2 → …).
- If migration fails, keep a backup under `qf:backup:<timestamp>` and start fresh with a visible notice.
- Code snippets are not migrated unless the editor contract changes.

---

## 6. Teaching datasets

All data is synthetic. Dates are in 2025 unless noted. IDs are stable and generated with a fixed seed so expected results are reproducible.

### 6.1 SaaS growth (`saas_growth`)

**Business context:** A B2B SaaS company with self-serve and sales-assisted plans. Learners practice defining an active customer, segmenting trials, and measuring feature adoption.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `accounts` | 420 | one account | `account_id`, `account_name`, `industry`, `country`, `plan`, `seats`, `status`, `signup_source`, `trial_started_at`, `converted_at`, `created_at`, `churned_at`, `is_internal` |
| `subscriptions` | 408 | one subscription period | `subscription_id`, `account_id`, `plan`, `mrr`, `started_at`, `ended_at`, `status` |
| `events` | 5,101 | one product event | `event_id`, `account_id`, `event_name`, `feature`, `occurred_at` |
| `support_tickets` | 650 | one ticket | `ticket_id`, `account_id`, `opened_at`, `resolved_at`, `priority`, `satisfaction` |

**Relationships:** `accounts 1—N subscriptions`, `accounts 1—N events`, `accounts 1—N support_tickets`.

**Intentional imperfections:** 12 accounts with null `industry`; 6 with null `country`; 4 with `seats = 0`; 10 internal accounts; some churned accounts still have active subscription rows to create a definition trap.

### 6.2 E-commerce (`ecommerce`)

**Business context:** A direct-to-consumer retailer across apparel, home, electronics, beauty, outdoor, and grocery. Learners practice revenue, basket, return, and customer-concentration analysis.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `customers` | 1,000 | one customer | `customer_id`, `signup_date`, `country`, `acquisition_channel` |
| `orders` | 3,000 | one order | `order_id`, `customer_id`, `order_date`, `status`, `channel`, `shipping_country` |
| `order_items` | 7,545 | one line item | `order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price`, `discount` |
| `products` | 120 | one product | `product_id`, `product_name`, `category`, `cost`, `list_price` |
| `returns` | 420 | one returned line | `return_id`, `order_item_id`, `returned_at`, `reason` |

**Relationships:** `customers 1—N orders`, `orders 1—N order_items`, `products 1—N order_items`, `order_items 1—0..1 returns`.

**Intentional imperfections:** cancelled/pending orders; discounts from 0 to 40%; returns only for completed orders; a few products with no sales.

### 6.3 Payments risk (`payments_risk`)

**Business context:** A payments platform serving consumers and small businesses. Learners practice joins, anti-joins, rate calculations, and merchant risk ranking.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `customers` | 1,500 | one customer | `customer_id`, `signup_date`, `country`, `segment`, `risk_tier` |
| `merchants` | 150 | one merchant | `merchant_id`, `merchant_name`, `category`, `country`, `onboarded_at` |
| `transactions` | 8,000 | one transaction | `transaction_id`, `customer_id`, `merchant_id`, `amount`, `currency`, `status`, `payment_method`, `created_at` |
| `chargebacks` | 180 | one chargeback | `chargeback_id`, `transaction_id`, `reason`, `opened_at`, `status`, `amount` |

**Relationships:** `customers 1—N transactions`, `merchants 1—N transactions`, `transactions 1—0..1 chargebacks`.

**Intentional imperfections:** failed/refunded/pending transactions; chargebacks only on captured transactions; some merchants with low volume that should be excluded from rate rankings.

### 6.4 City services (`city_services`)

**Business context:** A fictional city’s 311 service request system. Learners practice time buckets, SLA joins, population normalization, and backlog aging.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `neighborhoods` | 12 | one neighborhood | `neighborhood_id`, `name`, `population`, `district` |
| `sla_targets` | 15 | agency + service type | `agency`, `service_type`, `target_hours` |
| `requests` | 2,000 | one service request | `request_id`, `created_at`, `closed_at`, `agency`, `service_type`, `neighborhood_id`, `status`, `priority`, `channel`, `requester_id` |
| `budgets` | 16 | agency + fiscal year | `agency`, `fiscal_year`, `budget_usd` |

**Relationships:** `neighborhoods 1—N requests`, `sla_targets 1—N requests` on agency + service type.

**Intentional imperfections:** open requests with null `closed_at`; SLA targets missing for one service type; a few requests with `closed_at` before `created_at` (excluded from duration analysis via a quality filter).

### 6.5 Campaign performance (`campaign_performance`)

**Business context:** A growth marketing team running search, social, display, email, podcast, and affiliate campaigns. Learners practice ratio metrics, window functions, and pacing.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `campaigns` | 40 | one campaign | `campaign_id`, `campaign_name`, `channel`, `start_date`, `end_date`, `budget`, `objective` |
| `daily_spend` | 4,642 | campaign + day | `spend_id`, `campaign_id`, `date`, `spend`, `impressions`, `clicks` |
| `conversions` | 2,387 | campaign + day | `conversion_id`, `campaign_id`, `date`, `conversions`, `revenue`, `new_customers` |

**Relationships:** `campaigns 1—N daily_spend`, `campaigns 1—N conversions` on campaign + date.

**Intentional imperfections:** campaigns that ended before the analysis window; days with zero spend; one campaign with a budget but no conversions.

### 6.6 Care operations (`care_operations`)

**Business context:** A fictional hospital network. Learners practice wait-time medians, readmission rates, left-without-being-seen rates, and staffing comparisons.

| Table | Rows | Grain | Key columns |
|---|---:|---|---|
| `patients` | 850 | one patient | `patient_id`, `age_band`, `sex`, `region`, `insurance` |
| `departments` | 6 | one department | `department_id`, `name`, `floor`, `beds` |
| `encounters` | 3,600 | one encounter | `encounter_id`, `patient_id`, `department_id`, `arrived_at`, `triaged_at`, `seen_at`, `discharged_at`, `acuity`, `status`, `readmitted_30d` |
| `staffing` | 552 | department + date | `staffing_id`, `department_id`, `shift_date`, `nurses`, `physicians` |

**Relationships:** `patients 1—N encounters`, `departments 1—N encounters`, `departments 1—N staffing`.

**Intentional imperfections:** LWBS encounters with null `seen_at`; admitted patients with later discharge; a few timestamps out of order to test quality filters; no real patient data.

---

## 7. Data quality and governance

- **No real people.** Names are generated; patient IDs are random; neighborhoods are fictional.
- **No sensitive attributes.** Healthcare data includes age band, sex, region, insurance payer, and encounter timestamps only. No diagnosis, procedure, or free-text notes.
- **Documented grain.** Every table’s grain is stated in the data dictionary; problems depend on it.
- **Stable seeds.** Regenerating data with the same seed produces identical CSVs and expected results.
- **Expected-result versioning.** A data change requires a content revision and re-validation.
- **Licensing.** Synthetic data is project-owned; add a final license before public distribution.

---

## 8. Retention and deletion

| Data | Retention | Deletion behavior |
|---|---|---|
| Profile | Until account deletion | Hard delete within 30 days |
| Attempts | 24 months | Hard delete with account |
| Readouts | Until account deletion | Hard delete; export available first |
| Portfolio artifacts | Until account deletion | Unpublish immediately; hard delete within 30 days |
| Analytics events | 24 months | Pseudonymize user ID after 90 days |
| Audit log | 24 months | Retain for security/legal; no PII beyond actor ID |
| Billing records | 7 years | Retain as required by law |
| Backups | 35 days | Expire automatically |

Deletion flow: request → confirm → revoke sessions → soft-delete account → queue hard delete → notify. Public artifacts are unpublished immediately.
