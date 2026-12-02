import { Link } from 'react-router-dom';
import { curriculum, getDatasetProblems } from '../lib/content';
import { DATASET_COPY } from '../lib/datasets';
import { ArrowRight, Database, Table } from '../components/Icons';

export function CaseFiles() {
  const datasets = Object.values(curriculum.datasets);
  return (
    <div className="case-files-page">
      <header className="page-masthead">
        <div>
          <div className="kicker">Case files · six synthetic datasets</div>
          <h1>The data behind the work.</h1>
          <p className="page-masthead__lede">
            Each case file is a small business with a grain, a history, and a few quality problems.
            Read the dictionary before you query.
          </p>
        </div>
        <div className="page-masthead__stat">
          <strong>6</strong>
          <span>domains</span>
        </div>
      </header>

      <div className="case-grid">
        {datasets.map((dataset, index) => {
          const copy = DATASET_COPY[dataset.id];
          const tables = Object.values(dataset.tables);
          const rows = tables.reduce((sum, table) => sum + table.rows, 0);
          const problems = getDatasetProblems(dataset.id);
          return (
            <Link key={dataset.id} to={`/case-files/${dataset.id}`} className="case-card">
              <div className="case-card__head">
                <span className="case-card__number">{String(index + 1).padStart(2, '0')}</span>
                <span className="case-card__tag mono">{copy?.tagline}</span>
              </div>
              <h2>{dataset.title}</h2>
              <p>{copy?.description ?? dataset.description}</p>
              <div className="case-card__stats">
                <span><Database size={14} /> {tables.length} tables</span>
                <span><Table size={14} /> {rows.toLocaleString()} rows</span>
                <span>{problems.length} briefs</span>
              </div>
              <div className="case-card__foot">
                <span className="text-btn">Open the case file <ArrowRight size={14} /></span>
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
