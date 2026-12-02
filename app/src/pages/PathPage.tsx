import { Link } from 'react-router-dom';
import {
  allProblems,
  DIFFICULTY_LABEL,
  formatModuleNumber,
  formatProblemNumber,
  getModuleLessons,
  modules,
} from '../lib/content';
import { useProgress } from '../lib/progress';
import { ProgressMeasure } from '../components/ProgressMeasure';
import { RouteToggle } from '../components/RouteToggle';
import { ArrowRight, Book, Check, ChevronDown, Clock, Lock, Table } from '../components/Icons';

export function PathPage() {
  const { route, setRoute, progress, isProblemSolved, isDualProof, solvedCount, lessonCount } =
    useProgress();
  const completedLessons = lessonCount(route);
  const solved = solvedCount(route);
  const nextProblem = allProblems.find((problem) => !isProblemSolved(problem.id, route));
  const nextModule = modules.find((module) => module.id === nextProblem?.moduleId);
  const nextLesson = nextModule
    ? getModuleLessons(nextModule, route).find((lesson) => !progress.lessons[lesson.id])
    : undefined;
  const currentModule = modules.find((module) =>
    module.problems.some((problem) => !isProblemSolved(problem.id, route)),
  );
  const openModule = currentModule?.id ?? modules[0]?.id;

  return (
    <div className="path-page">
      <header className="page-masthead page-masthead--row">
        <div>
          <div className="kicker">The path · {route === 'sql' ? 'SQL route' : 'pandas route'}</div>
          <h1>Learn the work in order.</h1>
          <p className="page-masthead__lede">
            Six modules. Two lessons and six briefs each. Switch instruments at any point.
          </p>
        </div>
        <div className="path-page__controls">
          <RouteToggle value={route} onChange={setRoute} />
          <div className="path-page__summary">
            <span><strong>{solved}</strong> / 36 briefs</span>
            <span><strong>{completedLessons}</strong> / 12 lessons</span>
          </div>
        </div>
      </header>

      {nextProblem ? (
        <div className="next-up">
          <div className="next-up__lead">
            <span className="kicker">Next up</span>
            <span className="next-up__count mono">{solved + 1} of 36</span>
          </div>
          <div className="next-up__body">
            <span className="next-up__num mono">{formatProblemNumber(nextProblem)}</span>
            <div>
              <strong>{nextProblem.title}</strong>
              <span>{nextModule?.title} · {nextProblem.estimatedMinutes} min · {nextProblem.difficulty}</span>
            </div>
          </div>
          <div className="next-up__actions">
            <Link to={`/problem/${nextProblem.slug}`} className="btn btn--ink">
              Start this brief <ArrowRight size={16} />
            </Link>
            {nextLesson && (
              <Link to={`/lesson/${nextLesson.slug}`} className="text-btn">
                Read the {nextLesson.estimatedMinutes}-min prep first
              </Link>
            )}
          </div>
        </div>
      ) : (
        <div className="next-up next-up--done">
          <div>
            <span className="kicker">Path complete</span>
            <strong>All 36 briefs are solved on this route.</strong>
          </div>
          <Link to="/projects" className="btn btn--ink">Open a project <ArrowRight size={16} /></Link>
        </div>
      )}

      <div className="path-overview">
        <ProgressMeasure value={solved + completedLessons} total={48} label="Path progress" />
        <span className="mono">
          {Math.round(((solved + completedLessons) / 48) * 100)}%
        </span>
      </div>
      <p className="path-hint">
        Open a module to see its lessons and briefs. The highlighted module is the one you are in now.
      </p>

      <div className="path-list">
        {modules.map((module) => {
          const lessons = getModuleLessons(module, route);
          const moduleItems = lessons.length + module.problems.length;
          const done =
            lessons.filter((lesson) => progress.lessons[lesson.id]).length +
            module.problems.filter((problem) => isProblemSolved(problem.id, route)).length;
          const isCurrent = module.id === openModule;
          return (
            <details key={module.id} className={`path-module ${isCurrent ? 'is-current' : ''}`} open={isCurrent}>
              <summary className="path-module__summary">
                <span className="path-module__number">{formatModuleNumber(module)}</span>
                <span className="path-module__title">
                  <span className="kicker">{module.domain}</span>
                  <strong>{module.title}</strong>
                  <span className="path-module__summary-text">{module.summary}</span>
                </span>
                <span className="path-module__progress">
                  <span className="mono">{done} / {moduleItems}</span>
                  <ProgressMeasure value={done} total={moduleItems} showValue={false} size="sm" />
                </span>
                <ChevronDown size={18} className="path-module__chevron" />
              </summary>
              <div className="path-module__body">
                <div className="path-module__outcomes">
                  {module.outcomes.map((outcome) => (
                    <span key={outcome}><Check size={13} /> {outcome}</span>
                  ))}
                </div>
                <div className="path-rows">
                  {lessons.map((lesson, index) => {
                    const complete = Boolean(progress.lessons[lesson.id]);
                    return (
                      <Link
                        key={lesson.id}
                        to={`/lesson/${lesson.slug}`}
                        className={`path-row path-row--lesson ${complete ? 'is-done' : ''}`}
                      >
                        <span className="path-row__index mono">L{index + 1}</span>
                        <span className="path-row__icon"><Book size={15} /></span>
                        <span className="path-row__title">
                          <strong>{lesson.title}</strong>
                          <span className="path-row__meta">
                            <Clock size={12} /> {lesson.estimatedMinutes} min · lesson
                          </span>
                        </span>
                        <span className="path-row__status">
                          {complete ? (
                            <><Check size={14} /> Done</>
                          ) : lesson.id === nextLesson?.id ? (
                            'Recommended prep'
                          ) : (
                            'Read'
                          )}
                        </span>
                      </Link>
                    );
                  })}
                  {module.problems.map((problem) => {
                    const solvedHere = isProblemSolved(problem.id, route);
                    const dual = isDualProof(problem.id);
                    const otherSolved =
                      progress.problems[problem.id]?.[
                        route === 'sql' ? 'pandas' : 'sql'
                      ]?.status === 'solved' ||
                      progress.problems[problem.id]?.[
                        route === 'sql' ? 'pandas' : 'sql'
                      ]?.status === 'solved_with_support';
                    return (
                      <Link
                        key={problem.id}
                        to={`/problem/${problem.slug}`}
                        className={`path-row path-row--problem ${solvedHere ? 'is-done' : ''}`}
                      >
                        <span className="path-row__index mono">{String(problem.number).padStart(2, '0')}</span>
                        <span className={`difficulty-dot difficulty-dot--${problem.difficulty}`} />
                        <span className="path-row__title">
                          <strong>{problem.title}</strong>
                          <span className="path-row__meta">
                            <Clock size={12} /> {problem.estimatedMinutes} min · {DIFFICULTY_LABEL[problem.difficulty]} · {formatProblemNumber(problem)}
                          </span>
                        </span>
                        <span className="path-row__badges">
                          {problem.id === nextProblem?.id && <span className="path-row__start">Start here</span>}
                          {solvedHere && <span className="proof proof--active">{route === 'sql' ? 'SQL' : 'PD'}</span>}
                          {otherSolved && <span className="proof">{route === 'sql' ? 'PD' : 'SQL'}</span>}
                          {dual && <span className="proof proof--dual">DUAL</span>}
                          {!solvedHere && !otherSolved && <span className="path-row__status">Open</span>}
                          {solvedHere && <span className="path-row__status path-row__status--done"><Check size={14} /> Solved</span>}
                        </span>
                      </Link>
                    );
                  })}
                </div>
                <div className="path-module__foot">
                  <span className="mono"><Table size={14} /> {module.datasetId}</span>
                  <Link to={`/case-files/${module.datasetId}`} className="text-btn">
                    Open the case file <ArrowRight size={14} />
                  </Link>
                </div>
              </div>
            </details>
          );
        })}
      </div>

      <div className="path-note">
        <Lock size={16} />
        <div>
          <strong>Follow it in order, or jump to a brief.</strong>
          <p>
            The path is the recommended sequence. If you want a harder brief now, open it. The
            Continue button will always bring you back to the next unfinished step.
          </p>
        </div>
      </div>
    </div>
  );
}
