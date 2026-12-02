import { Link } from 'react-router-dom';
import {
  allProblems,
  DIFFICULTY_LABEL,
  formatProblemNumber,
  getModuleById,
  getProblemById,
  SKILLS,
} from '../lib/content';
import { useProgress } from '../lib/progress';
import { formatDateLabel, formatMinutes, truncate } from '../lib/format';
import { ProgressMeasure } from '../components/ProgressMeasure';
import { ArrowRight, Book, Check, Clock, Flame, Path, Spark, Table } from '../components/Icons';

function lastDays(count: number) {
  const days: { date: Date; key: string; label: string }[] = [];
  for (let index = count - 1; index >= 0; index -= 1) {
    const date = new Date();
    date.setDate(date.getDate() - index);
    const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
    days.push({
      date,
      key,
      label: date.toLocaleDateString('en-US', { weekday: 'short' }).slice(0, 2),
    });
  }
  return days;
}

export function Desk() {
  const {
    profile,
    route,
    progress,
    isProblemSolved,
    solvedCount,
    lessonCount,
    dualProofCount,
  } = useProgress();

  const nextProblem = allProblems.find((problem) => !isProblemSolved(problem.id, route));
  const module = nextProblem ? getModuleById(nextProblem.moduleId) : undefined;
  const nextLesson = module
    ? module.lessons.filter((lesson) => lesson.route === route).find((lesson) => !progress.lessons[lesson.id])
    : undefined;
  const solved = solvedCount(route);
  const lessonsDone = lessonCount(route);
  const days = lastDays(7);
  const weekMinutes = progress.activity
    .filter((day) => days.some((entry) => entry.key === day.date))
    .reduce((sum, day) => sum + day.minutes, 0);
  const weekProblems = progress.activity
    .filter((day) => days.some((entry) => entry.key === day.date))
    .reduce((sum, day) => sum + day.problemsSolved, 0);

  const solvedEntries = Object.entries(progress.problems)
    .filter(([, state]) => {
      const current = state[route];
      return current?.status === 'solved' || current?.status === 'solved_with_support';
    })
    .sort(([, a], [, b]) => {
      const aDate = a[route]?.completedAt ?? '';
      const bDate = b[route]?.completedAt ?? '';
      return bDate.localeCompare(aDate);
    });
  const lastSolved = solvedEntries[0] ? getProblemById(solvedEntries[0][0]) : undefined;
  const lastReadout = solvedEntries[0]?.[1][route]?.readout ?? '';
  const nextThree = allProblems
    .filter((problem) => problem.id !== nextProblem?.id && !isProblemSolved(problem.id, route))
    .slice(0, 3);

  const skillCounts = new Map<string, number>();
  Object.entries(progress.problems).forEach(([problemId, state]) => {
    const current = state[route];
    if (current?.status !== 'solved' && current?.status !== 'solved_with_support') return;
    const problem = getProblemById(problemId);
    problem?.skills.forEach((skill) => {
      skillCounts.set(skill, (skillCounts.get(skill) ?? 0) + 1);
    });
  });
  const topSkills = [...skillCounts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4);

  const today = new Date();
  const greeting =
    today.getHours() < 12 ? 'Good morning' : today.getHours() < 18 ? 'Good afternoon' : 'Good evening';

  return (
    <div className="desk-page">
      <header className="page-masthead">
        <div>
          <div className="kicker">The desk · {formatDateLabel(today)}</div>
          <h1>{greeting}, {profile?.name.split(' ')[0] ?? 'Analyst'}.</h1>
          <p className="page-masthead__lede">
            Pick up where you left off. One brief is enough for today.
          </p>
        </div>
        <div className="desk-route">
          <span className="kicker">Current route</span>
          <span className="desk-route__value">{route === 'sql' ? 'SQL' : 'pandas'}</span>
          <span className="desk-route__note">
            {route === 'sql' ? 'Set-based thinking' : 'DataFrame thinking'}
          </span>
        </div>
      </header>

      <div className="desk-grid">
        <section className="desk-main">
          {nextProblem ? (
            <article className="today-frame">
              <div className="today-frame__head">
                <div className="today-frame__eyebrow">
                  <span className="kicker">Your next step</span>
                  <span className="today-frame__count mono">{solved + 1} of 36</span>
                  {solved === 0 && <span className="start-badge">Start here</span>}
                </div>
                <span className={`difficulty difficulty--${nextProblem.difficulty}`}>
                  {DIFFICULTY_LABEL[nextProblem.difficulty]}
                </span>
              </div>
              <div className="today-frame__body">
                <div className="today-frame__meta">
                  <span className="mono">{formatProblemNumber(nextProblem)}</span>
                  <span>{module?.title}</span>
                </div>
                <h2>{nextProblem.title}</h2>
                <p>{truncate(nextProblem.briefMd, 220)}</p>
                <div className="today-frame__facts">
                  <span><Clock size={15} /> {nextProblem.estimatedMinutes} min</span>
                  <span><Table size={15} /> {module?.domain}</span>
                  <span><Path size={15} /> {nextProblem.tablesUsed.join(' · ')}</span>
                </div>
                <div className="today-frame__actions">
                  <Link to={`/problem/${nextProblem.slug}`} className="btn btn--ink">
                    {solved === 0 ? 'Start this brief' : 'Open the workroom'} <ArrowRight size={17} />
                  </Link>
                  {nextLesson && (
                    <Link to={`/lesson/${nextLesson.slug}`} className="text-btn">
                      <Book size={15} /> Read the {nextLesson.estimatedMinutes}-min prep first
                    </Link>
                  )}
                </div>
              </div>
              <div className="today-frame__foot">
                <span className="kicker">Why this one</span>
                <p>
                  It teaches the module’s core move — defining the population — before the harder
                  briefs build on it.
                </p>
              </div>
            </article>
          ) : (
            <article className="today-frame today-frame--complete">
              <div className="kicker">Path complete</div>
              <h2>You have solved every brief on this route.</h2>
              <p>
                Now prove the range: re-solve six problems in the other instrument, or turn your
                readouts into a project artifact.
              </p>
              <div className="today-frame__actions">
                <Link to="/projects" className="btn btn--ink">Open a project <ArrowRight size={17} /></Link>
                <Link to="/evidence" className="text-btn">Review the evidence</Link>
              </div>
            </article>
          )}

          <div className="desk-two">
            <section className="desk-panel">
              <div className="desk-panel__head">
                <div className="kicker">Continue the thread</div>
                <Link to="/path" className="text-btn">Full path <ArrowRight size={14} /></Link>
              </div>
              {lastSolved ? (
                <Link to={`/problem/${lastSolved.slug}`} className="thread-card">
                  <span className="thread-card__mark"><Check size={14} /></span>
                  <div>
                    <h3>{lastSolved.title}</h3>
                    <p>
                      {truncate(lastReadout || lastSolved.readoutPrompt, 110)}
                    </p>
                  </div>
                  <span className="thread-card__meta">{formatProblemNumber(lastSolved)}</span>
                </Link>
              ) : (
                <div className="desk-empty">
                  <p>No completed briefs yet. The first frame is the beginning of the thread.</p>
                  <Link to="/path" className="text-btn">See the path</Link>
                </div>
              )}
            </section>

            <section className="desk-panel">
              <div className="desk-panel__head">
                <div className="kicker">This week</div>
                <span className="mono">{formatMinutes(weekMinutes)}</span>
              </div>
              <div className="week-marks">
                {days.map((day) => {
                  const activity = progress.activity.find((entry) => entry.date === day.key);
                  return (
                    <div key={day.key} className={`week-mark ${activity ? 'is-active' : ''}`}>
                      <span className="week-mark__bar" style={{ height: `${Math.min(100, 12 + (activity?.minutes ?? 0) * 2.2)}%` }} />
                      <span className="week-mark__label">{day.label}</span>
                    </div>
                  );
                })}
              </div>
              <div className="week-stats">
                <div><strong>{weekProblems}</strong><span>frames solved</span></div>
                <div><strong>{progress.streak.current}</strong><span>day streak</span></div>
                <div><strong>{dualProofCount}</strong><span>dual proof</span></div>
              </div>
              <div className="week-note">
                <Flame size={15} />
                <span>
                  {progress.streak.current > 0
                    ? 'A streak is a rhythm, not a debt. A missed day is repairable.'
                    : 'Start a rhythm today. One frame is enough.'}
                </span>
              </div>
            </section>
          </div>

          {nextThree.length > 0 && (
            <section className="desk-panel desk-next">
              <div className="desk-panel__head">
                <div className="kicker">The next three</div>
                <Link to="/path" className="text-btn">Full path <ArrowRight size={14} /></Link>
              </div>
              <div className="next-list">
                {nextThree.map((problem, index) => {
                  const problemModule = getModuleById(problem.moduleId);
                  return (
                    <Link key={problem.id} to={`/problem/${problem.slug}`} className="next-row">
                      <span className="next-row__num mono">0{index + 1}</span>
                      <span className="next-row__title">
                        <strong>{problem.title}</strong>
                        <span>{problemModule?.title} · {problem.estimatedMinutes} min</span>
                      </span>
                      <ArrowRight size={14} />
                    </Link>
                  );
                })}
              </div>
            </section>
          )}
        </section>

        <aside className="desk-rail">
          <section className="rail-block">
            <div className="kicker">Route progress</div>
            <div className="rail-progress">
              <span className="rail-progress__value">{Math.round((solved / 36) * 100)}%</span>
              <span className="rail-progress__label">of the briefs on {route === 'sql' ? 'SQL' : 'pandas'}</span>
            </div>
            <ProgressMeasure value={solved} total={36} label="Problems" />
            <ProgressMeasure value={lessonsDone} total={12} label="Lessons" />
            <Link to="/path" className="text-btn">Open the path <ArrowRight size={14} /></Link>
          </section>

          <section className="rail-block">
            <div className="kicker">Evidence</div>
            {topSkills.length > 0 ? (
              <ul className="evidence-list">
                {topSkills.map(([slug, count]) => (
                  <li key={slug}>
                    <span className="evidence-list__mark" />
                    <div>
                      <strong>{SKILLS[slug]?.name ?? slug}</strong>
                      <span>{count} {count === 1 ? 'proof' : 'proofs'}</span>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="rail-note">Your skill map appears after the first solved brief.</p>
            )}
            <Link to="/evidence" className="text-btn">See all evidence <ArrowRight size={14} /></Link>
          </section>

          <section className="field-note">
            <div className="kicker">Field note</div>
            <p className="field-note__quote">
              “A metric is a definition, not a column. Write the definition before you write the
              query.”
            </p>
            <span className="field-note__source">Module 01 · Frame the Question</span>
          </section>

          <section className="rail-block rail-block--quiet">
            <div className="kicker">The next layer</div>
            <p className="rail-note">
              Two portfolio projects wait at the end of the path. They are longer, messier, and
              closer to the job.
            </p>
            <Link to="/projects" className="text-btn">See projects <ArrowRight size={14} /></Link>
          </section>

          <div className="rail-mark">
            <Spark size={16} />
            <span>Built for the work behind the dashboard.</span>
          </div>
        </aside>
      </div>
    </div>
  );
}
