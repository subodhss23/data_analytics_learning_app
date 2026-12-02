import { Link, useNavigate } from 'react-router-dom';
import { modules } from '../lib/content';
import { useProgress } from '../lib/progress';
import { formatCell } from '../lib/format';
import { CodeBlock } from '../components/CodeBlock';
import { RouteToggle } from '../components/RouteToggle';
import { ArrowRight, ArrowUpRight, Check, Database, Path, Spark } from '../components/Icons';

const HERO_SQL = `SELECT
  a.plan,
  COUNT(DISTINCT a.account_id) AS active_accounts
FROM accounts a
JOIN subscriptions s
  ON s.account_id = a.account_id
WHERE s.started_at <= DATE '2025-03-31'
  AND (s.ended_at IS NULL
       OR s.ended_at >= DATE '2025-03-31')
GROUP BY a.plan
ORDER BY active_accounts DESC;`;

const HERO_PANDAS = `active = subscriptions[
    (subscriptions["started_at"] <= AS_OF)
    & (subscriptions["ended_at"].isna()
       | (subscriptions["ended_at"] >= AS_OF))
]

result = (
    accounts[~accounts["is_internal"]]
    .merge(active[["account_id"]].drop_duplicates())
    .groupby("plan", as_index=False)["account_id"]
    .nunique()
    .rename(columns={"account_id": "active_accounts"})
)`;

const DEMO_ROWS = [
  { plan: 'Starter', active_accounts: 99 },
  { plan: 'Growth', active_accounts: 84 },
  { plan: 'Enterprise', active_accounts: 40 },
];

