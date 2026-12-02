import { Link } from 'react-router-dom';
import { curriculum } from '../lib/content';
import { DATASET_COPY } from '../lib/datasets';
import { ArrowRight, Clock, Folder, Spark } from '../components/Icons';

export function Projects() {
  return (
    <div className="projects-page">
      <header className="page-masthead">
        <div>
          <div className="kicker">Projects · the long form</div>
          <h1>Two briefs that look like work.</h1>
          <p className="page-masthead__lede">
            Projects are where the individual skills become an analysis. Ambiguous scope, more than
            one defensible answer, and a stakeholder waiting for a recommendation.
          </p>
        </div>
        <div className="page-masthead__stat">
          <strong>2</strong>
          <span>portfolio briefs</span>
        </div>
      </header>

      <div className="project-grid">
        {curriculum.projects.map((project, index) => {
          const dataset = curriculum.datasets[project.datasetId];
          const copy = DATASET_COPY[project.datasetId];
          return (
            <Link key={project.id} to={`/projects/${project.slug}`} className="project-card">
              <div className="project-card__top">
                <span className="project-card__number">{String(index + 1).padStart(2, '0')}</span>
                <span className="kicker">{copy?.tagline}</span>
              </div>
              <h2>{project.title}</h2>
              <p>{project.briefMd.split('\n')[0]}</p>
              <div className="project-card__meta">
                <span><Clock size={14} /> {Math.round(project.estimatedMinutes / 60)}–{Math.round(project.estimatedMinutes / 60) + 1} hr</span>
                <span><Folder size={14} /> {dataset?.title}</span>
                <span>{project.tasks.length} tasks</span>
              </div>
              <div className="project-card__footer">
                <span className="text-btn">Open the project <ArrowRight size={14} /></span>
                <span className="mono">portfolio artifact</span>
              </div>
            </Link>
          );
        })}
      </div>

      <div className="projects-note">
        <Spark size={17} />
        <div>
          <strong>No guided walkthrough.</strong>
          <p>
            You choose the questions, the metric definitions, and the chart. The project page gives
            you the stakeholder brief and the quality bar, not the steps.
          </p>
        </div>
      </div>
    </div>
  );
}
