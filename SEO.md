# SEO Strategy — Query & Frame

**Version:** 0.1  
**Scope:** Public marketing, curriculum, and case-file pages; learner workspace is noindex.  
**Goal:** Own the search space between “learn SQL” and “become a data analyst” for people who already know the basics and need real practice.

---

## 1. Positioning for search

Most competitors rank for “learn SQL” and “data analyst course.” Query & Frame should rank for the more specific, higher-intent queries:

- “SQL practice problems for data analysts”
- “pandas practice problems with solutions”
- “how to practice data analysis”
- “data analysis portfolio project ideas”
- “SQL vs pandas for data analysis”
- “how to write an analysis readout”
- “data analyst practice with real datasets”

The content should be **useful without sign-up** and clearly connected to the practice studio.

---

## 2. Page map and indexation

| URL | Page | Index | Primary intent |
|---|---|---|---|
| `/` | Landing | Yes | Brand + category |
| `/learn-sql-for-data-analysis` | SQL route page | Yes | SQL practice |
| `/learn-pandas-for-data-analysis` | pandas route page | Yes | pandas practice |
| `/curriculum` | Public curriculum overview | Yes | Path / outcomes |
| `/practice/sql` | Public problem index | Yes | Practice problems |
| `/practice/pandas` | Public problem index | Yes | Practice problems |
| `/case-files` | Dataset index | Yes | Realistic datasets |
| `/case-files/:slug` | Dataset detail | Yes | Data dictionary / practice |
| `/guides/:slug` | Articles | Yes | Long-tail education |
| `/pricing` | Pricing | Yes | Commercial |
| `/about` | About / method | Yes | Trust |
| `/desk`, `/path`, `/problem/*`, `/lesson/*`, `/evidence`, `/settings` | Learner app | Noindex | Private workspace |
| `/projects/*` | Project briefs | Yes if public; noindex if learner-specific | Portfolio intent |
| `/u/:handle` | Public portfolio | Case-by-case | Proof |

**Rules**

- The learner workspace is `noindex, nofollow`.
- Public problem pages show the brief, schema, and a sample result, but not the full solution.
- Solutions are gated by an attempt; search engines see a “Try this brief” CTA.
- Do not cloaking: the public page must show the same substantive content a user sees before signing in.

---

## 3. Keyword clusters

### Cluster A — SQL practice for analysts

- sql practice problems for data analysts
- advanced sql practice
- sql interview practice data analyst
- sql window functions practice
- sql joins practice problems
- sql case study practice
- sql for data analysis exercises

**Landing pages**

- `/learn-sql-for-data-analysis`
- `/practice/sql`
- `/guides/sql-window-functions-for-analysts`
- `/guides/sql-joins-without-fan-out`
- `/guides/sql-date-boundaries`

### Cluster B — pandas practice

- pandas practice problems
- pandas exercises for data analysis
- pandas groupby practice
- pandas merge practice
- pandas interview questions data analyst
- pandas vs sql for data analysis

**Landing pages**

- `/learn-pandas-for-data-analysis`
- `/practice/pandas`
- `/guides/pandas-groupby-for-analysts`
- `/guides/pandas-merge-validation`
- `/guides/pandas-vs-sql`

### Cluster C — the analyst job

- data analyst practice projects
- data analysis portfolio ideas
- how to become a data analyst
- data analyst skills checklist
- how to write an analysis summary
- data analyst interview case study
- business analyst sql practice

**Landing pages**

- `/curriculum`
- `/guides/data-analyst-portfolio-projects`
- `/guides/how-to-write-an-analysis-readout`
- `/guides/data-analyst-skills-map`
- `/guides/data-analyst-interview-case-study`

### Cluster D — datasets and domains

- saas analytics dataset
- ecommerce analytics dataset
- 311 data analysis
- payments fraud analysis dataset
- marketing campaign analysis dataset
- healthcare operations analytics dataset

**Landing pages**

- `/case-files/:slug`
- `/guides/saas-retention-analysis`
- `/guides/ecommerce-return-rate-analysis`
- `/guides/city-services-sla-analysis`
- `/guides/payments-chargeback-analysis`

---

## 4. Page templates

### Home / landing page

```text
H1: Two tools. One analysis mind.
Sub: A practice studio for people who know a little SQL and pandas — and want to become the analyst a team can trust.
Sections:
  - Real brief preview (SQL/pandas toggle)
  - How it works in three moves: read, run, write the readout
  - Two routes
  - Six-module path
  - Dual proof: same brief, two mental models
  - Progress with proof
  - Free / Pro comparison
  - Final CTA
Structured data: Organization, WebSite, FAQPage (where visible)
```

### Route page

```text
H1: Learn SQL for data analysis by doing the work
Sub: Practice realistic briefs, not syntax drills.
Sections:
  - Who this is for
  - What you will practice (skills)
  - Sample brief (public, no solution)
  - The six-module path
  - How the workroom works, including the three-step rail
  - Dual proof: solve the same brief in SQL and pandas
  - Progress / portfolio
  - FAQ
  - CTA: Start with a real problem
Structured data: Course, FAQPage, BreadcrumbList
```

### Public problem page

