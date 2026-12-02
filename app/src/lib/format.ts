export function formatCell(column: string, value: unknown): string {
  if (value === null || value === undefined) return '—';
  if (typeof value === 'boolean') return value ? 'true' : 'false';
  if (typeof value === 'number') {
    const lower = column.toLowerCase();
    if (
      lower.includes('rate') ||
      lower.includes('share') ||
      lower.includes('pct') ||
      lower === 'roas'
    ) {
      if (lower === 'roas') return value.toFixed(2);
      return `${(value * 100).toFixed(2)}%`;
    }
    if (
      lower.includes('revenue') ||
      lower.includes('spend') ||
      lower.includes('volume') ||
      lower.includes('total_spend') ||
      lower.includes('aov') ||
      lower.includes('cac') ||
      lower.includes('mrr') ||
      lower.includes('amount')
    ) {
      return `$${value.toLocaleString(undefined, {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`;
    }
    if (Number.isInteger(value)) return value.toLocaleString();
    return value.toLocaleString(undefined, { maximumFractionDigits: 4 });
  }
  return String(value);
}

export function formatNumber(value: number, digits = 0): string {
  return value.toLocaleString(undefined, {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function compactNumber(value: number): string {
  const absolute = Math.abs(value);
  if (absolute >= 1_000_000_000) return `${(value / 1_000_000_000).toFixed(1)}B`;
  if (absolute >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (absolute >= 1_000) return `${(value / 1_000).toFixed(1)}k`;
  return value.toLocaleString(undefined, { maximumFractionDigits: 2 });
}

export function formatMinutes(minutes: number): string {
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  return rest === 0 ? `${hours} hr` : `${hours} hr ${rest} min`;
}

export function formatDateLabel(value: string | Date): string {
  const date = typeof value === 'string' ? new Date(`${value}T12:00:00`) : value;
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

export function formatShortDate(value: string | Date): string {
  const date = typeof value === 'string' ? new Date(`${value}T12:00:00`) : value;
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

export function humanizeSlug(slug: string): string {
  return slug
    .split('-')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

export function routeLabel(route: 'sql' | 'pandas'): string {
  return route === 'sql' ? 'SQL' : 'pandas';
}

export function truncate(text: string, length: number): string {
  if (text.length <= length) return text;
  return `${text.slice(0, length).trimEnd()}…`;
}

export function pluralize(count: number, singular: string, plural = `${singular}s`): string {
  return count === 1 ? singular : plural;
}
