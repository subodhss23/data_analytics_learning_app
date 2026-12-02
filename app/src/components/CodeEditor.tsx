import { useRef, type KeyboardEvent } from 'react';
import { highlightCode } from '../lib/highlight';

export function CodeEditor({
  value,
  onChange,
  language,
  onRun,
  ariaLabel,
  minHeight = 300,
}: {
  value: string;
  onChange: (value: string) => void;
  language: 'sql' | 'python';
  onRun?: () => void;
  ariaLabel?: string;
  minHeight?: number;
}) {
  const highlightRef = useRef<HTMLPreElement>(null);
  const gutterRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const lines = value.split('\n');

  const syncScroll = () => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    if (highlightRef.current) {
      highlightRef.current.scrollTop = textarea.scrollTop;
      highlightRef.current.scrollLeft = textarea.scrollLeft;
    }
    if (gutterRef.current) {
      gutterRef.current.scrollTop = textarea.scrollTop;
    }
  };

  const onKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Tab') {
      event.preventDefault();
      const target = event.currentTarget;
      const start = target.selectionStart;
      const end = target.selectionEnd;
      const next = `${value.slice(0, start)}  ${value.slice(end)}`;
      onChange(next);
      window.requestAnimationFrame(() => {
        target.selectionStart = target.selectionEnd = start + 2;
      });
    }
    if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') {
      event.preventDefault();
      onRun?.();
    }
  };

  const highlighted = highlightCode(
    value.endsWith('\n') ? `${value} ` : value,
    language,
  );

  return (
    <div className="code-editor" style={{ minHeight }}>
      <div ref={gutterRef} className="code-editor__gutter" aria-hidden="true">
        {lines.map((_, index) => (
          <span key={index}>{String(index + 1).padStart(2, '0')}</span>
        ))}
      </div>
      <div className="code-editor__surface">
        <pre
          ref={highlightRef}
          className="code-editor__highlight"
          aria-hidden="true"
          dangerouslySetInnerHTML={{ __html: highlighted }}
        />
        <textarea
          ref={textareaRef}
          className="code-editor__input"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onScroll={syncScroll}
          onKeyDown={onKeyDown}
          spellCheck={false}
          autoCapitalize="off"
          autoCorrect="off"
          wrap="off"
          aria-label={ariaLabel ?? `${language === 'sql' ? 'SQL' : 'Python'} code editor`}
        />
      </div>
    </div>
  );
}
