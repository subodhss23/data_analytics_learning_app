import type { ChartSpec, Problem, ProblemRouteState, Route } from './types';

function escapeHtml(value: unknown): string {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function displayValue(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—';
  if (typeof value === 'number') return value.toLocaleString('en-US', { maximumFractionDigits: 4 });
  return String(value);
}

function numeric(value: unknown): number | null {
  if (typeof value === 'number' && Number.isFinite(value)) return value;
  if (typeof value === 'string' && value.trim() !== '') {
    const parsed = Number(value.replaceAll(',', '').replace('%', ''));
    if (Number.isFinite(parsed)) return parsed;
  }
  return null;
}

function shortLabel(value: unknown, max = 22): string {
  const label = String(value ?? '—');
  return label.length > max ? `${label.slice(0, max - 1)}…` : label;
}

function chartSvg(problem: Problem, spec: ChartSpec | null, state: ProblemRouteState): string {
  const snapshot = state.lastResult;
  if (!snapshot || !spec || snapshot.rows.length === 0) return '';
  const { rows } = snapshot;
  const eyebrow = `${spec.y} by ${spec.x}`;
  const title = `${problem.title} · ${eyebrow}`;

  if (spec.type === 'bar') {
    const points = rows
      .map((row) => ({ label: shortLabel(row[spec.x]), value: numeric(row[spec.y]) }))
      .filter((point): point is { label: string; value: number } => point.value !== null)
      .sort((a, b) => b.value - a.value)
      .slice(0, 18);
    if (points.length === 0) return '';
    const max = Math.max(...points.map((point) => point.value), 1);
    const width = 760;
    const rowHeight = 28;
    const left = 170;
    const right = 64;
    const top = 38;
    const height = top + points.length * rowHeight + 26;
    const plot = width - left - right;
    return `
      <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(title)}">
        <text x="0" y="18" fill="#6b655c" font-family="monospace" font-size="10">${escapeHtml(title)}</text>
        ${points
          .map((point, index) => {
            const y = top + index * rowHeight;
            const barWidth = Math.max(2, (point.value / max) * plot);
            return `
              <text x="${left - 10}" y="${y + 11}" text-anchor="end" fill="#141311" font-family="sans-serif" font-size="11">${escapeHtml(point.label)}</text>
              <rect x="${left}" y="${y}" width="${barWidth}" height="14" fill="${index === 0 ? '#c13d25' : '#1e3b32'}" />
              <text x="${left + barWidth + 8}" y="${y + 11}" fill="#4c4842" font-family="monospace" font-size="10">${escapeHtml(displayValue(point.value))}</text>
            `;
          })
          .join('')}
        <line x1="${left}" y1="${height - 22}" x2="${width - right}" y2="${height - 22}" stroke="#d2c8b8" />
      </svg>`;
  }

  if (spec.type === 'line') {
    const points = rows
      .map((row, index) => ({
        label: String(row[spec.x] ?? index),
        value: numeric(row[spec.y]),
      }))
      .filter((point): point is { label: string; value: number } => point.value !== null);
    if (points.length < 2) return '';
    const width = 760;
    const height = 300;
    const left = 54;
    const right = 24;
    const top = 38;
    const bottom = 44;
    const values = points.map((point) => point.value);
    const min = Math.min(...values, 0);
    const max = Math.max(...values, 1);
    const span = max - min || 1;
    const x = (index: number) => left + (index / (points.length - 1)) * (width - left - right);
    const y = (value: number) => top + (1 - (value - min) / span) * (height - top - bottom);
    const coords = points.map((point, index) => `${x(index)},${y(point.value)}`).join(' ');
    const tickIndexes = [...new Set([0, Math.floor((points.length - 1) / 2), points.length - 1])];
    return `
      <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(title)}">
        <text x="0" y="18" fill="#6b655c" font-family="monospace" font-size="10">${escapeHtml(title)}</text>
        <line x1="${left}" y1="${height - bottom}" x2="${width - right}" y2="${height - bottom}" stroke="#d2c8b8" />
        <line x1="${left}" y1="${top}" x2="${left}" y2="${height - bottom}" stroke="#d2c8b8" />
        <polyline points="${coords}" fill="none" stroke="#1e3b32" stroke-width="2.5" />
        ${points
          .map((point, index) => `<circle cx="${x(index)}" cy="${y(point.value)}" r="3" fill="#c13d25" />`)
          .join('')}
        ${tickIndexes
          .map(
            (index) =>
              `<text x="${x(index)}" y="${height - 18}" text-anchor="middle" fill="#6b655c" font-family="monospace" font-size="9">${escapeHtml(shortLabel(points[index].label, 14))}</text>`,
          )
          .join('')}
        <text x="${left}" y="${top - 8}" fill="#6b655c" font-family="monospace" font-size="9">${escapeHtml(displayValue(max))}</text>
        <text x="${left}" y="${height - bottom + 12}" fill="#6b655c" font-family="monospace" font-size="9">${escapeHtml(displayValue(min))}</text>
      </svg>`;
  }

  const points = rows
    .map((row) => ({ x: numeric(row[spec.x]), y: numeric(row[spec.y]) }))
    .filter((point): point is { x: number; y: number } => point.x !== null && point.y !== null);
  if (points.length === 0) return '';
  const width = 760;
  const height = 300;
  const left = 54;
  const right = 24;
  const top = 38;
  const bottom = 44;
  const xMin = Math.min(...points.map((point) => point.x));
  const xMax = Math.max(...points.map((point) => point.x));
  const yMin = Math.min(...points.map((point) => point.y));
  const yMax = Math.max(...points.map((point) => point.y));
  const px = (value: number) => left + ((value - xMin) / (xMax - xMin || 1)) * (width - left - right);
  const py = (value: number) => top + (1 - (value - yMin) / (yMax - yMin || 1)) * (height - top - bottom);
  return `
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(title)}">
      <text x="0" y="18" fill="#6b655c" font-family="monospace" font-size="10">${escapeHtml(title)}</text>
      <line x1="${left}" y1="${height - bottom}" x2="${width - right}" y2="${height - bottom}" stroke="#d2c8b8" />
      <line x1="${left}" y1="${top}" x2="${left}" y2="${height - bottom}" stroke="#d2c8b8" />
      ${points.map((point) => `<circle cx="${px(point.x)}" cy="${py(point.y)}" r="4" fill="#1e3b32" opacity="0.78" />`).join('')}
      <text x="${left}" y="${top - 8}" fill="#6b655c" font-family="monospace" font-size="9">${escapeHtml(displayValue(yMax))}</text>
      <text x="${left}" y="${height - bottom + 12}" fill="#6b655c" font-family="monospace" font-size="9">${escapeHtml(displayValue(yMin))}</text>
    </svg>`;
}

function stripMarkdown(value: string): string {
  return value
    .replace(/```[\s\S]*?```/g, '')
    .replace(/[#*_`>]/g, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

export function buildArtifactHtml(
  problem: Problem,
  route: Route,
  state: ProblemRouteState,
): string {
  const snapshot = state.lastResult;
  const chart = chartSvg(problem, state.chart, state);
  const routeLabel = route === 'sql' ? 'SQL' : 'pandas';
  const captured = snapshot
    ? new Date(snapshot.capturedAt).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
      })
    : 'Result snapshot unavailable';
  const table = snapshot
    ? `<table>
        <thead><tr>${snapshot.columns.map((column) => `<th>${escapeHtml(column)}</th>`).join('')}</tr></thead>
        <tbody>${snapshot.rows
          .slice(0, 80)
          .map(
            (row) =>
              `<tr>${snapshot.columns.map((column) => `<td>${escapeHtml(displayValue(row[column]))}</td>`).join('')}</tr>`,
          )
          .join('')}</tbody>
      </table>
      ${
        snapshot.truncated
          ? `<p class="note">Showing the first ${snapshot.rows.length} of ${snapshot.rowCount.toLocaleString()} rows. The result table in the app has the rest.</p>`
          : ''
      }`
    : `<p class="note">The result table was not saved for this artifact. Open the workroom and re-run the code.</p>`;

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>${escapeHtml(problem.title)} · Query &amp; Frame</title>
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #f3efe6; color: #141311; font-family: "Helvetica Neue", Arial, sans-serif; line-height: 1.6; }
  main { max-width: 820px; margin: 0 auto; padding: 56px 28px 72px; }
  .brand { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; border-bottom: 1px solid #d2c8b8; padding-bottom: 12px; }
  .brand strong { font-family: Georgia, serif; font-size: 17px; letter-spacing: -0.02em; }
  .brand span, .eyebrow, .meta, .note { font-family: "SFMono-Regular", Consolas, monospace; font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; color: #6b655c; }
  h1 { font-family: Georgia, serif; font-size: clamp(36px, 7vw, 64px); font-weight: 400; line-height: 0.98; letter-spacing: -0.03em; margin: 36px 0 14px; }
  h2 { font-family: Georgia, serif; font-size: 26px; font-weight: 400; margin: 36px 0 10px; }
  .lede { max-width: 62ch; color: #4c4842; font-size: 16px; }
  .meta { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 18px; }
  .meta span { padding: 5px 7px; border: 1px solid #d2c8b8; }
  .question { margin: 28px 0; padding: 18px 20px; border-left: 3px solid #c13d25; background: #eae4d7; font-family: Georgia, serif; font-size: 22px; line-height: 1.35; }
  pre { overflow: auto; padding: 18px; background: #171614; color: #ede7da; font-family: "SFMono-Regular", Consolas, monospace; font-size: 12px; line-height: 1.6; border-radius: 2px; }
  table { width: 100%; border-collapse: collapse; margin-top: 12px; font-family: "SFMono-Regular", Consolas, monospace; font-size: 11px; }
  th, td { padding: 8px 10px; border-bottom: 1px solid #d2c8b8; text-align: left; }
  th { background: #eae4d7; font-weight: 600; }
  td:not(:first-child) { text-align: right; }
  .chart { margin: 18px 0; padding: 12px; border: 1px solid #d2c8b8; background: #fbf8f1; }
  .chart svg { display: block; width: 100%; height: auto; }
  .readout { margin-top: 18px; padding: 18px 20px; border-left: 3px solid #1e3b32; background: #eae4d7; font-size: 15px; }
  .verified { display: inline-flex; align-items: center; gap: 6px; color: #1e3b32; font-family: "SFMono-Regular", Consolas, monospace; font-size: 10px; text-transform: uppercase; letter-spacing: 0.08em; }
  footer { margin-top: 48px; padding-top: 14px; border-top: 1px solid #d2c8b8; color: #6b655c; font-size: 11px; }
  @media print { body { background: #fff; } main { max-width: none; padding: 0; } .chart { break-inside: avoid; } }
</style>
</head>
<body>
<main>
  <header class="brand">
    <strong>Query &amp; Frame</strong>
    <span>Portfolio artifact · ${escapeHtml(routeLabel)}</span>
  </header>
  <p class="eyebrow">${escapeHtml(problem.skills.join(' · '))}</p>
  <h1>${escapeHtml(problem.title)}</h1>
  <p class="lede">${escapeHtml(stripMarkdown(problem.questionMd))}</p>
  <div class="meta">
    <span>${escapeHtml(routeLabel)} route</span>
    <span>${escapeHtml(problem.estimatedMinutes)} min brief</span>
    <span>${escapeHtml(captured)}</span>
    ${state.status === 'solved' || state.status === 'solved_with_support' ? '<span class="verified">✓ Verified result</span>' : ''}
  </div>
  <div class="question">${escapeHtml(stripMarkdown(problem.deliverableMd))}</div>

  <h2>The code</h2>
  <pre><code>${escapeHtml(state.code || 'No code saved.')}</code></pre>

  <h2>The result</h2>
  ${table}
  ${chart ? `<div class="chart">${chart}</div>` : ''}

  <h2>The readout</h2>
  <div class="readout">${escapeHtml(state.readout || 'No readout saved.').replaceAll('\n', '<br />')}</div>

  <footer>
    Generated from Query &amp; Frame · Two tools. One analysis mind. This artifact contains synthetic data.
  </footer>
</main>
</body>
</html>`;
}

export function downloadArtifact(
  problem: Problem,
  route: Route,
  state: ProblemRouteState,
): void {
  const html = buildArtifactHtml(problem, route, state);
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = `query-and-frame-${problem.slug}-${route}.html`;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
