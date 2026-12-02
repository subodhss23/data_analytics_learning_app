import type { DatasetMeta, EngineStatus, QueryResult } from '../types';

let worker: Worker | null = null;
let readyPromise: Promise<void> | null = null;
let loadedDatasetId: string | null = null;
let sequence = 0;
let statusListener: ((status: EngineStatus, message?: string) => void) | null = null;

interface Pending {
  resolve: (value: any) => void;
  reject: (reason?: unknown) => void;
  timer: number;
}

const pending = new Map<number, Pending>();

function setStatus(status: EngineStatus, message?: string) {
  statusListener?.(status, message);
}

function reset() {
  try {
    worker?.terminate();
  } catch {
    // Ignore.
  }
  worker = null;
  readyPromise = null;
  loadedDatasetId = null;
  pending.forEach((entry) => {
    window.clearTimeout(entry.timer);
    entry.reject(new Error('The pandas engine was reset.'));
  });
  pending.clear();
}

function ensureWorker() {
  if (worker) return worker;
  worker = new Worker('/pyodide/pyodide-worker.mjs', { type: 'module' });
  worker.onmessage = (event: MessageEvent) => {
    const message = event.data;
    if (!message) return;
    if (message.type === 'status') {
      const status = message.status as EngineStatus;
      setStatus(status, status === 'loading' ? 'Loading pandas in your browser…' : undefined);
      return;
    }
    const entry = pending.get(message.id);
    if (!entry) return;
    pending.delete(message.id);
    window.clearTimeout(entry.timer);
    if (message.type === 'error') {
      const error = new Error(message.message || 'Python execution failed.');
      (error as Error & { traceback?: string }).traceback = message.traceback;
      entry.reject(error);
    } else {
      entry.resolve(message);
    }
  };
  worker.onerror = (event) => {
    setStatus('error', event.message || 'The pandas worker crashed.');
    pending.forEach((entry) => {
      window.clearTimeout(entry.timer);
      entry.reject(new Error(event.message || 'The pandas worker crashed.'));
    });
    pending.clear();
    reset();
  };
  return worker;
}

function request<T>(
  type: string,
  payload: Record<string, unknown>,
  timeoutMs: number,
): Promise<T> {
  const current = ensureWorker();
  const id = ++sequence;
  return new Promise<T>((resolve, reject) => {
    const timer = window.setTimeout(() => {
      pending.delete(id);
      reset();
      reject(
        new Error(
          type === 'init'
            ? 'Python took too long to load. Check your connection and try again.'
            : 'Python took too long to run. Try a smaller result.',
        ),
      );
    }, timeoutMs);
    pending.set(id, { resolve, reject, timer });
    current.postMessage({ id, type, ...payload });
  });
}

async function ensureReady(onStatus: (status: EngineStatus, message?: string) => void) {
  statusListener = onStatus;
  if (readyPromise) return readyPromise;
  readyPromise = (async () => {
    setStatus('booting', 'Starting Python…');
    await request('init', {}, 120_000);
    setStatus('ready', 'Python and pandas are ready.');
  })();
  try {
    await readyPromise;
  } catch (error) {
    reset();
    throw error;
  }
}

async function loadDataset(
  meta: DatasetMeta,
  onStatus: (status: EngineStatus, message?: string) => void,
) {
  if (loadedDatasetId === meta.id) return;
  onStatus('loading', 'Loading the case file…');
  const files: Record<string, string> = {};
  for (const table of Object.keys(meta.tables)) {
    const response = await fetch(`/data/${meta.id}/${table}.csv`);
    if (!response.ok) throw new Error(`Could not load ${table}.csv`);
    files[`${table}.csv`] = await response.text();
  }
  await request('load', { files }, 30_000);
  loadedDatasetId = meta.id;
  onStatus('ready', 'Case file loaded.');
}

export async function executePandas(
  meta: DatasetMeta,
  code: string,
  onStatus: (status: EngineStatus, message?: string) => void,
): Promise<QueryResult> {
  if (!code.trim()) throw new Error('Write some Python first.');
  await ensureReady(onStatus);
  await loadDataset(meta, onStatus);
  onStatus('running', 'Running pandas…');
  const started = performance.now();
  const result = await request<{
    columns: string[];
    rows: Record<string, unknown>[];
    rowCount: number;
  }>('run', { code }, 30_000);
  const durationMs = Math.round(performance.now() - started);
  onStatus('ready', `Returned ${result.rows.length.toLocaleString()} rows in ${durationMs} ms.`);
  return {
    columns: result.columns,
    rows: result.rows,
    rowCount: result.rowCount,
    durationMs,
  };
}

export function disposePandas() {
  reset();
}
