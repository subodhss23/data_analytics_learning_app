import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getProject, curriculum, getDatasetProblems, formatProblemNumber } from '../lib/content';
import { DATASET_COPY } from '../lib/datasets';
import { useProgress } from '../lib/progress';
import { useToast } from '../components/Toast';
import { ArrowLeft, ArrowRight, Check, Clock, Folder, Spark } from '../components/Icons';
import { Stamp } from '../components/ProgressMeasure';
import { NotFound } from './NotFound';

export function ProjectDetail() {
  const { slug } = useParams();
  const project = slug ? getProject(slug) : undefined;
  const { progress, saveProject } = useProgress();
  const { push } = useToast();
  const saved = project ? progress.projects[project.id] : undefined;
  const [notes, setNotes] = useState(saved?.notes ?? '');

  if (!project) return <NotFound />;
  const dataset = curriculum.datasets[project.datasetId];
  const copy = DATASET_COPY[project.datasetId];
  const related = getDatasetProblems(project.datasetId).slice(0, 6);

  return (
    <div className="project-detail-page">
      <div className="lesson-crumb">
        <Link to="/projects" className="text-btn"><ArrowLeft size={14} /> Projects</Link>
        <span className="mono">/</span>
        <span className="mono">{copy?.tagline}</span>
      </div>

      <header className="project-detail-head">
        <div>
          <div className="kicker">Portfolio project · {Math.round(project.estimatedMinutes / 60)}–{Math.round(project.estimatedMinutes / 60) + 1} hours</div>
          <h1>{project.title}</h1>
          <p>{project.briefMd}</p>
        </div>
        <div className="project-detail-head__side">
          <div className="project-detail-fact"><Folder size={15} /> {dataset?.title}</div>
          <div className="project-detail-fact"><Clock size={15} /> {project.tasks.length} tasks</div>
          {saved && <Stamp small>PROJECT SAVED</Stamp>}
        </div>
      </header>

      <div className="project-detail-grid">
        <section className="project-tasks">
          <div className="kicker">The work</div>
          <ol>
            {project.tasks.map((task, index) => (
              <li key={task.id}>
                <span className="project-task__number">{String(index + 1).padStart(2, '0')}</span>
                <div>
                  <h3>{task.title}</h3>
                  <p>{task.promptMd}</p>
                </div>
              </li>
            ))}
          </ol>

          <div className="project-rubric">
            <div className="kicker">The quality bar</div>
            <ul>
              {project.rubric.map((item) => (
                <li key={item}><Check size={14} /> {item}</li>
              ))}
            </ul>
          </div>
        </section>

        <aside className="project-rail">
          <div className="project-note-card">
            <div className="kicker">Your project notes</div>
            <p>Keep the metric definitions, decisions, and open questions here.</p>
            <textarea
              value={notes}
              onChange={(event) => setNotes(event.target.value)}
              rows={10}
              placeholder="Metric definition: …&#10;Population: …&#10;What I checked: …&#10;What I would do next: …"
            />
            <button
              type="button"
              className="btn btn--ink"
              onClick={() => {
                saveProject(project.id, notes);
                push('Project notes saved. The artifact is in your evidence.', 'success');
              }}
            >
              Save project notes
            </button>
          </div>

          <div className="project-note-card">
            <div className="kicker">Open the case</div>
            <p>{copy?.description}</p>
            <Link to={`/case-files/${project.datasetId}`} className="text-btn">
              Open the case file <ArrowRight size={14} />
            </Link>
          </div>

          <div className="project-note-card">
            <div className="kicker">Warm-up briefs</div>
            <div className="project-related">
              {related.map((problem) => (
                <Link key={problem.id} to={`/problem/${problem.slug}`}>
                  <span className="mono">{formatProblemNumber(problem)}</span>
                  <span>{problem.title}</span>
                  <ArrowRight size={13} />
                </Link>
              ))}
            </div>
          </div>

          <div className="lesson-rail__note">
            <Spark size={16} />
            <div>
              <span className="kicker">Artifact</span>
              <p>A strong project ends with a question, a method, one chart, and a recommendation. Not a notebook dump.</p>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
