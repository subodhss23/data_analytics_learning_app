import { useMemo, type ReactNode } from 'react';
import { chartableColumns, isDateValue, suggestChart, toNumber } from '../lib/chart';
import { compactNumber, formatShortDate, truncate } from '../lib/format';
import type { ChartSpec } from '../lib/types';
import { ChartBar, ChartLine, Scatter } from './Icons';

const WIDTH = 760;
const HEIGHT = 360;
const MARGIN = { top: 24, right: 24, bottom: 58, left: 64 };
const PLOT_W = WIDTH - MARGIN.left - MARGIN.right;
const PLOT_H = HEIGHT - MARGIN.top - MARGIN.bottom;

function axisLabel(value: number, column: string): string {
  if (column.toLowerCase().includes('rate') || column.toLowerCase().includes('share')) {
    return `${(value * 100).toFixed(0)}%`;
  }
  return compactNumber(value);
}

function ticks(min: number, max: number, count = 4): number[] {
  if (min === max) return [min];
  const step = (max - min) / count;
  return Array.from({ length: count + 1 }, (_, index) => min + step * index);
}

export function ChartView({
  columns,
  rows,
  spec,
  onChange,
  title,
}: {
  columns: string[];
  rows: Record<string, unknown>[];
  spec: ChartSpec | null;
  onChange?: (spec: ChartSpec) => void;
  title?: string;
}) {
  const available = useMemo(() => chartableColumns(columns, rows), [columns, rows]);
  const suggested = useMemo(() => suggestChart(columns, rows), [columns, rows]);
  const safeSpec =
    spec && columns.includes(spec.x) && columns.includes(spec.y)
      ? spec
      : suggested;

  const points = useMemo(() => {
    if (!safeSpec) return [];
    return rows
      .map((row) => ({
        x: row[safeSpec.x],
        y: toNumber(row[safeSpec.y]),
      }))
      .filter((point) => point.y !== null) as { x: unknown; y: number }[];
  }, [rows, safeSpec]);

  if (!safeSpec) {
    return (
      <div className="chart-empty">
        <div className="kicker">Chart</div>
        <h3>This result is not chart-shaped yet.</h3>
        <p>Return at least one numeric column. A category or date column makes the chart more useful.</p>
      </div>
    );
  }

  const effectiveSpec = safeSpec;
  const xOptions =
    effectiveSpec.type === 'scatter'
      ? available.numeric
      : [...available.dates, ...available.categories, ...available.numeric];

  const setType = (type: ChartSpec['type']) => {
    const nextX =
      type === 'scatter'
        ? available.numeric[0] ?? effectiveSpec.x
        : available.dates[0] ?? available.categories[0] ?? available.numeric[0] ?? effectiveSpec.x;
    const nextY =
      available.numeric.find((column) => column !== nextX) ??
      available.numeric[0] ??
      effectiveSpec.y;
    onChange?.({ type, x: nextX, y: nextY });
  };

  if (points.length === 0) {
    return (
      <div className="chart-empty">
        <div className="kicker">Chart</div>
        <h3>No numeric values to plot.</h3>
        <p>Choose a numeric column for the y-axis, or check the result table for nulls.</p>
      </div>
    );
  }

  const chartTitle = title ?? `${effectiveSpec.y} by ${effectiveSpec.x}`;
  const yMaxRaw = Math.max(...points.map((point) => point.y), 0);
  const yMinRaw = Math.min(...points.map((point) => point.y), 0);
  const yMin = effectiveSpec.type === 'line' || effectiveSpec.type === 'bar' ? Math.min(0, yMinRaw) : yMinRaw;
  const yMax = effectiveSpec.type === 'line' || effectiveSpec.type === 'bar' ? yMaxRaw : Math.max(0, yMaxRaw);
  const yTicks = ticks(yMin, yMax === yMin ? yMin + 1 : yMax, 4);
  const yScale = (value: number) =>
    MARGIN.top + PLOT_H - ((value - yMin) / (yMax - yMin || 1)) * PLOT_H;

  const renderAxes = (xLabels: { value: number; label: string }[], xTitle: string) => (
    <>
      {yTicks.map((tick) => (
        <g key={`y-${tick}`}>
          <line
            x1={MARGIN.left}
            x2={MARGIN.left + PLOT_W}
            y1={yScale(tick)}
            y2={yScale(tick)}
            className="chart-grid"
          />
          <text x={MARGIN.left - 12} y={yScale(tick) + 4} textAnchor="end" className="chart-axis">
            {axisLabel(tick, effectiveSpec.y)}
          </text>
        </g>
      ))}
      <line
        x1={MARGIN.left}
        x2={MARGIN.left + PLOT_W}
        y1={MARGIN.top + PLOT_H}
        y2={MARGIN.top + PLOT_H}
        className="chart-axis-line"
      />
      {xLabels.map((label, index) => (
        <text
          key={`x-${index}`}
          x={label.value}
          y={HEIGHT - 26}
          textAnchor="middle"
          className="chart-axis"
        >
          {label.label}
        </text>
      ))}
      <text x={MARGIN.left + PLOT_W / 2} y={HEIGHT - 5} textAnchor="middle" className="chart-axis-title">
        {xTitle}
      </text>
    </>
  );

  let body: ReactNode = null;
  let xTitle = effectiveSpec.x;

  if (effectiveSpec.type === 'bar') {
    const barRows = [...points]
      .sort((a, b) => b.y - a.y)
      .slice(0, 18);
    const slot = PLOT_W / Math.max(barRows.length, 1);
    const barWidth = Math.min(42, slot * 0.62);
    const labels = barRows.map((point, index) => ({
      value: MARGIN.left + slot * index + slot / 2,
      label:
        index % (barRows.length > 12 ? 2 : 1) === 0
          ? truncate(String(point.x ?? '—'), 14)
          : '',
    }));
    body = (
      <>
        {renderAxes(labels, xTitle)}
        {barRows.map((point, index) => {
          const x = MARGIN.left + slot * index + (slot - barWidth) / 2;
          const top = yScale(Math.max(point.y, 0));
          const height = Math.abs(yScale(0) - yScale(point.y));
          return (
            <g key={index} className="chart-bar">
              <rect
                x={x}
                y={top}
                width={barWidth}
                height={Math.max(height, 1)}
                rx={1}
                style={{ fill: index === 0 ? 'var(--vermilion)' : 'var(--forest)' }}
              >
                <title>{`${point.x}: ${point.y.toLocaleString()}`}</title>
              </rect>
            </g>
          );
        })}
      </>
    );
  } else if (effectiveSpec.type === 'line') {
    const ordered = [...points].sort((a, b) => {
      if (isDateValue(a.x) && isDateValue(b.x)) {
        return Date.parse(String(a.x)) - Date.parse(String(b.x));
      }
      const an = toNumber(a.x);
      const bn = toNumber(b.x);
      if (an !== null && bn !== null) return an - bn;
      return String(a.x).localeCompare(String(b.x));
    });
    const numericX = ordered.every((point) => toNumber(point.x) !== null);
    const xValues = ordered.map((point, index) => {
      if (isDateValue(point.x)) return Date.parse(String(point.x));
      if (numericX) return toNumber(point.x) ?? 0;
      return index;
    });
    const xMin = Math.min(...xValues);
    const xMax = Math.max(...xValues);
    const xScale = (value: number) =>
      MARGIN.left + ((value - xMin) / (xMax - xMin || 1)) * PLOT_W;
    const path = ordered
      .map((point, index) => {
        const x = xScale(xValues[index]);
        const y = yScale(point.y);
        return `${index === 0 ? 'M' : 'L'} ${x.toFixed(2)} ${y.toFixed(2)}`;
      })
      .join(' ');
    const labelCount = Math.min(6, ordered.length);
    const labels = Array.from({ length: labelCount }, (_, index) => {
      const pointIndex = Math.round((index / Math.max(labelCount - 1, 1)) * (ordered.length - 1));
      const point = ordered[pointIndex];
      return {
        value: xScale(xValues[pointIndex]),
        label: isDateValue(point.x) ? formatShortDate(String(point.x)) : truncate(String(point.x), 12),
      };
    });
    body = (
      <>
        {renderAxes(labels, xTitle)}
        <path d={path} className="chart-line" />
        {ordered.map((point, index) => (
          <circle
            key={index}
            cx={xScale(xValues[index])}
            cy={yScale(point.y)}
            r={2.8}
            className="chart-point"
          >
            <title>{`${point.x}: ${point.y.toLocaleString()}`}</title>
          </circle>
        ))}
      </>
    );
  } else {
    const xValues = points.map((point) => toNumber(point.x) ?? 0);
    const xMin = Math.min(...xValues);
    const xMax = Math.max(...xValues);
    const xScale = (value: number) =>
      MARGIN.left + ((value - xMin) / (xMax - xMin || 1)) * PLOT_W;
    const labels = ticks(xMin, xMax === xMin ? xMin + 1 : xMax, 4).map((tick) => ({
      value: xScale(tick),
      label: compactNumber(tick),
    }));
    body = (
      <>
        {renderAxes(labels, xTitle)}
        {points.map((point, index) => (
          <circle
            key={index}
            cx={xScale(xValues[index])}
            cy={yScale(point.y)}
            r={4}
            className="chart-point chart-point--scatter"
          >
            <title>{`${point.x}, ${point.y}`}</title>
          </circle>
        ))}
      </>
    );
  }

  return (
    <div className="chart">
      <div className="chart__head">
        <div>
          <div className="kicker">Chart studio</div>
          <h3 className="chart__title">{chartTitle}</h3>
        </div>
        <div className="chart__controls">
          <div className="chip-group" role="group" aria-label="Chart type">
            <button
              type="button"
              className={`chip ${effectiveSpec.type === 'bar' ? 'is-active' : ''}`}
              onClick={() => setType('bar')}
              aria-pressed={effectiveSpec.type === 'bar'}
            >
              <ChartBar size={14} /> Bar
            </button>
            <button
              type="button"
              className={`chip ${effectiveSpec.type === 'line' ? 'is-active' : ''}`}
              onClick={() => setType('line')}
              aria-pressed={effectiveSpec.type === 'line'}
            >
              <ChartLine size={14} /> Line
            </button>
            <button
              type="button"
              className={`chip ${effectiveSpec.type === 'scatter' ? 'is-active' : ''}`}
              onClick={() => setType('scatter')}
              aria-pressed={effectiveSpec.type === 'scatter'}
            >
              <Scatter size={14} /> Scatter
            </button>
          </div>
          <label className="chart__select">
            <span className="kicker">X</span>
            <select
              value={effectiveSpec.x}
              onChange={(event) => onChange?.({ ...effectiveSpec, x: event.target.value })}
            >
              {xOptions.map((column) => (
                <option key={column} value={column}>{column}</option>
              ))}
            </select>
          </label>
          <label className="chart__select">
            <span className="kicker">Y</span>
            <select
              value={effectiveSpec.y}
              onChange={(event) => onChange?.({ ...effectiveSpec, y: event.target.value })}
            >
              {available.numeric.map((column) => (
                <option key={column} value={column}>{column}</option>
              ))}
            </select>
          </label>
        </div>
      </div>
      <div className="chart__canvas">
        <svg
          viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
          role="img"
          aria-label={`${chartTitle}. Values are also available in the result table.`}
        >
          <desc>{chartTitle}. The table below the chart contains the exact values.</desc>
          {body}
        </svg>
      </div>
      <p className="chart__note">
        The result table is the source of truth. The chart is a view of it.
      </p>
    </div>
  );
}