export function Landing() {
  const { profile, route, setRoute } = useProgress();
  const navigate = useNavigate();

  const start = () => navigate(profile ? '/desk' : '/start');

  return (
    <div className="landing">
      <section className="landing-hero">
        <div className="landing-hero__inner">
          <div className="landing-hero__copy">
            <div className="kicker landing-hero__kicker">
              <span className="kicker__rule" />
              A practice studio for data analysts
            </div>
            <h1 className="landing-hero__title">
              Two tools.
              <br />
              <em>One analysis mind.</em>
            </h1>
            <p className="landing-hero__lede">
              Query &amp; Frame is for people who already know a little SQL and pandas — and want
              to become the analyst a team can trust. Real briefs, real data, real readouts.
            </p>
            <div className="landing-hero__actions">
              <button type="button" className="btn btn--ink btn--lg" onClick={start}>
                {profile ? 'Return to the desk' : 'Start with a real problem'}
                <ArrowRight size={18} />
              </button>
              <a className="btn btn--ghost btn--lg" href="#path">
                See the path
              </a>
            </div>
            <div className="landing-hero__proof">
              <span><strong>36</strong> briefs</span>
              <span><strong>6</strong> case files</span>
              <span><strong>2</strong> routes</span>
              <span><strong>0</strong> videos</span>
            </div>
          </div>

          <div className="hero-card">
            <div className="hero-card__head">
              <div>
                <div className="kicker">Module 01 · The active base</div>
                <h2 className="hero-card__title">One question, two instruments.</h2>
              </div>
              <RouteToggle value={route} onChange={setRoute} size="sm" label="Preview route" />
            </div>
            <div className="hero-card__brief">
              <span className="hero-card__label">The brief</span>
              <p>
                “How many accounts were active on March 31, split by plan? Internal sandboxes do not
                count.”
              </p>
            </div>
            <CodeBlock
              code={route === 'sql' ? HERO_SQL : HERO_PANDAS}
              language={route === 'sql' ? 'sql' : 'python'}
              title={route === 'sql' ? 'query.sql' : 'analysis.py'}
              compact
            />
            <div className="hero-card__result">
              <div className="hero-card__result-head">
                <span className="mono">result</span>
                <span className="hero-card__pass"><Check size={13} /> 4 rows · 2 columns</span>
              </div>
              <table className="mini-table">
                <thead>
                  <tr>
                    <th>plan</th>
                    <th>active_accounts</th>
                  </tr>
                </thead>
                <tbody>
                  {DEMO_ROWS.map((row) => (
                    <tr key={row.plan}>
                      <td>{row.plan}</td>
                      <td className="is-numeric">{formatCell('active_accounts', row.active_accounts)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="hero-card__foot">
              <span className="kicker">This is the work</span>
              <span>Inspect. Query. Frame. Defend.</span>
            </div>
          </div>
        </div>
      </section>

      <section className="how-it-works" aria-label="How Query and Frame works">
        <div className="how-it-works__inner">
          <div className="how-it-works__intro">
            <span className="kicker">How it works</span>
            <h2>One brief. Three clear moves.</h2>
            <p>
              Read the brief, write the query or pandas code, then explain what the result means.
              That is the whole loop.
            </p>
            <button type="button" className="btn btn--vermilion" onClick={start}>
              {profile ? 'Continue learning' : 'Start the first brief'}
              <ArrowRight size={17} />
            </button>
          </div>
          <ol className="how-steps">
            <li>
              <span className="how-steps__num">1</span>
              <div>
                <strong>Read the brief</strong>
                <p>A real business question, a dataset, and a clear deliverable.</p>
              </div>
            </li>
            <li>
              <span className="how-steps__num">2</span>
              <div>
                <strong>Run your analysis</strong>
                <p>Choose SQL or pandas. Run it, see the result, and check your work.</p>
              </div>
            </li>
            <li>
              <span className="how-steps__num">3</span>
              <div>
                <strong>Write the readout</strong>
                <p>Explain the answer, the evidence, the next step, and the caveat.</p>
              </div>
            </li>
          </ol>
        </div>
      </section>

      <section className="section routes-feature">
        <div className="routes-feature__intro">
          <div className="kicker">Two routes</div>
          <h2 className="section__title">Choose your tool. Switch any time.</h2>
          <p className="section__lede">
            SQL teaches you to think in sets. pandas teaches you to think in transformations. Doing
            the same brief both ways is how the mental models become yours.
          </p>
        </div>
        <div className="route-panels">
          <article className={`route-panel ${route === 'sql' ? 'is-active' : ''}`}>
            <div className="route-panel__head">
              <span className="route-panel__mark">S</span>
              <span className="kicker">Route 01</span>
            </div>
            <h3>SQL</h3>
            <p>
              Start where the data lives. Filter, join, aggregate, and window your way to an answer.
            </p>
            <ul>
              <li>Set-based thinking</li>
              <li>Warehouse fluency</li>
              <li>Interview-ready patterns</li>
            </ul>
            <button type="button" className="text-btn" onClick={() => { setRoute('sql'); start(); }}>
              Start on SQL <ArrowUpRight size={15} />
            </button>
          </article>
          <article className={`route-panel ${route === 'pandas' ? 'is-active' : ''}`}>
            <div className="route-panel__head">
              <span className="route-panel__mark">P</span>
              <span className="kicker">Route 02</span>
            </div>
            <h3>pandas</h3>
            <p>
              Start where the analysis moves. Load, reshape, merge, and narrate in Python.
            </p>
            <ul>
              <li>DataFrame thinking</li>
              <li>Reproducible transformation</li>
              <li>Python-heavy team fluency</li>
            </ul>
            <button type="button" className="text-btn" onClick={() => { setRoute('pandas'); start(); }}>
              Start on pandas <ArrowUpRight size={15} />
            </button>
          </article>
        </div>
      </section>

      <section className="section path-feature" id="path">
        <div className="path-feature__intro">
          <div className="kicker">The path</div>
          <h2 className="section__title">A clear path from first query to portfolio.</h2>
          <p className="section__lede">
            Each module adds one analytical idea and one tool pattern, then makes you use it in a
            different business context. The last module is about the work that gets analysis used.
          </p>
          <Link to={profile ? '/path' : '/start'} className="btn btn--ink">
            Open the full path <ArrowRight size={17} />
          </Link>
        </div>
        <div className="path-feature__list">
          {modules.map((module) => (
            <div key={module.id} className="path-feature__row">
              <span className="path-feature__number">{String(module.number).padStart(2, '0')}</span>
              <div>
                <h3>{module.title}</h3>
                <p>{module.summary}</p>
              </div>
              <div className="path-feature__meta">
                <span className="mono">{module.domain}</span>
                <span>{module.problems.length} briefs</span>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="section evidence-feature">
        <div className="evidence-feature__copy">
          <div className="kicker">The evidence</div>
          <h2 className="section__title">See your progress and proof.</h2>
          <p className="section__lede">
            Every solved brief can become an artifact: the question, the method, the chart, and the
            readout. The evidence page shows what you can do, with the work to prove it.
          </p>
          <div className="evidence-feature__points">
            <span><Check size={15} /> SQL proof</span>
            <span><Check size={15} /> pandas proof</span>
            <span><Check size={15} /> dual proof</span>
          </div>
        </div>
        <article className="artifact">
          <div className="artifact__head">
            <span className="kicker">Portfolio artifact · SaaS growth</span>
            <span className="artifact__stamp">FRAMED</span>
          </div>
          <h3>The active base is smaller than the billing base.</h3>
          <p className="artifact__meta">SQL · 12 minutes · 2 attempts · 1 hint</p>
          <div className="artifact__chart" aria-hidden="true">
            {[99, 84, 40, 39].map((value, index) => (
              <span key={index} style={{ height: `${Math.max(14, value)}%` }} />
            ))}
          </div>
          <blockquote>
            “The active base was 262 accounts, led by Starter at 99. The gap to the 277 active
            accounts in billing is the first thing I would reconcile.”
          </blockquote>
          <div className="artifact__foot">
            <span className="mono">definition · filter · aggregation</span>
            <span className="mono">2 min read</span>
          </div>
        </article>
      </section>

      <section className="section pricing-feature" id="pricing">
        <div className="pricing-feature__copy">
          <div className="kicker">The first frame is free</div>
          <h2 className="section__title">Start with the work. Pay for the depth.</h2>
          <p className="section__lede">
            The first two modules and twelve briefs are free. Pro opens the full path, both routes,
            portfolio artifacts, and the AI hint coach.
          </p>
          <Link to={profile ? '/pricing' : '/start'} className="btn btn--ink">
            See pricing <ArrowRight size={17} />
          </Link>
        </div>
        <div className="pricing-feature__plans">
          <div className="price-card">
            <span className="kicker">Free</span>
            <div className="price-card__price">$0</div>
            <p>The first frame, both routes, twelve briefs.</p>
            <ul>
              <li><Check size={14} /> Modules 01–02</li>
              <li><Check size={14} /> 12 problems</li>
              <li><Check size={14} /> Local progress</li>
            </ul>
          </div>
          <div className="price-card price-card--pro">
            <span className="kicker">Pro</span>
            <div className="price-card__price">$24<span>/mo</span></div>
            <p>The full practice studio, both instruments, portfolio proof.</p>
            <ul>
              <li><Check size={14} /> All 36 briefs</li>
              <li><Check size={14} /> 24 lessons + 2 projects</li>
              <li><Check size={14} /> AI hint coach</li>
            </ul>
          </div>
        </div>
      </section>

      <section className="landing-cta">
        <div className="landing-cta__inner">
          <div className="kicker">Issue 01 · now open</div>
          <h2>You already know the syntax.<br /><em>Let’s practice the job.</em></h2>
          <button type="button" className="btn btn--vermilion btn--lg" onClick={start}>
            {profile ? 'Return to the desk' : 'Start the first frame'}
            <ArrowRight size={18} />
          </button>
          <div className="landing-cta__meta">
            <span><Database size={15} /> 6 synthetic case files</span>
            <span><Path size={15} /> 10–12 week path</span>
            <span><Spark size={15} /> No videos. No setup.</span>
          </div>
        </div>
      </section>
    </div>
  );
}
