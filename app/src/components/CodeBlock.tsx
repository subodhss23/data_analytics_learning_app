import { useState } from 'react';
import { highlightCode, languageLabel } from '../lib/highlight';
import { Check, Copy } from './Icons';

export function CodeBlock({
  code,
  language = 'sql',
  title,
  showHeader = true,
  compact = false,
}: {
  code: string;
  language?: 'sql' | 'python' | 'markdown';
  title?: string;
  showHeader?: boolean;
  compact?: boolean;
}) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      // Clipboard can be unavailable in some contexts.
    }
  };

  return (
    <div className={`code-block ${compact ? 'code-block--compact' : ''}`}>
      {showHeader && (
        <div className="code-block__head">
          <span className="code-block__label">
            <span className="code-block__dot" aria-hidden="true" />
            {title ?? languageLabel(language)}
          </span>
          <button type="button" className="code-block__copy" onClick={copy}>
            {copied ? <Check size={13} /> : <Copy size={13} />}
            {copied ? 'Copied' : 'Copy'}
          </button>
        </div>
      )}
      <pre className="code-block__pre">
        <code dangerouslySetInnerHTML={{ __html: highlightCode(code, language) }} />
      </pre>
    </div>
  );
}
