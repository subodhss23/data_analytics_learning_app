import type * as DuckDB from '@duckdb/duckdb-wasm';
import type { DatasetMeta, EngineStatus, QueryResult } from '../types';

let duckdbModule: typeof import('@duckdb/duckdb-wasm') | null = null;

async function getDuckDB() {
  if (!duckdbModule) duckdbModule = await import('@duckdb/duckdb-wasm');
  return duckdbModule;
}

const BUNDLES: DuckDB.DuckDBBundles = {
  mvp: {
    mainModule: '/duckdb/duckdb-mvp.wasm',
    mainWorker: '/duckdb/duckdb-browser-mvp.worker.js',
  },
  eh: {
    mainModule: '/duckdb/duckdb-eh.wasm',
    mainWorker: '/duckdb/duckdb-browser-eh.worker.js',
  },
};

let db: DuckDB.AsyncDuckDB | null = null;
let conn: DuckDB.AsyncDuckDBConnection | null = null;
let worker: Worker | null = null;
let currentDatasetId: string | null = null;
let bootPromise: Promise<void> | null = null;

const FORBIDDEN = /\b(attach|detach|copy|install|load|export|import|create\s+secret|pragma|call)\b/i;

export function assertReadOnlyQuery(sql: string): string {
  const trimmed = sql.trim();
  if (!trimmed) throw new Error('Write a query first.');
  const withoutTrailing = trimmed.replace(/;+\s*$/, '');

  // A leading comment is part of a normal query. Strip comments only for the
  // guard check; send the original query (with comments) to DuckDB.
  const guardText = withoutTrailing
    .replace(/^\s*(?:--[^\n]*\n|\/\*[\s\S]*?\*\/\s*)*/i, '')
    .replace(/--[^\n]*/g, '')
    .replace(/\/\*[\s\S]*?\*\//g, '')
    .trim();

  if (!guardText) throw new Error('Write a query first.');
  if (guardText.includes(';')) {
    throw new Error('Run one statement at a time. Remove the extra semicolons.');
  }
  if (!/^\s*(select|with)\b/i.test(guardText)) {
    throw new Error('This workroom only runs SELECT and WITH queries.');
  }
  if (FORBIDDEN.test(guardText)) {
    throw new Error('That statement is outside the read-only workroom sandbox.');
  }
  return withoutTrailing;
}

function normalizeCell(value: unknown): unknown {
  if (value === null || value === undefined) return null;
  if (typeof value === 'bigint') {
    return value <= BigInt(Number.MAX_SAFE_INTEGER) && value >= BigInt(Number.MIN_SAFE_INTEGER)
      ? Number(value)
      : value.toString();
  }
  if (value instanceof Date) {
    const iso = value.toISOString();
    return iso.endsWith('T00:00:00.000Z') ? iso.slice(0, 10) : iso.replace('T', ' ').slice(0, 19);
  }
  if (typeof value === 'object') {
    const maybe = value as { toJSON?: () => unknown };
    if (typeof maybe.toJSON === 'function') {
      return normalizeCell(maybe.toJSON());
    }
  }
  return value;
}

async function boot(onStatus: (status: EngineStatus, message?: string) => void) {
  if (db && conn) return;
  if (bootPromise) return bootPromise;
  bootPromise = (async () => {
    onStatus('booting', 'Booting the query engine…');
    const duckdb = await getDuckDB();
    const bundle = await duckdb.selectBundle(BUNDLES);
    if (!bundle.mainWorker) throw new Error('No DuckDB worker bundle was selected.');
    worker = new Worker(bundle.mainWorker);
    db = new duckdb.AsyncDuckDB(new duckdb.ConsoleLogger(), worker);
    await db.instantiate(bundle.mainModule, bundle.pthreadWorker);
    conn = await db.connect();
    onStatus('ready', 'Query engine ready.');
  })();
  try {
    await bootPromise;
  } catch (error) {
    reset();
    throw error;
  } finally {
    bootPromise = null;
  }
}

async function loadDataset(meta: DatasetMeta, onStatus: (status: EngineStatus, message?: string) => void) {
  if (!db || !conn) throw new Error('Query engine is not ready.');
  if (currentDatasetId === meta.id) return;
  onStatus('loading', 'Loading the case file…');
  const tables = Object.keys(meta.tables);
  for (const table of tables) {
    const response = await fetch(`/data/${meta.id}/${table}.csv`);
    if (!response.ok) throw new Error(`Could not load ${table}.csv`);
    const csv = await response.text();
    const filename = `${table}.csv`;
    await db.registerFileText(filename, csv);
    await conn.query(
      `CREATE OR REPLACE TABLE "${table}" AS SELECT * FROM read_csv_auto('${filename}', header = true, auto_detect = true)`,
    );
  }
  currentDatasetId = meta.id;
  onStatus('ready', 'Case file loaded.');
}

function reset() {
  try {
    conn?.close();
  } catch {
    // Ignore.
  }
  try {
    db?.terminate();
  } catch {
    // Ignore.
  }
  try {
    worker?.terminate();
  } catch {
    // Ignore.
  }
  db = null;
  conn = null;
  worker = null;
  currentDatasetId = null;
  bootPromise = null;
}

async function withTimeout<T>(promise: Promise<T>, timeoutMs: number): Promise<T> {
  let timer = 0;
  const timeout = new Promise<never>((_, reject) => {
    timer = window.setTimeout(() => {
      reset();
      reject(new Error('The query took too long. Try a smaller result or a simpler query.'));
    }, timeoutMs);
  });
  try {
    return await Promise.race([promise, timeout]);
  } finally {
    window.clearTimeout(timer);
  }
}

export async function executeSQL(
  meta: DatasetMeta,
  sql: string,
  onStatus: (status: EngineStatus, message?: string) => void,
): Promise<QueryResult> {
  const cleaned = assertReadOnlyQuery(sql);
  await boot(onStatus);
  await loadDataset(meta, onStatus);
  if (!conn) throw new Error('Query engine is not ready.');
  onStatus('running', 'Running query…');
  const started = performance.now();
  const result = await withTimeout(conn.query(cleaned), 20_000);
  const columns = result.schema.fields.map((field: { name: string }) => field.name);
  const rows = result.toArray().map((row: unknown) => {
    const raw =
      typeof (row as { toJSON?: () => Record<string, unknown> }).toJSON === 'function'
        ? (row as unknown as { toJSON: () => Record<string, unknown> }).toJSON()
        : (row as unknown as Record<string, unknown>);
    const output: Record<string, unknown> = {};
    for (const column of columns) {
      output[column] = normalizeCell(raw[column]);
    }
    return output;
  });
  const durationMs = Math.round(performance.now() - started);
  onStatus('ready', `Returned ${rows.length.toLocaleString()} rows in ${durationMs} ms.`);
  return {
    columns,
    rows,
    rowCount: result.numRows,
    durationMs,
  };
}

export function disposeSQL() {
  reset();
}
