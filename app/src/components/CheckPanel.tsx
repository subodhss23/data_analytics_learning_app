import type { GradeReport } from '../lib/types';
import { Alert, Check, Close, Eye, Hint, Play } from './Icons';

export function CheckPanel({
  report,
  error,
  running,
  expectedColumns,
  onHint,
  onSolution,
  canRevealSolution,
  solutionViewed,
  hintsUsed,
}: {
  report: GradeReport | null;
  error: string | null;
  running: boolean;
  expectedColumns: string[];
  onHint: () => void;
  onSolution: () => void;
  canRevealSolution: boolean;
  solutionViewed: boolean;
  hintsUsed: number;
}) {
  return (
    <section className="check-panel" aria-label="Result check" aria-live="polite">
      <div className="check-panel__head">
        <div>
          <div className="kicker">The check</div>
          <h3>{running ? 'Running…' : report?.passed ? 'Result matches' : 'Compare the shape'}</h3>
        </div>
        <div className="check-panel__actions">
          <button type="button" className="text-btn" onClick={onHint}>
            <Hint size={15} /> Hint {hintsUsed > 0 ? `(${hintsUsed}/3)` : ''}
          </button>
          <button
            type="button"
            className="text-btn"
            onClick={onSolution}
            disabled={!canRevealSolution}
            title={
              canRevealSolution
                ? 'Open the model solution'
                : 'Try a run first, or use all three hints.'
            }
          >
            <Eye size={15} /> {solutionViewed ? 'Solution open' : 'Model solution'}
          </button>
        </div>
      </div>

      {running && (
        <div className="check-loading">
          <span className="check-loading__pulse" />
          <span>Executing in the browser. The result will land here.</span>
        </div>
      )}

      {!running && error && (
        <div className="check-error" role="alert">
          <Alert size={18} />
          <div>
            <strong>The engine stopped.</strong>
            <p>{error}</p>
            <p className="check-error__hint">Your code is still here. Fix the error and run again.</p>
          </div>
        </div>
      )}

      {!running && !error && !report && (
        <div className="check-idle">
          <Play size={18} />
          <div>
            <strong>Run when you are ready.</strong>
            <p>
              The check compares columns, row count, values, and order. It does not grade your
              style.
            </p>
            <div className="check-columns">
              <span className="kicker">Required columns</span>
              {expectedColumns.map((column) => (
                <code key={column}>{column}</code>
              ))}
            </div>
          </div>
        </div>
      )}

      {!running && !error && report && (
        <>
          <ul className="check-list">
            {report.checks.map((check) => (
              <li key={check.id} className={check.passed ? 'is-pass' : 'is-fail'}>
                <span className="check-list__icon">
                  {check.passed ? <Check size={15} /> : <Close size={15} />}
                </span>
                <span className="check-list__text">
                  <strong>{check.label}</strong>
                  <span>{check.message}</span>
                </span>
              </li>
            ))}
          </ul>
          {report.passed ? (
            <div className="check-success">
              <Check size={18} />
              <div>
                <strong>Result matches.</strong>
                <p>Now write the readout. A correct table is the midpoint, not the end.</p>
              </div>
            </div>
          ) : (
            <div className="check-next">
              <strong>One more pass.</strong>
              <p>
                Read the first failing check, then use a hint if the gap is conceptual. The model
                solution unlocks after a real attempt.
              </p>
            </div>
          )}
        </>
      )}
    </section>
  );
}
