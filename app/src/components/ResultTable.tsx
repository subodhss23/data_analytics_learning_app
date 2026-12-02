import { useMemo, useState } from 'react';
import { formatCell } from '../lib/format';
import { toNumber } from '../lib/chart';
import { Download } from './Icons';

type SortState = { column: string; direction: 'asc' | 'desc' } | null;

export function ResultTable({
  columns,
  rows,
  emptyLabel = 'Run your query to see the result.',
  maxRows = 80,
}: {
  columns: string[];
  rows: Record<string, unknown>[];
  emptyLabel?: string;
  maxRows?: number;
}) {
  const [sort, setSort] = useState<SortState>(null);
  const [showAll, setShowAll] = useState(false);

  const sorted = useMemo(() => {
    if (!sort) return rows;
    const copy = [...rows];
    const numeric = copy.every(
      (row) => row[sort.column] === null || toNumber(row[sort.column]) !== null,
    );
    copy.sort((a, b) => {
      const left = a[sort.column];
      const right = b[sort.column];
      let comparison = 0;
      if (numeric) {
        comparison = (toNumber(left) ?? 0) - (toNumber(right) ?? 0);
      } else {
        comparison = String(left ?? '').localeCompare(String(right ?? ''), undefined, {
          numeric: true,
        });
      }
      return sort.direction === 'asc' ? comparison : -comparison;
    });
    return copy;
  }, [rows, sort]);

  const visible = showAll ? sorted : sorted.slice(0, maxRows);
  const hidden = sorted.length - visible.length;

  const toggleSort = (column: string) => {
    setSort((current) => {
      if (!current || current.column !== column) return { column, direction: 'asc' };
      if (current.direction === 'asc') return { column, direction: 'desc' };
      return null;
    });
  };

  const exportCsv = () => {
    const escape = (value: unknown) => {
      const text = value === null || value === undefined ? '' : String(value);
      return `"${text.replace(/"/g, '""')}"`;
    };
    const csv = [
      columns.map(escape).join(','),
      ...rows.map((row) => columns.map((column) => escape(row[column])).join(',')),
    ].join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'query-and-frame-result.csv';
    anchor.click();
    URL.revokeObjectURL(url);
  };

  if (columns.length === 0) {
    return <div className="result-empty">{emptyLabel}</div>;
  }

  return (
    <div className="result-table-wrap">
      <div className="result-table__meta">
        <span className="mono">
          {rows.length.toLocaleString()} rows · {columns.length} columns
        </span>
        <button type="button" className="text-btn" onClick={exportCsv}>
          <Download size={14} /> Export CSV
        </button>
      </div>
      <div className="result-table__scroll">
        <table className="result-table">
          <thead>
            <tr>
              <th className="result-table__index" aria-label="Row number">#</th>
              {columns.map((column) => (
                <th key={column} scope="col">
                  <button
                    type="button"
                    className="result-table__sort"
                    onClick={() => toggleSort(column)}
                    aria-label={`Sort by ${column}`}
                  >
                    {column}
                    <span className="result-table__arrow" aria-hidden="true">
                      {sort?.column === column ? (sort.direction === 'asc' ? '↑' : '↓') : '↕'}
                    </span>
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {visible.map((row, index) => (
              <tr key={index}>
                <td className="result-table__index">{index + 1}</td>
                {columns.map((column) => (
                  <td key={column} className={toNumber(row[column]) !== null ? 'is-numeric' : ''}>
                    {formatCell(column, row[column])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {hidden > 0 && (
        <div className="result-table__more">
          <span>Showing {visible.length.toLocaleString()} of {sorted.length.toLocaleString()} rows.</span>
          <button type="button" className="text-btn" onClick={() => setShowAll(true)}>
            Show all rows
          </button>
        </div>
      )}
    </div>
  );
}
