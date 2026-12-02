import { Link } from 'react-router-dom';
import type { Problem, ProblemRouteState, Route } from '../lib/types';
import { CodeBlock } from './CodeBlock';
import { ArrowRight, Check, Lock, Spark } from './Icons';
import { Drawer } from './Overlay';

export function CompareRoutes({
  open,
  onClose,
  problem,
  sqlState,
  pandasState,
  sqlSolved,
  pandasSolved,
  onSwitch,
}: {
  open: boolean;
  onClose: () => void;
  problem: Problem;
  sqlState: ProblemRouteState;
  pandasState: ProblemRouteState;
  sqlSolved: boolean;
  pandasSolved: boolean;
  onSwitch: (route: Route) => void;
}) {
  const dual = sqlSolved && pandasSolved;
  const completed: Route = sqlSolved ? 'sql' : 'pandas';
  const missing: Route = sqlSolved ? 'pandas' : 'sql';

  const pane = (route: Route, state: ProblemRouteState, solved: boolean) => {
    const isSql = route === 'sql';
    return (
      <section className="compare-pane" aria-label={`${isSql ? 'SQL' : 'pandas'} route`}>
        <header className="compare-pane__head">
          <span className="compare-route">{isSql ? 'SQL' : 'pandas'}</span>
          <span className="compare-pane__model">
            {isSql ? 'Sets, joins, and filters.' : 'Transformations on a frame.'}
          </span>
          <span className={`compare-state ${solved ? 'is-solved' : ''}`}>
            {solved ? <><Check size={13} /> Verified</> : 'In progress'}
          </span>
        </header>
        <CodeBlock
          code={state.code || (isSql ? '-- No query saved yet.' : '# No pandas code saved yet.')}
          language={isSql ? 'sql' : 'python'}
          title={isSql ? 'query.sql' : 'analysis.py'}
          compact
        />
        <div className="compare-readout">
          <span className="kicker">Your readout</span>
          {state.readout ? (
            <p>{state.readout}</p>
          ) : (
            <p className="compare-readout__empty">No readout saved yet.</p>
          )}
        </div>
        <button type="button" className="text-btn compare-pane__open" onClick={() => onSwitch(route)}>
          Open the {isSql ? 'SQL' : 'pandas'} workroom <ArrowRight size={14} />
        </button>
      </section>
    );
  };

  return (
    <Drawer
      open={open}
      onClose={onClose}
      eyebrow="Dual proof"
      title={dual ? 'One question. Two instruments.' : 'One route down. One to go.'}
      wide={dual}
      footer={<button type="button" className="btn btn--ghost" onClick={onClose}>Back to the work</button>}
    >
      {dual ? (
        <>
          <p className="compare-lede">
            Both routes return the same verified result. Compare the code and the readout to see
            what changed in your thinking.
          </p>
          <div className="compare-proof">
            <span><Check size={14} /> SQL verified</span>
            <span><Check size={14} /> pandas verified</span>
            <span className="compare-proof__skills">{problem.skills.slice(0, 3).join(' · ')}</span>
          </div>
          <div className="compare-grid">
            {pane('sql', sqlState, sqlSolved)}
            {pane('pandas', pandasState, pandasSolved)}
          </div>
          <div className="compare-note">
            <Spark size={18} />
            <div>
              <strong>Same answer, different mental model.</strong>
              <p>
                SQL asks what set of rows you want. pandas asks what transformation the data should
                go through. Holding both is the analyst’s advantage.
              </p>
            </div>
          </div>
        </>
      ) : (
        <div className="compare-locked">
          <div className="compare-locked__icon"><Lock size={20} /></div>
          <h3>Solve the same brief with {missing === 'sql' ? 'SQL' : 'pandas'}.</h3>
          <p>
            You finished this brief with {completed === 'sql' ? 'SQL' : 'pandas'}. The second route
            is where the comparison becomes real: same question, same verified result, a different
            way of thinking.
          </p>
          <div className="compare-locked__row">
            <div className={sqlSolved ? 'is-done' : ''}>
              <span>SQL</span>
              <strong>{sqlSolved ? 'Solved' : 'Waiting'}</strong>
            </div>
            <div className={pandasSolved ? 'is-done' : ''}>
              <span>pandas</span>
              <strong>{pandasSolved ? 'Solved' : 'Waiting'}</strong>
            </div>
          </div>
          <button type="button" className="btn btn--ink" onClick={() => onSwitch(missing)}>
            Switch to {missing === 'sql' ? 'SQL' : 'pandas'} <ArrowRight size={16} />
          </button>
          <Link to={`/problem/${problem.slug}`} className="compare-locked__back" onClick={onClose}>
            Back to the current workroom
          </Link>
        </div>
      )}
    </Drawer>
  );
}
