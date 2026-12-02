import { Link } from 'react-router-dom';

export function Logo({ compact = false }: { compact?: boolean }) {
  return (
    <Link to="/" className={`logo ${compact ? 'logo--compact' : ''}`} aria-label="Query & Frame home">
      <span className="logo-mark" aria-hidden="true">
        <span>Q</span>
        <span className="logo-amp">&amp;</span>
        <span>F</span>
      </span>
      {!compact && (
        <span className="logo-words">
          <span className="logo-name">QUERY &amp; FRAME</span>
          <span className="logo-issue">THE ANALYSIS PRACTICE JOURNAL · ISSUE 01</span>
        </span>
      )}
    </Link>
  );
}
