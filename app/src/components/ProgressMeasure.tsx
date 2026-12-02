export function ProgressMeasure({
  value,
  total,
  label,
  showValue = true,
  size = 'md',
}: {
  value: number;
  total: number;
  label?: string;
  showValue?: boolean;
  size?: 'sm' | 'md';
}) {
  const percent = total > 0 ? Math.min(100, Math.round((value / total) * 100)) : 0;
  return (
    <div className={`measure measure--${size}`}>
      {(label || showValue) && (
        <div className="measure__meta">
          {label && <span>{label}</span>}
          {showValue && <span className="mono">{value} / {total}</span>}
        </div>
      )}
      <div
        className="measure__track"
        role="progressbar"
        aria-valuenow={value}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-label={label ?? 'Progress'}
      >
        <span className="measure__fill" style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}

export function Stamp({
  children = 'FRAMED',
  tone = 'vermilion',
  small = false,
}: {
  children?: string;
  tone?: 'vermilion' | 'forest';
  small?: boolean;
}) {
  return <span className={`stamp stamp--${tone} ${small ? 'stamp--sm' : ''}`}>{children}</span>;
}
