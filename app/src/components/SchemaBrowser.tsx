import { useState } from 'react';
import { curriculum } from '../lib/content';
import { DATASET_COPY } from '../lib/datasets';
import type { DatasetMeta } from '../lib/types';
import { ChevronDown, Database, Table } from './Icons';

export function SchemaBrowser({
  datasetId,
  tablesUsed = [],
}: {
  datasetId: string;
  tablesUsed?: string[];
}) {
  const meta = curriculum.datasets[datasetId] as DatasetMeta | undefined;
  const copy = DATASET_COPY[datasetId];
  const [open, setOpen] = useState<Record<string, boolean>>(() => {
    const initial: Record<string, boolean> = {};
    if (typeof window !== 'undefined' && window.innerWidth < 720) return initial;
    const first = tablesUsed[0] ?? Object.keys(meta?.tables ?? {})[0];
    if (first) initial[first] = true;
    return initial;
  });

  if (!meta) return null;
  const tables = Object.entries(meta.tables);

  return (
    <section className="schema" aria-label="Dataset schema">
      <div className="schema__head">
        <div>
          <div className="kicker">Case file</div>
          <h3 className="schema__title">{meta.title}</h3>
        </div>
        <span className="schema__count">
          <Database size={14} /> {tables.length} tables
        </span>
      </div>
      <p className="schema__description">{copy?.description ?? meta.description}</p>
      <div className="schema__tables">
        {tables.map(([name, table]) => {
          const isOpen = Boolean(open[name]);
          const copyTable = copy?.tables[name];
          const used = tablesUsed.includes(name);
          return (
            <div key={name} className={`schema-table ${used ? 'is-used' : ''}`}>
              <button
                type="button"
                className="schema-table__trigger"
                onClick={() => setOpen((current) => ({ ...current, [name]: !current[name] }))}
                aria-expanded={isOpen}
              >
                <span className="schema-table__icon"><Table size={15} /></span>
                <span className="schema-table__name mono">{name}</span>
                {used && <span className="schema-table__used">used here</span>}
                <span className="schema-table__rows mono">{table.rows.toLocaleString()} rows</span>
                <ChevronDown
                  size={15}
                  className={`schema-table__chevron ${isOpen ? 'is-open' : ''}`}
                />
              </button>
              {isOpen && (
                <div className="schema-table__body">
                  <div className="schema-table__meta">
                    <span className="kicker">Grain</span>
                    <p>{copyTable?.grain ?? 'One row per record'}</p>
                  </div>
                  {copyTable?.description && <p>{copyTable.description}</p>}
                  <div className="schema-table__columns">
                    {table.columns.map((column) => (
                      <div key={column} className="schema-column">
                        <span className="schema-column__name mono">{column}</span>
                        {copyTable?.columns?.[column] && (
                          <span className="schema-column__note">{copyTable.columns[column]}</span>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