```text
H1: {Problem title}
Sub: {Domain} · {difficulty} · {minutes} min
Sections:
  - Brief (public)
  - Schema (public)
  - What you will practice
  - A sample result shape (public, no answer values)
  - “Try this brief” CTA
  - Related problems
  - Related guide
Structured data: LearningResource, BreadcrumbList
```

### Guide page

```text
H1: {Specific promise}
Sub: {Who it is for and what they will be able to do}
Sections:
  - The work problem
  - The pattern
  - A worked example with a public dataset
  - Common mistakes
  - Practice next
  - FAQ
Structured data: Article, FAQPage, BreadcrumbList
```

### Dataset page

```text
H1: {Dataset title}
Sub: {Domain} · {tables} tables · {rows} rows
Sections:
  - What is in the data
  - Table grains and keys
  - Data dictionary
  - Quality issues to watch
  - Problems that use it
  - “Open the case file” CTA
Structured data: Dataset, BreadcrumbList
```

---

## 5. Technical SEO

- Server-render or statically pre-render public pages. The learner app can remain a SPA.
- One canonical URL per page; strip query params that do not change content.
- `sitemap.xml` generated at build time; `robots.txt` disallows learner routes.
- Open Graph and Twitter cards with a generated 1200×630 image per page.
- Semantic HTML: one `h1`, ordered headings, descriptive links.
- Breadcrumbs with `BreadcrumbList`.
- `Course` / `LearningResource` structured data for the path and problems.
- `FAQPage` only where the questions are visibly on the page.
- `Organization` and `WebSite` on the landing page.
- Internal links: every guide links to a route, a dataset, and a problem.
- Marketing screenshots must mirror the live UI in both themes.
- Image alt text describes the data, not “chart.”
- No thin programmatic pages. Every public problem must have unique, useful copy.
- Page speed: static HTML, critical CSS, fonts with `display=swap`, no heavy engine preload.
- Avoid client-side rendering for content that must rank.
- 404 returns a real 404 status.
- Redirects: one hop, permanent, to the canonical URL.

### Example metadata

```html
<title>SQL Practice for Data Analysts — Real Briefs, Real Data | Query & Frame</title>
<meta name="description" content="Practice SQL the way analysts actually work: realistic briefs, real datasets, deterministic checks, and a written readout. Start free." />
<link rel="canonical" href="https://queryandframe.com/learn-sql-for-data-analysis" />
<meta property="og:type" content="website" />
<meta property="og:title" content="SQL Practice for Data Analysts" />
<meta property="og:description" content="Practice the job, not the syntax." />
<meta property="og:image" content="https://queryandframe.com/og/sql-route.png" />
```

---

## 6. Content plan (first 90 days)

### Week 1–2

- Landing page.
- SQL route page.
- pandas route page.
- Curriculum overview.
- Six case-file pages.

### Week 3–4

- “SQL joins without fan-out.”
- “pandas merge validation.”
- “How to write an analysis readout.”
- “SQL vs pandas: which should you practice?”

### Week 5–6

- “SQL window functions for analysts.”
- “pandas groupby for analysts.”
- “Data analyst portfolio projects that do not look like tutorials.”
- “How to define an active user.”

### Week 7–8

- “E-commerce return-rate analysis.”
- “SaaS retention analysis.”
- “311 service equity analysis.”
- “Payments chargeback analysis.”

### Week 9–12

- “Data analyst interview case study.”
- “The 30-minute analysis routine.”
- “What to do when your join doubles revenue.”
- “How to choose a chart that argues.”
- Public problem pages for the first 12 problems.

**Cadence:** two substantial pieces per week, each with a practice CTA and one internal link to a case file.

---

## 7. Internal linking model

```text
Guide → Route page → Public problem → Case file → Sign-up
  ↑         ↑              ↑              ↑
  └─────────┴──────────────┴──────────────┘
             related links
```

Rules:

- Every guide links to one route page and one case file.
- Every case file links to 3–6 problems and 1–2 guides.
- Every public problem links to its case file, its module, and a related guide.
- Use descriptive anchor text, not “click here.”
- Keep the graph shallow: any public page within three clicks of the landing page.

---

## 8. Measurement

| Metric | Target (first 6 months) |
|---|---|
| Indexed public pages | 40+ |
| Organic sessions / month | 5,000 |
| Organic → start rate | 8% |
| Organic → activation | 3% |
| Top-10 keywords | 25 |
| Referring domains | 20 |
| Core Web Vitals “good” | 90% of URLs |
| Public problem pages with a CTA click | 12% |

Track in a privacy-respecting analytics tool. Do not use ad pixels.

---

## 9. AI search and answer engines

- Write direct, quotable answers at the top of each guide.
- Include a short “In one sentence” summary.
- Use clear headings and lists that an answer engine can extract.
- Provide a visible author and review date.
- Add `FAQPage` structured data where relevant.
- Keep the public content genuinely useful; do not gate the explanation.
- Include a canonical source link and a clear brand attribution.

---

## 10. SEO anti-patterns

- Publishing 100 thin pages generated from the same template.
- Hiding the solution but also hiding the substance.
- Keyword-stuffed H1s.
- Duplicate route pages with only the tool name changed.
- Fake reviews or fake salary claims.
- Programmatic pages with no unique data insight.
- Blocking CSS/JS needed for rendering.
- Letting the learner app get indexed.
- Using the same meta description on every page.
