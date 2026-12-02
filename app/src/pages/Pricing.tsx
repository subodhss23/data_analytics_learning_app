import { Link } from 'react-router-dom';
import { useProgress } from '../lib/progress';
import { useToast } from '../components/Toast';
import { ArrowRight, Check, Spark } from '../components/Icons';

const FEATURES = [
  ['Module 01 and 02 lessons', true, true],
  ['12 free briefs', true, true],
  ['All 36 briefs', false, true],
  ['Both routes and dual proof', true, true],
  ['Chart studio', true, true],
  ['Readout rubric', true, true],
  ['AI hint coach', false, true],
  ['Portfolio artifact export', false, true],
  ['Two project briefs', false, true],
  ['Priority hint queue', false, true],
];

export function Pricing() {
  const { profile } = useProgress();
  const { push } = useToast();

  return (
    <div className="pricing-page">
      <header className="pricing-head">
        <div className="kicker">Pricing · the first frame is free</div>
        <h1>Pay for depth, not for a locked door.</h1>
        <p>
          The first two modules and twelve briefs are free, with both routes and the full workroom.
          Pro opens the rest of the path, the projects, and the AI hint coach.
        </p>
      </header>

      <div className="pricing-plans">
        <article className="plan">
          <div className="plan__head">
            <span className="kicker">Free</span>
            <span className="plan__name">The first frame</span>
          </div>
          <div className="plan__price">$0</div>
          <p className="plan__desc">Enough to know whether this is the way you want to learn.</p>
          <Link to="/path" className="btn btn--ink">Continue free <ArrowRight size={16} /></Link>
          <ul>
            <li><Check size={14} /> Modules 01–02, both routes</li>
            <li><Check size={14} /> 12 graded briefs</li>
            <li><Check size={14} /> Full workroom and chart studio</li>
            <li><Check size={14} /> Local progress</li>
          </ul>
        </article>

        <article className="plan plan--pro">
          <div className="plan__head">
            <span className="kicker">Pro</span>
            <span className="plan__name">The full studio</span>
          </div>
          <div className="plan__price">$24<span>/mo</span></div>
          <p className="plan__desc">For the learner who wants the range and the proof.</p>
          <button
            type="button"
            className="btn btn--vermilion"
            onClick={() =>
              push('Billing is a production-phase feature. The prototype keeps Pro content open.', 'default')
            }
          >
            Join the Pro beta <ArrowRight size={16} />
          </button>
          <ul>
            <li><Check size={14} /> All 36 briefs and 24 lessons</li>
            <li><Check size={14} /> Both routes and dual proof</li>
            <li><Check size={14} /> Two portfolio projects</li>
            <li><Check size={14} /> AI hint coach and portfolio export</li>
          </ul>
          <div className="plan__note">
            {profile?.demo ? 'Demo profile · no payment method on file.' : 'No payment method is collected in this prototype.'}
          </div>
        </article>
      </div>

      <section className="pricing-compare">
        <div className="kicker">Compare</div>
        <table>
          <thead>
            <tr><th>Feature</th><th>Free</th><th>Pro</th></tr>
          </thead>
          <tbody>
            {FEATURES.map(([label, free, pro]) => (
              <tr key={String(label)}>
                <td>{label}</td>
                <td>{free ? <Check size={15} /> : '—'}</td>
                <td>{pro ? <Check size={15} /> : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="pricing-faq">
        <div className="kicker">Questions</div>
        <details>
          <summary>Is this a video course?</summary>
          <p>No. It is a practice studio. You read a short lesson, open a real brief, write the query or pandas code, and finish with a readout.</p>
        </details>
        <details>
          <summary>Do I need to install anything?</summary>
          <p>No. SQL runs in DuckDB-WASM and pandas runs in Pyodide, both in the browser. The first pandas run downloads about 30 MB.</p>
        </details>
        <details>
          <summary>Can I use both SQL and pandas?</summary>
          <p>Yes. Every brief is route-switchable. Solving the same brief both ways earns dual proof.</p>
        </details>
        <details>
          <summary>What happens to my progress?</summary>
          <p>In the prototype, progress is local to this browser. Production adds Google Sign-In and PostgreSQL persistence.</p>
        </details>
        <details>
          <summary>Is the data real?</summary>
          <p>No. All six datasets are synthetic and safe for practice. No real customer, patient, or citizen data is used.</p>
        </details>
      </section>

      <div className="pricing-quote">
        <Spark size={18} />
        <p>“The goal is not to finish the path. It is to be the person someone trusts with the next question.”</p>
      </div>
    </div>
  );
}
