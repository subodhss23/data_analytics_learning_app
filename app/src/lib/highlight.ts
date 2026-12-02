const SQL_KEYWORDS = new Set(
  `select from where group by order having limit offset join left right inner outer full on as with union all distinct case when then else end and or not null is in between like ilike exists over partition rows range preceding following current row desc asc date timestamp interval cast filter qualify using`.split(
    ' ',
  ),
);

const PY_KEYWORDS = new Set(
  `import from as def return if elif else for while in not and or is None True False with try except finally raise class lambda pass break continue yield global nonlocal assert del async await`.split(
    ' ',
  ),
);

function escapeHtml(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function highlightCode(code: string, language: 'sql' | 'python' | 'markdown' = 'sql'): string {
  if (language === 'markdown') return escapeHtml(code);

  const pattern =
    language === 'sql'
      ? /(--[^\n]*|'(?:''|[^'])*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g
      : /(#[^\n]*|"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b)/g;

  let result = '';
  let lastIndex = 0;
  for (const match of code.matchAll(pattern)) {
    const token = match[0];
    const index = match.index ?? 0;
    result += escapeHtml(code.slice(lastIndex, index));
    let className = '';
    if (token.startsWith('--') || token.startsWith('#')) {
      className = 'tok-comment';
    } else if (
      (token.startsWith("'") && token.endsWith("'")) ||
      (token.startsWith('"') && token.endsWith('"')) ||
      token.startsWith('"""') ||
      token.startsWith("'''")
    ) {
      className = 'tok-string';
    } else if (/^\d/.test(token)) {
      className = 'tok-number';
    } else if (language === 'sql' && SQL_KEYWORDS.has(token.toLowerCase())) {
      className = 'tok-keyword';
    } else if (language === 'python' && PY_KEYWORDS.has(token)) {
      className = 'tok-keyword';
    } else if (language === 'python' && /^[A-Z][A-Za-z0-9_]*$/.test(token)) {
      className = 'tok-type';
    } else if (language === 'sql' && /^[A-Za-z_][A-Za-z0-9_]*$/.test(token)) {
      className = 'tok-name';
    }
    if (className) {
      result += `<span class="${className}">${escapeHtml(token)}</span>`;
    } else {
      result += escapeHtml(token);
    }
    lastIndex = index + token.length;
  }
  result += escapeHtml(code.slice(lastIndex));
  return result;
}

export function languageLabel(language: 'sql' | 'python' | 'markdown'): string {
  if (language === 'sql') return 'SQL';
  if (language === 'python') return 'Python';
  return 'Markdown';
}
