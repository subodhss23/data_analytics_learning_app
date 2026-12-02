import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { allLessons, allProblems, curriculum } from '../lib/content';
import { useProgress } from '../lib/progress';
import { Close, Search, Table } from './Icons';

interface CommandItem {
  id: string;
  title: string;
  meta: string;
  path: string;
  group: string;
}

export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const navigate = useNavigate();
  const { route } = useProgress();
  const [query, setQuery] = useState('');
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const items = useMemo<CommandItem[]>(() => {
    const pages: CommandItem[] = [
      { id: 'desk', title: 'Home', meta: 'Your next step', path: '/desk', group: 'Go' },
      { id: 'path', title: 'Learn', meta: 'Modules, lessons, problems', path: '/path', group: 'Go' },
      { id: 'case-files', title: 'Datasets', meta: 'Six practice datasets', path: '/case-files', group: 'Go' },
      { id: 'projects', title: 'Projects', meta: 'Portfolio briefs', path: '/projects', group: 'Go' },
      { id: 'evidence', title: 'Progress', meta: 'Skills and proof', path: '/evidence', group: 'Go' },
      { id: 'pricing', title: 'Pricing', meta: 'Free and Pro', path: '/pricing', group: 'Go' },
      { id: 'settings', title: 'Settings', meta: 'Profile and data', path: '/settings', group: 'Go' },
    ];
    const problems = allProblems.map((problem) => {
      const module = curriculum.modules.find((entry) => entry.id === problem.moduleId);
      return {
        id: `problem-${problem.id}`,
        title: problem.title,
        meta: `${module?.title ?? 'Problem'} · ${problem.difficulty}`,
        path: `/problem/${problem.slug}`,
        group: 'Problems',
      };
    });
    const lessons = allLessons
      .filter((lesson) => lesson.route === route)
      .map((lesson) => {
        const module = curriculum.modules.find((entry) => entry.id === lesson.moduleId);
        return {
          id: `lesson-${lesson.id}`,
          title: lesson.title,
          meta: `${module?.title ?? 'Lesson'} · ${lesson.route === 'sql' ? 'SQL' : 'pandas'}`,
          path: `/lesson/${lesson.slug}`,
          group: 'Lessons',
        };
      });
    const datasets = Object.values(curriculum.datasets).map((dataset) => ({
      id: `dataset-${dataset.id}`,
      title: dataset.title,
      meta: `${Object.keys(dataset.tables).length} tables · case file`,
      path: `/case-files/${dataset.id}`,
      group: 'Datasets',
    }));
    return [...pages, ...problems, ...lessons, ...datasets];
  }, [route]);

  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase();
    if (!term) return items.slice(0, 14);
    return items
      .filter(
        (item) =>
          item.title.toLowerCase().includes(term) ||
          item.meta.toLowerCase().includes(term) ||
          item.group.toLowerCase().includes(term),
      )
      .slice(0, 18);
  }, [items, query]);

  useEffect(() => {
    if (!open) return;
    setQuery('');
    setActive(0);
    window.setTimeout(() => inputRef.current?.focus(), 20);
  }, [open]);

  useEffect(() => {
    setActive(0);
  }, [query]);

  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        setActive((current) => Math.min(current + 1, filtered.length - 1));
      }
      if (event.key === 'ArrowUp') {
        event.preventDefault();
        setActive((current) => Math.max(current - 1, 0));
      }
      if (event.key === 'Enter' && filtered[active]) {
        event.preventDefault();
        navigate(filtered[active].path);
        onClose();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, filtered, active, navigate, onClose]);

  if (!open) return null;

  return (
    <div className="command-overlay" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <div className="command" role="dialog" aria-modal="true" aria-label="Search Query & Frame">
        <div className="command__search">
          <Search size={18} />
          <input
            ref={inputRef}
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search problems, lessons, case files…"
            aria-label="Search problems, lessons, and case files"
          />
          <button type="button" className="icon-btn" onClick={onClose} aria-label="Close search">
            <Close size={16} />
          </button>
        </div>
        <div className="command__results" role="listbox" aria-label="Search results">
          {filtered.length === 0 && (
            <div className="command__empty">No results. Try “retention”, “join”, or “SaaS”.</div>
          )}
          {filtered.map((item, index) => (
            <button
              key={item.id}
              type="button"
              role="option"
              aria-selected={index === active}
              className={`command__item ${index === active ? 'is-active' : ''}`}
              onMouseEnter={() => setActive(index)}
              onClick={() => {
                navigate(item.path);
                onClose();
              }}
            >
              <span className="command__icon">
                {item.group === 'Datasets' ? <Table size={16} /> : <span className="command__index">{String(index + 1).padStart(2, '0')}</span>}
              </span>
              <span className="command__text">
                <span className="command__title">{item.title}</span>
                <span className="command__meta">{item.meta}</span>
              </span>
              <span className="command__group">{item.group}</span>
            </button>
          ))}
        </div>
        <div className="command__foot">
          <span><kbd>↑</kbd><kbd>↓</kbd> navigate</span>
          <span><kbd>↵</kbd> open</span>
          <span><kbd>esc</kbd> close</span>
          <span className="command__hint">A quiet way around the desk.</span>
        </div>
      </div>
    </div>
  );
}
