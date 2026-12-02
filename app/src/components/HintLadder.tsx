import { Check, Eye, Hint, Lock } from './Icons';

export function HintLadder({
  hints,
  used,
  onRevealNext,
  onShowSolution,
  canShowSolution,
  solutionViewed,
}: {
  hints: string[];
  used: number;
  onRevealNext: () => void;
  onShowSolution: () => void;
  canShowSolution: boolean;
  solutionViewed: boolean;
}) {
  return (
    <div className="hint-ladder">
      <p className="hint-ladder__intro">
        Hints are a ladder, not a shortcut. Each one gives you a little more of the thinking.
      </p>
      <ol className="hint-list">
        {hints.map((hint, index) => {
          const unlocked = index < used;
          return (
            <li key={index} className={`hint-item ${unlocked ? 'is-unlocked' : ''}`}>
              <div className="hint-item__head">
                <span className="hint-item__number mono">0{index + 1}</span>
                <span className="hint-item__label">
                  {index === 0 ? 'Nudge' : index === 1 ? 'Strategy' : 'Reveal'}
                </span>
                {!unlocked && <Lock size={14} />}
              </div>
              {unlocked ? (
                <p>{hint}</p>
              ) : (
                <p className="hint-item__locked">
                  {index === used
                    ? 'The next rung is ready when you are.'
                    : 'Unlocks after the previous hint.'}
                </p>
              )}
            </li>
          );
        })}
      </ol>
      <div className="hint-actions">
        {used < 3 ? (
          <button type="button" className="btn btn--ink" onClick={onRevealNext}>
            <Hint size={16} /> Reveal hint {used + 1}
          </button>
        ) : (
          <span className="hint-actions__done">
            <Check size={15} /> All three hints are open.
          </span>
        )}
        <button
          type="button"
          className="btn btn--ghost"
          onClick={onShowSolution}
          disabled={!canShowSolution}
          title={canShowSolution ? 'Open the model solution' : 'Use all three hints or try a run first.'}
        >
          <Eye size={16} /> {solutionViewed ? 'View solution again' : 'Show model solution'}
        </button>
      </div>
      {!canShowSolution && (
        <p className="hint-ladder__note">
          The model solution unlocks after one failed check or all three hints. Try the work first.
        </p>
      )}
    </div>
  );
}
