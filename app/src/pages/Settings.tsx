import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useProgress } from '../lib/progress';
import { useTheme } from '../lib/theme';
import { curriculum } from '../lib/content';
import { useToast } from '../components/Toast';
import { RouteToggle } from '../components/RouteToggle';
import type { Profile } from '../lib/types';
import { ArrowRight, Download, Moon, Rotate, Spark, Sun, User } from '../components/Icons';

export function Settings() {
  const {
    profile,
    route,
    setRoute,
    progress,
    updateProfile,
    seedDemo,
    resetAll,
  } = useProgress();
  const { push } = useToast();
  const { theme, setTheme } = useTheme();
  const [name, setName] = useState(profile?.name ?? '');
  const [minutes, setMinutes] = useState<Profile['dailyMinutes']>(profile?.dailyMinutes ?? 30);

  if (!profile) return null;

  const save = () => {
    updateProfile({ name: name.trim() || profile.name, dailyMinutes: minutes });
    push('Profile updated.', 'success');
  };

  const exportProgress = () => {
    const blob = new Blob([JSON.stringify(progress, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'query-and-frame-progress.json';
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="settings-page">
      <header className="page-masthead">
        <div>
          <div className="kicker">Settings · local prototype profile</div>
          <h1>The desk, adjusted.</h1>
          <p className="page-masthead__lede">
            This prototype stores your profile and progress in this browser. Production moves them
            to your Google account and PostgreSQL.
          </p>
        </div>
        <div className="settings-avatar">
          <span>{profile.name.split(' ').map((part) => part[0]).join('').slice(0, 2).toUpperCase()}</span>
          <strong>{profile.name}</strong>
          <span className="mono">{profile.demo ? 'demo profile' : 'local profile'}</span>
        </div>
      </header>

      <div className="settings-grid">
        <section className="settings-panel">
          <div className="kicker">Appearance</div>
          <h2>Choose your reading mode.</h2>
          <div className="theme-options">
            <button
              type="button"
              className={`theme-option ${theme === 'light' ? 'is-active' : ''}`}
              onClick={() => setTheme('light')}
              aria-pressed={theme === 'light'}
            >
              <Sun size={18} />
              <span><strong>Light</strong><small>Warm paper and ink.</small></span>
            </button>
            <button
              type="button"
              className={`theme-option ${theme === 'dark' ? 'is-active' : ''}`}
              onClick={() => setTheme('dark')}
              aria-pressed={theme === 'dark'}
            >
              <Moon size={18} />
              <span><strong>Dark</strong><small>Low-light workspace.</small></span>
            </button>
          </div>
        </section>

        <section className="settings-panel">
          <div className="kicker">Profile</div>
          <label className="field">
            <span className="field__label">Name</span>
            <input value={name} onChange={(event) => setName(event.target.value)} />
          </label>
          <label className="field">
            <span className="field__label">Daily time</span>
            <select
              value={minutes}
              onChange={(event) => setMinutes(Number(event.target.value) as Profile['dailyMinutes'])}
            >
              {[10, 20, 30, 45, 60].map((value) => (
                <option key={value} value={value}>{value} minutes</option>
              ))}
            </select>
          </label>
          <div className="settings-field">
            <span className="field__label">Default route</span>
            <RouteToggle value={route} onChange={setRoute} />
            <p className="field__hint">The workroom still lets you switch per problem.</p>
          </div>
          <button type="button" className="btn btn--ink" onClick={save}>Save profile</button>
        </section>

        <section className="settings-panel">
          <div className="kicker">Data</div>
          <div className="settings-stat">
            <strong>{Object.keys(progress.problems).length}</strong>
            <span>briefs opened</span>
          </div>
          <div className="settings-stat">
            <strong>{Object.keys(progress.lessons).length}</strong>
            <span>lessons completed</span>
          </div>
          <div className="settings-stat">
            <strong>{progress.totalMinutes}</strong>
            <span>minutes practiced</span>
          </div>
          <div className="settings-actions">
            <button type="button" className="btn btn--ghost" onClick={exportProgress}>
              <Download size={16} /> Export progress
            </button>
            <button
              type="button"
              className="btn btn--ghost"
              onClick={() => {
                if (window.confirm('Load the demo profile? This will replace the current local profile and progress.')) {
                  seedDemo();
                  push('Demo desk loaded. Four days of evidence are waiting.', 'success');
                }
              }}
            >
              <Spark size={16} /> Load demo desk
            </button>
          </div>
        </section>

        <section className="settings-panel settings-panel--danger">
          <div className="kicker">Reset</div>
          <h2>Start from a clean page.</h2>
          <p>
            This clears the local profile, code, hints, readouts, and progress. It cannot be undone.
          </p>
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => {
              if (window.confirm('Clear all local data and return to onboarding?')) {
                resetAll();
                push('Local data cleared.', 'default');
              }
            }}
          >
            <Rotate size={16} /> Clear all local data
          </button>
        </section>

        <section className="settings-panel settings-panel--quiet">
          <div className="kicker">About this prototype</div>
          <p>
            Query &amp; Frame v0.1. Content version {curriculum.contentVersion}. SQL runs in DuckDB-WASM; pandas runs in Pyodide. No backend, no database, no account.
          </p>
          <div className="settings-links">
            <Link to="/pricing" className="text-btn">Pricing <ArrowRight size={14} /></Link>
            <a href="/overview.html" target="_blank" rel="noreferrer" className="text-btn">Architecture atlas <ArrowRight size={14} /></a>
            <Link to="/desk" className="text-btn">Back to the desk <ArrowRight size={14} /></Link>
          </div>
          <div className="settings-user">
            <User size={15} />
            <span>Google Sign-In arrives with the production beta.</span>
          </div>
        </section>
      </div>
    </div>
  );
}
