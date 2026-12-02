import type { CheckResult, ExpectedResult, GradeReport } from './types';

function isBlank(value: unknown): boolean {
  return value === null || value === undefined || value === '';
}

function canonicalColumn(columns: string[], expected: string): string | undefined {
  const target = expected.trim().toLowerCase();
  return columns.find((column) => column.trim().toLowerCase() === target);
}

function normalizeValue(value: unknown): unknown {
  if (isBlank(value)) return null;
  if (value instanceof Date) {
    return value.toISOString().slice(0, 10);
  }
  if (typeof value === 'number') {
    return Number.isFinite(value) ? value : null;
  }
  if (typeof value === 'bigint') return Number(value);
  if (typeof value === 'boolean') return value;
  if (typeof value === 'string') {
    const trimmed = value.trim();
    if (trimmed === '') return null;
    const numeric = Number(trimmed);
    if (!Number.isNaN(numeric) && /^-?\d+(\.\d+)?$/.test(trimmed)) return numeric;
    return trimmed;
  }
  return value;
}

function rowKey(row: unknown[]): string {
  return row.map((value) => (value === null ? '\u0000' : String(value))).join('\u0001');
}

function valuesEqual(expected: unknown, actual: unknown, tolerance: number): boolean {
  if (expected === null && actual === null) return true;
  if (expected === null || actual === null) return false;
  if (typeof expected === 'number' && typeof actual === 'number') {
    return Math.abs(expected - actual) <= tolerance;
  }
  return String(expected) === String(actual);
}

export function gradeResult(expected: ExpectedResult, actualRows: Record<string, unknown>[]): GradeReport {
  const actualColumns = actualRows.length > 0 ? Object.keys(actualRows[0]) : [];
  const columnChecks: CheckResult[] = [];
  const mapping: Record<string, string> = {};
  let columnsPass = true;

  for (const column of expected.columns) {
    const found = canonicalColumn(actualColumns, column);
    if (!found) {
      columnsPass = false;
      columnChecks.push({
        id: 'columns',
        label: 'Returns the required columns',
        passed: false,
        message: `Column \`${column}\` is missing from the result.`,
        required: true,
      });
      break;
    }
    mapping[column] = found;
  }

  if (columnsPass) {
    columnChecks.push({
      id: 'columns',
      label: 'Returns the required columns',
      passed: true,
      message: 'All required columns are present.',
      required: true,
    });
  }

  const alignedRows = columnsPass
    ? actualRows.map((row) => expected.columns.map((column) => normalizeValue(row[mapping[column]])))
    : [];

  const actualRowCount = actualRows.length;
  const rowCountPass = actualRowCount === expected.rows.length;
  const rowCountCheck: CheckResult = {
    id: 'row_count',
    label: 'Returns the expected number of rows',
    passed: rowCountPass,
    message: rowCountPass
      ? `Returned ${actualRowCount.toLocaleString()} rows.`
      : `Your result has ${actualRowCount.toLocaleString()} rows; expected ${expected.rows.length.toLocaleString()}.`,
    required: true,
  };

  let orderPass = true;
  let orderMessage = 'Rows are in the expected order.';
  if (expected.ordered && columnsPass && rowCountPass) {
    for (let index = 0; index < expected.rows.length; index += 1) {
      if (rowKey(expected.rows[index]) !== rowKey(alignedRows[index])) {
        orderPass = false;
        orderMessage = `The rows are right, but the order is off near row ${index + 1}.`;
        break;
      }
    }
  }

  let valuesPass = columnsPass && rowCountPass;
  let valueMessage = 'Values match the expected result.';
  if (valuesPass) {
    if (!expected.ordered) {
      alignedRows.sort((a, b) => rowKey(a).localeCompare(rowKey(b)));
    }
    const expectedSorted = expected.ordered
      ? expected.rows
      : [...expected.rows].sort((a, b) => rowKey(a).localeCompare(rowKey(b)));

    outer: for (let rowIndex = 0; rowIndex < expectedSorted.length; rowIndex += 1) {
      for (let columnIndex = 0; columnIndex < expected.columns.length; columnIndex += 1) {
        const expectedValue = normalizeValue(expectedSorted[rowIndex][columnIndex]);
        const actualValue = alignedRows[rowIndex]?.[columnIndex] ?? null;
        if (!valuesEqual(expectedValue, actualValue, expected.numericTolerance)) {
          valuesPass = false;
          valueMessage = `Row ${rowIndex + 1}, column \`${expected.columns[columnIndex]}\` is off.`;
          break outer;
        }
      }
    }
  } else {
    valueMessage = 'Fix the columns and row count first, then compare values.';
  }

  const checks: CheckResult[] = [
    ...columnChecks,
    rowCountCheck,
    {
      id: 'values',
      label: 'Values match the expected result',
      passed: valuesPass,
      message: valueMessage,
      required: true,
    },
  ];

  if (expected.ordered) {
    checks.push({
      id: 'order',
      label: 'Rows are in the expected order',
      passed: orderPass,
      message: orderMessage,
      required: true,
    });
  }

  return {
    passed: checks.every((check) => !check.required || check.passed),
    checks,
    normalizedRows: actualRows,
    rowCount: actualRowCount,
  };
}
