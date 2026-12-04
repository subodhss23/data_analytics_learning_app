import { Link } from 'react-router-dom';
import {
  curriculum,
  formatProblemNumber,
  getProblemById,
  SKILLS,
  type SkillCategory,
} from '../lib/content';
import { useProgress } from '../lib/progress';
import type { Problem, ProblemRouteState, Route } from '../lib/types';
import { formatMinutes, truncate } from '../lib/format';
import { ArrowRight, Award, Check, Clock, Download, Spark } from '../components/Icons';
import { Stamp } from '../components/ProgressMeasure';

const CATEGORY_LABEL: Record<SkillCategory, string> = {
  framing: 'Framing',
  shaping: 'Shaping',
  combining: 'Combining',
  time: 'Time',
  comparison: 'Comparison',
  communication: 'Communication',
};

const CATEGORY_ORDER: SkillCategory[] = [
  'framing',
  'shaping',
  'combining',
  'time',
  'comparison',
  'communication',
];

export function Evidence() {
  const { progress, route, solvedCount, dualProofCount, lessonCount, isDualProof } = useProgress();
  const solved = solvedCount(route);
  const exportArtifact = async (
    problem: Problem,
    artifactRoute: Route,
    state: ProblemRouteState,
  ) => {
    const { downloadArtifact } = await import('../lib/artifact');
    downloadArtifact(problem, artifactRoute, state);
  };
  const readouts = Object.entries(progress.problems).filter(([, state]) =>
    Boolean(state[route]?.readout),
  );
  const skillMap = new Map<string, { problems: string[]; routes: Set<string> }>();
  Object.entries(progress.problems).forEach(([problemId, state]) => {
    const problem = getProblemById(problemId);
    if (!problem) return;
    (['sql', 'pandas'] as const).forEach((key) => {
      const current = state[key];
      if (current?.status !== 'solved' && current?.status !== 'solved_with_support') return;
      problem.skills.forEach((skill) => {
        const entry = skillMap.get(skill) ?? { problems: [], routes: new Set<string>() };
        if (!entry.problems.includes(problem.title)) entry.problems.push(problem.title);
        entry.routes.add(key);
        skillMap.set(skill, entry);
      });
    });
  });

  return (
    <div className="evidence-page">
      <header className="page-masthead">
        <div>
          <div className="kicker">Progress · your proof of work</div>
          <h1>Your progress, with the work to prove it.</h1>
          <p className="page-masthead__lede">
            Points are a side effect. This page is the record: the skills, the briefs, the readouts,
            and the range across both instruments.
          </p>
        </div>
        <div className="evidence-ledger">
          <div><strong>{solved}</strong><span>briefs solved</span></div>
          <div><strong>{dualProofCount}</strong><span>dual proof</span></div>
          <div><strong>{readouts.length}</strong><span>readouts</span></div>
          <div><strong>{formatMinutes(progress.totalMinutes)}</strong><span>time practiced</span></div>
        </div>
      </header>

      <div className="evidence-grid">
        <section className="evidence-main">
          <div className="evidence-section-head">
            <div>
              <div className="kicker">The skill map</div>
              <h2>Twenty skills. Six categories.</h2>
            </div>
            <span className="mono">{skillMap.size} demonstrated</span>
          </div>

          {CATEGORY_ORDER.map((category) => {
            const entries = [...skillMap.entries()]
              .filter(([slug]) => SKILLS[slug]?.category === category)
              .sort(([a], [b]) => (SKILLS[a]?.name ?? a).localeCompare(SKILLS[b]?.name ?? b));
            if (entries.length === 0) return null;
            return (
              <div key={category} className="skill-group">
                <div className="skill-group__head">
                  <span className="kicker">{CATEGORY_LABEL[category]}</span>
                  <span className="mono">{entries.length} skills</span>
                </div>
                <div className="skill-rows">
                  {entries.map(([slug, entry]) => (
                    <div key={slug} className="skill-row">
                      <span className="skill-row__mark">
                        {entry.routes.size === 2 ? '◆' : '●'}
                      </span>
                      <div className="skill-row__text">
                        <strong>{SKILLS[slug]?.name ?? slug}</strong>
                        <span>{SKILLS[slug]?.description}</span>
                        <span className="skill-row__proof">
                          {entry.problems.slice(0, 3).join(' · ')}
                          {entry.problems.length > 3 ? ` +${entry.problems.length - 3}` : ''}
                        </span>
                      </div>
                      <span className={`proof ${entry.routes.size === 2 ? 'proof--dual' : ''}`}>
                        {entry.routes.size === 2 ? 'DUAL' : [...entry.routes][0] === 'sql' ? 'SQL' : 'PD'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}

          {skillMap.size === 0 && (
            <div className="empty-state">
              <Spark size={20} />
              <h3>The map is empty until you solve something.</h3>
              <p>Open a brief. The first result is the first mark.</p>
              <Link to="/path" className="btn btn--ink">Open the path <ArrowRight size={16} /></Link>
            </div>
          )}
        </section>

        <aside className="evidence-rail">
          <div className="evidence-rail__block">
            <div className="kicker">Portfolio artifacts</div>
            {readouts.length > 0 ? (
              <div className="artifact-list">
                {readouts.slice(0, 4).map(([problemId, state]) => {
                  const problem = getProblemById(problemId);
                  if (!problem) return null;
                  return (
                    <div key={problemId} className="artifact-mini">
                      <Link to={`/problem/${problem.slug}`} className="artifact-mini__main">
                        <div className="artifact-mini__head">
                          <span className="mono">{formatProblemNumber(problem)}</span>
                          <span className={`proof ${isDualProof(problemId) ? 'proof--dual' : ''}`}>
                            {isDualProof(problemId) ? 'DUAL' : route === 'sql' ? 'SQL' : 'PD'}
                          </span>
                        </div>
                        <strong>{problem.title}</strong>
                        <p>{truncate(state[route]?.readout ?? '', 110)}</p>
                      </Link>
                      <div className="artifact-mini__actions">
                        <Link to={`/problem/${problem.slug}`} className="text-btn">
                          Open artifact <ArrowRight size={13} />
                        </Link>
                        <button
                          type="button"
                          className="artifact-mini__download"
                          onClick={() => void exportArtifact(problem, route, state[route])}
                          aria-label={`Download ${problem.title} artifact`}
                          title="Download artifact"
                        >
                          <Download size={13} />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="rail-note">Write a readout after a solved brief and it will appear here.</p>
            )}
          </div>

          <div className="evidence-rail__block">
            <div className="kicker">Lesson record</div>
            <div className="lesson-record">
              <Award size={20} />
              <div>
                <strong>{lessonCount(route)} of 12</strong>
                <span>lessons on this route</span>
              </div>
            </div>
            <Link to="/path" className="text-btn">Continue the path <ArrowRight size={14} /></Link>
          </div>

          <div className="evidence-rail__block evidence-rail__stamp">
            <Stamp small>EVIDENCE, NOT XP</Stamp>
            <p>Every mark on this page points back to a concrete piece of work.</p>
          </div>

          <div className="evidence-rail__block">
            <div className="kicker">Projects</div>
            {Object.keys(progress.projects).length > 0 ? (
              <ul className="project-record">
                {Object.entries(progress.projects).map(([projectId]) => {
                  const project = curriculum.projects.find((entry) => entry.id === projectId);
                  return (
                    <li key={projectId}><Check size={14} /> {project?.title ?? projectId}</li>
                  );
                })}
              </ul>
            ) : (
              <p className="rail-note">No project artifacts yet. Two briefs wait at the end of the path.</p>
            )}
            <Link to="/projects" className="text-btn">Open projects <ArrowRight size={14} /></Link>
          </div>

          <div className="rail-mark">
            <Clock size={15} />
            <span>Speed is not the goal. Repeatable judgment is.</span>
          </div>
        </aside>
      </div>
    </div>
  );
}
