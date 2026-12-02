import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  curriculum,
  DIFFICULTY_LABEL,
  formatProblemNumber,
  getDatasetProblems,
} from '../lib/content';
import { DATASET_COPY } from '../lib/datasets';
import { ArrowLeft, ArrowRight, Database, Table } from '../components/Icons';
import { NotFound } from './NotFound';

function parsePreview(text: string) {
  const lines = text.replace(/\r/g, '').split('\n').filter(Boolean).slice(0, 7);
  if (lines.length === 0) return { headers: [], rows: [] };
  const parse = (line: string) => {
    const cells: string[] = [];
    let current = '';
    let quoted = false;
    for (let index = 0; index < line.length; index += 1) {
      const char = line[index];
      if (char === '"') {
        if (quoted && line[index + 1] === '"') {
          current += '"';
          index += 1;
        } else {
          quoted = !quoted;
        }
      } else if (char === ',' && !quoted) {
        cells.push(current);
        current = '';
      } else {
        current += char;
      }
    }
    cells.push(current);
    return cells;
  };
  const headers = parse(lines[0]);
  const rows = lines.slice(1).map(parse);
  const internalIndex = headers.indexOf('is_internal');
  return {
    headers,
    rows:
      internalIndex >= 0
        ? rows.filter((row) => String(row[internalIndex]).toLowerCase() !== 'true')
        : rows,
  };
}

export function DatasetDetail() {
  const { datasetId } = useParams();
  const meta = datasetId ? curriculum.datasets[datasetId] : undefined;
  const copy = datasetId ? DATASET_COPY[datasetId] : undefined;
  const [previewTable, setPreviewTable] = useState<string | null>(null);
  const [preview, setPreview] = useState<{ headers: string[]; rows: string[][] } | null>(null);
  const [previewError, setPreviewError] = useState(false);

  useEffect(() => {
    if (!meta) return;
    const first = Object.keys(meta.tables)[0] ?? null;
    setPreviewTable(first);
    setPreview(null);
    setPreviewError(false);
  }, [meta?.id]);

  useEffect(() => {
    if (!meta || !previewTable) return;
    let cancelled = false;
    setPreview(null);
    setPreviewError(false);
    fetch(`/data/${meta.id}/${previewTable}.csv`)
      .then((response) => {
        if (!response.ok) throw new Error('Preview failed');
        return response.text();
      })
      .then((text) => {
        if (!cancelled) setPreview(parsePreview(text));
      })
      .catch(() => {
        if (!cancelled) setPreviewError(true);
      });
    return () => {
      cancelled = true;
    };
  }, [meta?.id, previewTable]);

  if (!meta || !datasetId) return <NotFound />;
  const problems = getDatasetProblems(datasetId);
  const tables = Object.entries(meta.tables);

  return (
    <div className="dataset-page">
      <div className="lesson-crumb">
        <Link to="/case-files" className="text-btn"><ArrowLeft size={14} /> Case files</Link>
        <span className="mono">/</span>
        <span className="mono">{copy?.tagline}</span>
      </div>

      <header className="dataset-head">
        <div>
          <div className="kicker">Case file · {tables.length} tables</div>
          <h1>{meta.title}</h1>
          <p>{copy?.description ?? meta.description}</p>
        </div>
        <div className="dataset-head__meta">
          <span><Database size={14} /> {tables.reduce((sum, [, table]) => sum + table.rows, 0).toLocaleString()} rows</span>
          <span><Table size={14} /> {problems.length} briefs</span>
        </div>
      </header>

      <div className="dataset-layout">
        <section className="dataset-tables">
          <div className="kicker">Tables and grain</div>
          {tables.map(([name, table]) => {
            const tableCopy = copy?.tables[name];
            return (
              <details key={name} className="dataset-table" open={name === previewTable}>
                <summary>
                  <span className="mono">{name}</span>
                  <span className="dataset-table__rows">{table.rows.toLocaleString()} rows</span>
                  <span className="dataset-table__grain">{tableCopy?.grain}</span>
                </summary>
                <div className="dataset-table__body">
                  <p>{tableCopy?.description}</p>
                  <div className="dataset-columns">
                    {table.columns.map((column) => (
                      <div key={column}>
                        <code>{column}</code>
                        {tableCopy?.columns?.[column] && <span>{tableCopy.columns[column]}</span>}
                      </div>
                    ))}
                  </div>
                  <button
                    type="button"
                    className="text-btn"
                    onClick={() => setPreviewTable(name)}
                  >
                    Preview rows <ArrowRight size={14} />
                  </button>
                </div>
              </details>
            );
          })}
        </section>

        <aside className="dataset-preview">
          <div className="dataset-preview__head">
            <div>
              <div className="kicker">Preview</div>
              <h2 className="mono">{previewTable}</h2>
            </div>
            <span className="mono">first rows</span>
          </div>
          {previewError && <p className="rail-note">The preview could not load. The table still works in the workroom.</p>}
          {!previewError && !preview && <div className="preview-loading">Loading preview…</div>}
          {preview && (
            <div className="preview-table-wrap">
              <table className="preview-table">
                <thead>
                  <tr>
                    {preview.headers.map((header) => <th key={header}>{header}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {preview.rows.map((row, rowIndex) => (
                    <tr key={rowIndex}>
                      {row.map((cell, cellIndex) => <td key={cellIndex}>{cell || '—'}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <p className="dataset-preview__note">
            Preview only. Query the full table in the workroom.
          </p>
        </aside>
      </div>

      <section className="dataset-problems">
        <div className="kicker">Briefs on this case</div>
        <div className="dataset-problems__list">
          {problems.map((problem) => (
            <Link key={problem.id} to={`/problem/${problem.slug}`} className="dataset-problem">
              <span className="mono">{formatProblemNumber(problem)}</span>
              <div>
                <strong>{problem.title}</strong>
                <span>{DIFFICULTY_LABEL[problem.difficulty]} · {problem.estimatedMinutes} min</span>
              </div>
              <ArrowRight size={15} />
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
