import { Link, useNavigate, useParams } from 'react-router-dom';
import { getLesson, getModuleForLesson, getProblem, getRouteLessons } from '../lib/content';
import { useProgress } from '../lib/progress';
import { useToast } from '../components/Toast';
import { Markdown } from '../components/Markdown';
import { CodeBlock } from '../components/CodeBlock';
import { ArrowLeft, ArrowRight, Book, Check, Clock, Spark } from '../components/Icons';
import { NotFound } from './NotFound';

export function LessonPage() {
  const { slug } = useParams();
  const lesson = slug ? getLesson(slug) : undefined;
  const { route, progress, completeLesson } = useProgress();
  const { push } = useToast();
  const navigate = useNavigate();
  if (!lesson) return <NotFound />;

  const module = getModuleForLesson(lesson);
  const related = getProblem(lesson.relatedProblemSlug);
  const complete = Boolean(progress.lessons[lesson.id]);
  const routeLessons = getRouteLessons(route);
  const index = routeLessons.findIndex((item) => item.id === lesson.id);
  const next = index >= 0 ? routeLessons[index + 1] : undefined;

  const markComplete = () => {
    if (!complete) {
      completeLesson(lesson.id, route, lesson.estimatedMinutes);
      push('Lesson complete. The next move is the brief.', 'success');
    }
    if (related) navigate(`/problem/${related.slug}`);
  };

  return (
    <div className="lesson-page">
      <div className="lesson-crumb">
        <Link to="/path" className="text-btn"><ArrowLeft size={14} /> Learn</Link>
        <span className="mono">/</span>
        <span className="mono">{module?.title}</span>
        <span className="mono">/</span>
        <span className="mono">{lesson.route === 'sql' ? 'SQL' : 'pandas'}</span>
      </div>

      <div className="lesson-grid">
        <article className="lesson-main">
          <header className="lesson-head">
            <div className="kicker">Lesson · {lesson.route === 'sql' ? 'SQL route' : 'pandas route'}</div>
            <h1>{lesson.title}</h1>
            <p className="lesson-head__lede">{lesson.objectives[0]}</p>
            <div className="lesson-head__meta">
              <span><Clock size={14} /> {lesson.estimatedMinutes} min</span>
              <span><Book size={14} /> {module?.title}</span>
              {complete && <span className="lesson-complete"><Check size={14} /> Complete</span>}
            </div>
          </header>

          <div className="lesson-objectives">
            <span className="kicker">By the end</span>
            <ul>
              {lesson.objectives.map((objective) => (
                <li key={objective}><Check size={14} /> {objective}</li>
              ))}
            </ul>
          </div>

          <Markdown content={lesson.contentMd} className="lesson-prose" />

          <div className="lesson-code">
            <div className="kicker">The work pattern</div>
            <CodeBlock code={lesson.codeExample} language={lesson.route === 'sql' ? 'sql' : 'python'} />
          </div>

          <div className="lesson-checkpoint">
            <div className="kicker">Checkpoint</div>
            <p>{lesson.checkpoint}</p>
          </div>

          <div className="lesson-actions">
            <button type="button" className="btn btn--ink" onClick={markComplete}>
              {complete ? 'Open the related brief' : 'Mark complete & open the brief'}
              <ArrowRight size={17} />
            </button>
            {next && (
              <Link to={`/lesson/${next.slug}`} className="text-btn">
                Next lesson: {next.title} <ArrowRight size={14} />
              </Link>
            )}
          </div>
        </article>

        <aside className="lesson-rail">
          <div className="lesson-rail__block">
            <div className="kicker">The brief this unlocks</div>
            {related ? (
              <Link to={`/problem/${related.slug}`} className="related-problem">
                <span className="related-problem__num mono">{related.number.toString().padStart(2, '0')}</span>
                <strong>{related.title}</strong>
                <p>{related.questionMd}</p>
                <span className="mono">{related.estimatedMinutes} min · {related.difficulty}</span>
                <span className="text-btn">Open <ArrowRight size={14} /></span>
              </Link>
            ) : (
              <p className="rail-note">No related problem.</p>
            )}
          </div>

          <div className="lesson-rail__block lesson-rail__note">
            <Spark size={16} />
            <div>
              <span className="kicker">Work pattern</span>
              <p>
                Read the lesson once. Then close it and open the brief. The learning happens when
                you have to choose.
              </p>
            </div>
          </div>

          <div className="lesson-rail__block">
            <div className="kicker">Module outcomes</div>
            <ul className="rail-outcomes">
              {module?.outcomes.map((outcome) => (
                <li key={outcome}>{outcome}</li>
              ))}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  );
}
