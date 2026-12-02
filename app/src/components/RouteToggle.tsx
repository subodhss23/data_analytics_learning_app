import type { Route } from '../lib/types';

export function RouteToggle({
  value,
  onChange,
  size = 'md',
  label = 'Analysis route',
}: {
  value: Route;
  onChange: (route: Route) => void;
  size?: 'sm' | 'md';
  label?: string;
}) {
  return (
    <div className={`route-toggle route-toggle--${size}`} role="radiogroup" aria-label={label}>
      <button
        type="button"
        role="radio"
        aria-checked={value === 'sql'}
        className={`route-toggle__option ${value === 'sql' ? 'is-active' : ''}`}
        onClick={() => onChange('sql')}
      >
        SQL
      </button>
      <button
        type="button"
        role="radio"
        aria-checked={value === 'pandas'}
        className={`route-toggle__option ${value === 'pandas' ? 'is-active' : ''}`}
        onClick={() => onChange('pandas')}
      >
        pandas
      </button>
    </div>
  );
}
