import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useProgress } from '../lib/progress';
import { allProblems } from '../lib/content';
import { Logo } from './Logo';
import { RouteToggle } from './RouteToggle';
import { ThemeToggle } from './ThemeToggle';
import { CommandPalette } from './CommandPalette';
import { ArrowRight, Close, Flame, Menu, Search } from './Icons';

const NAV = [
  { to: '/desk', label: 'Home' },
  { to: '/path', label: 'Learn' },
  { to: '/case-files', label: 'Datasets' },
  { to: '/projects', label: 'Projects' },
  { to: '/evidence', label: 'Progress' },
];

export function Shell() {
  const { profile, route, setRoute, progress, isProblemSolved } = useProgress();
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const nextProblem = allProblems.find((problem) => !isProblemSolved(problem.id, route));
  const continueTo = profile
    ? nextProblem
      ? `/problem/${nextProblem.slug}`
      : '/projects'
    : '/start';
  const continueLabel = profile ? 'Continue' : 'Start here';
  const inFocusedTask =
    location.pathname.startsWith('/problem/') || location.pathname.startsWith('/lesson/');
  const initials = profile?.name
    ? profile.name
        .split(' ')
        .map((part) => part[0])
        .join('')
        .slice(0, 2)
        .toUpperCase()
    : 'QF';

  useEffect(() => {
    setMenuOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        setSearchOpen((current) => !current);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  return (
    <div className="app-shell">
      <a className="skip-link" href="#main">Skip to content</a>
      <header className="masthead">
        <div className="masthead__inner">
          <Logo />
          <nav className="main-nav" aria-label="Primary navigation">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) => `main-nav__link ${isActive ? 'is-active' : ''}`}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <div className="masthead__actions">
            <button
              type="button"
              className="search-trigger"
              onClick={() => setSearchOpen(true)}
              aria-label="Search"
            >
              <Search size={16} />
              <span className="search-trigger__label">Search</span>
              <kbd>⌘K</kbd>
            </button>
            {!inFocusedTask && (
              <button
                type="button"
                className="btn btn--ink continue-btn"
                onClick={() => navigate(continueTo)}
              >
                {continueLabel}
                <ArrowRight size={14} />
              </button>
            )}
            <RouteToggle value={route} onChange={setRoute} size="sm" />
            <div className="streak-chip" title={`${progress.streak.current}-day streak`}>
              <Flame size={15} />
              <span>{progress.streak.current}</span>
            </div>
            <ThemeToggle compact />
            <button
              type="button"
              className="avatar"
              onClick={() => navigate('/settings')}
              aria-label="Open profile settings"
            >
              {initials}
            </button>
            <button
              type="button"
              className="icon-btn mobile-menu-btn"
              onClick={() => setMenuOpen((current) => !current)}
              aria-label={menuOpen ? 'Close menu' : 'Open menu'}
              aria-expanded={menuOpen}
            >
              {menuOpen ? <Close size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
        {menuOpen && (
          <div className="mobile-menu">
            <nav aria-label="Mobile navigation">
              {NAV.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) => `mobile-menu__link ${isActive ? 'is-active' : ''}`}
                >
                  {item.label}
                </NavLink>
              ))}
              <NavLink to="/pricing" className="mobile-menu__link">Pricing</NavLink>
              <NavLink to="/settings" className="mobile-menu__link">Settings</NavLink>
            </nav>
            {!inFocusedTask && (
              <button
                type="button"
                className="btn btn--ink mobile-menu__continue"
                onClick={() => navigate(continueTo)}
              >
                {continueLabel}
                <ArrowRight size={15} />
              </button>
            )}
            <div className="mobile-menu__foot">
              <span className="kicker">Route</span>
              <RouteToggle value={route} onChange={setRoute} />
            </div>
            <div className="mobile-menu__appearance">
              <span className="kicker">Appearance</span>
              <ThemeToggle />
            </div>
          </div>
        )}
      </header>

      <main id="main" className="page">
        <div key={location.pathname} className="page-enter">
          <Outlet />
        </div>
      </main>

      <footer className="site-footer">
        <div className="site-footer__inner">
          <div className="site-footer__brand">
            <Logo />
            <p className="site-footer__tagline">
              A practice studio for the work behind the dashboard.
            </p>
          </div>
          <div className="site-footer__index">
            <span className="kicker">Index</span>
            <NavLink to="/path">Learn</NavLink>
            <NavLink to="/case-files">Datasets</NavLink>
            <NavLink to="/projects">Projects</NavLink>
            <NavLink to="/evidence">Progress</NavLink>
          </div>
          <div className="site-footer__index">
            <span className="kicker">Desk</span>
            <NavLink to="/desk">Home</NavLink>
            <NavLink to="/pricing">Pricing</NavLink>
            <NavLink to="/settings">Settings</NavLink>
            <a href="/overview.html" target="_blank" rel="noreferrer">Architecture atlas</a>
          </div>
          <div className="site-footer__note">
            <span className="kicker">Field note</span>
            <p>
              All datasets are synthetic. No real customer, patient, or citizen data is used.
            </p>
            <p className="mono site-footer__copy">© 2026 Query &amp; Frame</p>
          </div>
        </div>
      </footer>

      <CommandPalette open={searchOpen} onClose={() => setSearchOpen(false)} />
    </div>
  );
}
