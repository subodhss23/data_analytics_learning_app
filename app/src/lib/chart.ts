import type { ChartSpec } from './types';

export function toNumber(value: unknown): number | null {
  if (typeof value === 'number') return Number.isFinite(value) ? value : null;
  if (typeof value === 'string') {
    const cleaned = value.replace(/[$,%]/g, '').trim();
    if (cleaned === '') return null;
    const parsed = Number(cleaned);
    return Number.isNaN(parsed) ? null : parsed;
  }
  return null;
}

export function isDateValue(value: unknown): boolean {
  if (typeof value !== 'string') return false;
  if (!/^\d{4}-\d{2}-\d{2}/.test(value)) return false;
  return !Number.isNaN(Date.parse(value));
}

export function isNumericColumn(rows: Record<string, unknown>[], column: string): boolean {
  let seen = false;
  for (const row of rows) {
    const value = row[column];
    if (value === null || value === undefined || value === '') continue;
    seen = true;
    if (toNumber(value) === null) return false;
  }
  return seen;
}

export function isDateColumn(rows: Record<string, unknown>[], column: string): boolean {
  let seen = false;
  for (const row of rows) {
    const value = row[column];
    if (value === null || value === undefined || value === '') continue;
    seen = true;
    if (!isDateValue(value)) return false;
  }
  return seen;
}

export function uniqueCount(rows: Record<string, unknown>[], column: string): number {
  return new Set(rows.map((row) => String(row[column]))).size;
}

export function suggestChart(columns: string[], rows: Record<string, unknown>[]): ChartSpec | null {
  if (rows.length === 0 || columns.length === 0) return null;
  const numeric = columns.filter((column) => isNumericColumn(rows, column));
  const dates = columns.filter((column) => isDateColumn(rows, column));
  const categories = columns.filter(
    (column) =>
      !numeric.includes(column) &&
      uniqueCount(rows, column) <= 40 &&
      !isDateColumn(rows, column),
  );

  if (dates.length > 0 && numeric.length > 0) {
    return { type: 'line', x: dates[0], y: numeric[0] };
  }
  if (categories.length > 0 && numeric.length > 0) {
    return { type: 'bar', x: categories[0], y: numeric[0] };
  }
  if (numeric.length >= 2) {
    return { type: 'scatter', x: numeric[0], y: numeric[1] };
  }
  return null;
}

export function chartableColumns(columns: string[], rows: Record<string, unknown>[]) {
  return {
    numeric: columns.filter((column) => isNumericColumn(rows, column)),
    dates: columns.filter((column) => isDateColumn(rows, column)),
    categories: columns.filter(
      (column) =>
        !isNumericColumn(rows, column) &&
        !isDateColumn(rows, column) &&
        uniqueCount(rows, column) <= 40,
    ),
  };
}
