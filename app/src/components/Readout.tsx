import { useEffect, useMemo, useState } from 'react';
import type { Problem } from '../lib/types';
import { Check, Spark } from './Icons';
import { Stamp } from './ProgressMeasure';

function evaluate(text: string) {
  const normalized = text.toLowerCase();
  return {
    answer: text.trim().length >= 60,
    evidence: /\d/.test(text),
    action: /recommend|should|would|next|action|test|add|reduce|investigate|move|allocate|measure|run|review/.test(
      normalized,
    ),
    caveat: /caveat|limit|assum|cannot|not prove|does not|bias|confound|uncertain|only|correlation/.test(
      normalized,
    ),
  };
}

export function Readout({
  problem,
  value,
  solved,
  onSave,
}: {
  problem: Problem;
  value: string;
  solved: boolean;
  onSave: (text: string, checks: boolean[]) => void;
}) {
  const [text, setText] = useState(value);
  const [saved, setSaved] = useState(Boolean(value));

  useEffect(() => {
    setText(value);
    setSaved(Boolean(value));
  }, [problem.id, value]);

  const checks = useMemo(() => evaluate(text), [text]);
  const checkList = [checks.answer, checks.evidence, checks.action, checks.caveat];
  const ready = text.trim().length >= 80;
  const words = text.trim() ? text.trim().split(/\s+/).length : 0;

  const submit = () => {
    if (!ready) return;
    onSave(text.trim(), checkList);
    setSaved(true);
  };

  return (
    <div className="readout">
      <div className="readout__head">
        <div>
          <div className="kicker">The readout</div>
          <h3>Finish with a finding.</h3>
        </div>
        {saved && <Stamp small>READOUT SAVED</Stamp>}
      </div>

      <p className="readout__prompt">{problem.readoutPrompt}</p>

      {!solved && (
        <div className="readout__note">
          <Spark size={16} />
          <span>You can draft the readout now. It counts once the result check passes.</span>
        </div>
      )}

      <label className="field">
        <span className="field__label">Your readout</span>
        <textarea
          className="readout__input"
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            setSaved(false);
          }}
          placeholder="The active base is 262 accounts, led by Starter at 99. I would check whether the 10 internal sandboxes were excluded before sending this to the CFO. The definition uses paid coverage on March 31, not current status."
          rows={8}
        />
      </label>
      <div className="readout__meta">
        <span className="mono">{words} words</span>
        <span className={ready ? 'readout__ready' : ''}>
          {ready ? 'Ready to save' : 'Aim for 80+ characters'}
        </span>
      </div>

      <div className="readout__rubric">
        <span className="kicker">Self-check</span>
        <ul>
          <li className={checks.answer ? 'is-pass' : ''}>
            <span>{checks.answer ? <Check size={14} /> : <span className="dot" />}</span>
            Answers the question directly
          </li>
          <li className={checks.evidence ? 'is-pass' : ''}>
            <span>{checks.evidence ? <Check size={14} /> : <span className="dot" />}</span>
            Cites at least one number
          </li>
          <li className={checks.action ? 'is-pass' : ''}>
            <span>{checks.action ? <Check size={14} /> : <span className="dot" />}</span>
            Names a next step
          </li>
          <li className={checks.caveat ? 'is-pass' : ''}>
            <span>{checks.caveat ? <Check size={14} /> : <span className="dot" />}</span>
            Names a caveat or limit
          </li>
        </ul>
      </div>

      <details className="readout__guide">
        <summary>What a strong readout includes</summary>
        <ol>
          {problem.readoutRubric.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ol>
        <p>
          Structure: answer, evidence, interpretation, recommendation, caveat. Two sentences can
          be enough if they carry all five.
        </p>
      </details>

      <button type="button" className="btn btn--vermilion readout__submit" onClick={submit} disabled={!ready}>
        Save the readout
      </button>
    </div>
  );
}
