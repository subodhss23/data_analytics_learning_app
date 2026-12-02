import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useProgress } from '../lib/progress';
import { useToast } from '../components/Toast';
import { RouteToggle } from '../components/RouteToggle';
import type { Profile, Route } from '../lib/types';
import { ArrowRight, Check, Spark } from '../components/Icons';

const GOALS: { id: Profile['goal']; label: string; note: string }[] = [
  { id: 'first_role', label: 'First analyst role', note: 'Build proof for the job hunt.' },
  { id: 'promotion', label: 'Promotion', note: 'Become the analyst the team trusts.' },
  { id: 'interview', label: 'Interview prep', note: 'Practice the real work, not puzzles.' },
  { id: 'confidence', label: 'Confidence', note: 'Turn syntax knowledge into judgment.' },
];

const EXPERIENCE: { id: Profile['experienceLevel']; label: string; note: string }[] = [
  { id: 'rusty', label: 'Rusty', note: 'I have used it, but not recently.' },
  { id: 'working', label: 'Working', note: 'I can get by with documentation.' },
  { id: 'confident', label: 'Confident', note: 'I want harder, ambiguous work.' },
];

const MINUTES: Profile['dailyMinutes'][] = [10, 20, 30, 45, 60];

export function Onboarding() {
  const { profile, route, setRoute, completeOnboarding, seedDemo, resetAll } = useProgress();
  const { push } = useToast();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [name, setName] = useState('');
  const [goal, setGoal] = useState<Profile['goal']>('first_role');
  const [experience, setExperience] = useState<Profile['experienceLevel']>('working');
  const [minutes, setMinutes] = useState<Profile['dailyMinutes']>(30);

  if (profile) {
    return (
      <div className="onboarding onboarding--returning">
        <div className="onboarding__panel">
          <div className="kicker">You are already at the desk</div>
          <h1>Welcome back, {profile.name.split(' ')[0]}.</h1>
          <p>
            Your route is {profile.preferredRoute === 'sql' ? 'SQL' : 'pandas'}, and your progress is
            saved on this machine. Head back to the desk when you are ready.
          </p>
          <div className="onboarding__return-actions">
            <Link to="/desk" className="btn btn--ink">Return to the desk <ArrowRight size={17} /></Link>
            <button
              type="button"
              className="btn btn--ghost"
              onClick={() => {
                if (window.confirm('Reset all local progress and start over? This cannot be undone.')) {
                  resetAll();
                  push('Local profile cleared. You can start fresh.', 'default');
                }
              }}
            >
              Reset and start over
            </button>
          </div>
        </div>
      </div>
    );
  }

  const finish = () => {
    const now = new Date().toISOString();
    const nextProfile: Profile = {
      version: 1,
      name: name.trim() || 'Avery Chen',
      goal,
      experienceLevel: experience,
      dailyMinutes: minutes,
      preferredRoute: route,
      createdAt: now,
      onboardingCompletedAt: now,
    };
    completeOnboarding(nextProfile);
    push('Your first brief is ready. Start with the question.', 'success');
    navigate('/problem/active-base');
  };

  return (
    <div className="onboarding">
      <div className="onboarding__aside">
        <div className="kicker">Before you begin</div>
        <p className="onboarding__aside-title">
          Three questions. Then a real brief.
        </p>
        <p className="onboarding__aside-copy">
          This is not a placement test. It shapes the first week: the route, the pace, and the
          language of the feedback.
        </p>
        <div className="onboarding__aside-note">
          <span className="mono">No account required in this prototype.</span>
          <span className="mono">Google Sign-In arrives with the production beta.</span>
        </div>
      </div>

      <div className="onboarding__main">
        <div className="onboarding__progress">
          <span className="mono">0{step + 1} / 03</span>
          <div className="onboarding__progress-track">
            {[0, 1, 2].map((index) => (
              <span key={index} className={index <= step ? 'is-active' : ''} />
            ))}
          </div>
        </div>

        {step === 0 && (
          <section className="onboarding__step">
            <div className="kicker">Choose your route</div>
            <h1>Where do you want to start?</h1>
            <p className="onboarding__lede">
              You can switch routes inside any problem. The choice sets your first lesson, your
              default editor, and the way the path speaks.
            </p>
            <RouteToggle value={route} onChange={setRoute} label="Starting route" />
            <div className="onboarding__routes">
              <button
                type="button"
                className={`onboarding-route ${route === 'sql' ? 'is-active' : ''}`}
                onClick={() => setRoute('sql')}
              >
                <span className="onboarding-route__mark">S</span>
                <span className="kicker">Route 01</span>
                <strong>SQL</strong>
                <p>Start where the data lives. Filter, join, aggregate, window.</p>
                <span className="onboarding-route__best">Best for warehouse-heavy roles</span>
              </button>
              <button
                type="button"
                className={`onboarding-route ${route === 'pandas' ? 'is-active' : ''}`}
                onClick={() => setRoute('pandas')}
              >
                <span className="onboarding-route__mark">P</span>
                <span className="kicker">Route 02</span>
                <strong>pandas</strong>
                <p>Start where the analysis moves. Load, reshape, merge, narrate.</p>
                <span className="onboarding-route__best">Best for Python-heavy teams</span>
              </button>
            </div>
          </section>
        )}

        {step === 1 && (
          <section className="onboarding__step">
            <div className="kicker">Set the bar</div>
            <h1>What are you working toward?</h1>
            <p className="onboarding__lede">
              The path is the same. The emphasis changes: interview prep gets more timed practice;
              promotion gets more stakeholder readouts.
            </p>
            <div className="choice-grid">
              {GOALS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`choice ${goal === item.id ? 'is-active' : ''}`}
                  onClick={() => setGoal(item.id)}
                >
                  <span className="choice__check">{goal === item.id ? <Check size={14} /> : null}</span>
                  <strong>{item.label}</strong>
                  <span>{item.note}</span>
                </button>
              ))}
            </div>
            <div className="kicker onboarding__subkicker">Current comfort</div>
            <div className="choice-grid choice-grid--three">
              {EXPERIENCE.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`choice ${experience === item.id ? 'is-active' : ''}`}
                  onClick={() => setExperience(item.id)}
                >
                  <strong>{item.label}</strong>
                  <span>{item.note}</span>
                </button>
              ))}
            </div>
          </section>
        )}

        {step === 2 && (
          <section className="onboarding__step">
            <div className="kicker">Set the rhythm</div>
            <h1>How much time is real?</h1>
            <p className="onboarding__lede">
              Pick the time you can keep on a normal day, not the time you wish you had. The desk
              will plan around it.
            </p>
            <div className="time-options">
              {MINUTES.map((value) => (
                <button
                  key={value}
                  type="button"
                  className={`time-option ${minutes === value ? 'is-active' : ''}`}
                  onClick={() => setMinutes(value)}
                >
                  <span className="time-option__value">{value}</span>
                  <span className="time-option__unit">min / day</span>
                </button>
              ))}
            </div>
            <label className="field onboarding__name">
              <span className="field__label">What should the desk call you?</span>
              <input
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="Avery Chen"
                autoComplete="name"
              />
            </label>
            <div className="onboarding__summary">
              <Spark size={16} />
              <span>
                You’ll start on {route === 'sql' ? 'SQL' : 'pandas'}, aiming for {goal.replace('_', ' ')},
                with about {minutes} minutes a day.
              </span>
            </div>
          </section>
        )}

        <div className="onboarding__actions">
          {step > 0 ? (
            <button type="button" className="btn btn--ghost" onClick={() => setStep((current) => current - 1)}>
              Back
            </button>
          ) : (
            <button type="button" className="text-btn" onClick={() => { seedDemo(); navigate('/desk'); }}>
              Explore the demo desk instead
            </button>
          )}
          {step < 2 ? (
            <button type="button" className="btn btn--ink" onClick={() => setStep((current) => current + 1)}>
              Continue <ArrowRight size={17} />
            </button>
          ) : (
            <button type="button" className="btn btn--vermilion" onClick={finish}>
              Start the first brief <ArrowRight size={17} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
