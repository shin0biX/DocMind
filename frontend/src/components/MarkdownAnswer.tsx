import React from 'react';
import type { Citation } from '../features/ask/Ask';

interface Props {
  content: string;
  citations?: Citation[];
  currentPage?: number;
  onCite?: (c: Citation) => void;
}

const INLINE_TOKEN_RE = /(\*\*[^*\n]+?\*\*|\*[^*\n]+?\*|`[^`\n]+?`|\[[^\]]+\]\(https?:\/\/[^\s)]+\)|\[\d+\])/g;

function renderInline(
  text: string,
  citationsByNumber: Map<number, Citation>,
  currentPage: number | undefined,
  onCite: ((c: Citation) => void) | undefined,
  keyPrefix: string
): React.ReactNode[] {
  const nodes: React.ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  INLINE_TOKEN_RE.lastIndex = 0;
  let idx = 0;

  while ((match = INLINE_TOKEN_RE.exec(text)) !== null) {
    if (match.index > lastIndex) {
      nodes.push(text.slice(lastIndex, match.index));
    }
    const token = match[0];
    const key = `${keyPrefix}-${idx++}`;

    if (token.startsWith('**') && token.endsWith('**')) {
      nodes.push(<strong key={key} className="font-semibold text-ink">{token.slice(2, -2)}</strong>);
    } else if (token.startsWith('*') && token.endsWith('*')) {
      nodes.push(<em key={key} className="italic">{token.slice(1, -1)}</em>);
    } else if (token.startsWith('`') && token.endsWith('`')) {
      nodes.push(
        <code
          key={key}
          className="px-1.5 py-0.5 rounded bg-subtle border border-edge font-mono text-[0.85em] text-ink"
        >
          {token.slice(1, -1)}
        </code>
      );
    } else if (token.startsWith('[') && token.includes('](')) {
      const splitIdx = token.indexOf('](');
      const label = token.slice(1, splitIdx);
      const url = token.slice(splitIdx + 2, -1);
      nodes.push(
        <a
          key={key}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-action underline underline-offset-2 hover:opacity-80"
        >
          {label}
        </a>
      );
    } else if (/^\[\d+\]$/.test(token)) {
      const n = Number.parseInt(token.slice(1, -1), 10);
      const cite = citationsByNumber.get(n);
      if (cite) {
        const active = currentPage === cite.page_start;
        nodes.push(
          <button
            key={key}
            type="button"
            onClick={() => onCite?.(cite)}
            title={`Jump to page ${cite.page_start}`}
            className={`inline-flex items-center justify-center mx-0.5 px-1.5 py-0.5 rounded-full font-mono text-[11px] font-semibold align-baseline transition-colors border ${
              active
                ? 'bg-evidence text-evidence-ink border-amber-400/60'
                : 'bg-action/10 text-action border-action/25 hover:bg-action hover:text-white'
            }`}
          >
            [{n}]
          </button>
        );
      } else {
        nodes.push(
          <span key={key} className="font-mono text-xs text-muted mx-0.5">
            {token}
          </span>
        );
      }
    }

    lastIndex = match.index + token.length;
  }

  if (lastIndex < text.length) {
    nodes.push(text.slice(lastIndex));
  }
  return nodes;
}

function isTableSeparator(line: string): boolean {
  const trimmed = line.trim();
  return trimmed.includes('|') && /^\|?[\s:|-]+\|?$/.test(trimmed);
}

function splitTableRow(line: string): string[] {
  const trimmed = line.trim().replace(/^\|/, '').replace(/\|$/, '');
  return trimmed.split('|').map((c) => c.trim());
}

export default function MarkdownAnswer({ content, citations = [], currentPage, onCite }: Props) {
  const byNumber = new Map<number, Citation>();
  for (const c of citations) {
    if (!byNumber.has(c.n)) byNumber.set(c.n, c);
  }

  const lines = content.replace(/\r\n/g, '\n').split('\n');
  const blocks: React.ReactNode[] = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i += 1;
      continue;
    }

    // Fenced code block
    if (trimmed.startsWith('```')) {
      const lang = trimmed.slice(3).trim();
      const codeLines: string[] = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        codeLines.push(lines[i]);
        i += 1;
      }
      if (i < lines.length) i += 1;
      blocks.push(
        <div key={`code-${i}`} className="my-3 rounded-lg border border-edge bg-subtle overflow-hidden">
          {lang && (
            <div className="px-3 py-1.5 border-b border-edge font-mono text-[10px] uppercase tracking-wider text-muted">
              {lang}
            </div>
          )}
          <pre className="p-3 overflow-x-auto font-mono text-xs leading-relaxed text-ink">
            <code>{codeLines.join('\n')}</code>
          </pre>
        </div>
      );
      continue;
    }

    // Heading
    const heading = trimmed.match(/^(#{1,3})\s+(.+)$/);
    if (heading) {
      const level = heading[1].length;
      const cls =
        level === 1
          ? 'text-base font-semibold text-ink mt-4 mb-1.5'
          : level === 2
            ? 'text-sm font-semibold text-ink mt-3.5 mb-1.5'
            : 'text-xs font-semibold uppercase tracking-wider text-muted mt-3 mb-1';
      blocks.push(
        <div key={`h-${i}`} className={cls}>
          {renderInline(heading[2], byNumber, currentPage, onCite, `h-${i}`)}
        </div>
      );
      i += 1;
      continue;
    }

    // Markdown table
    if (trimmed.includes('|') && i + 1 < lines.length && isTableSeparator(lines[i + 1])) {
      const headers = splitTableRow(line);
      const rows: string[][] = [];
      i += 2;
      while (i < lines.length && lines[i].trim().includes('|') && !isTableSeparator(lines[i])) {
        rows.push(splitTableRow(lines[i]));
        i += 1;
      }
      blocks.push(
        <div key={`tbl-${i}`} className="my-3 overflow-x-auto rounded-lg border border-edge">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-subtle border-b border-edge font-medium text-muted">
              <tr>
                {headers.map((h, hi) => (
                  <th key={hi} className="px-3 py-2">
                    {renderInline(h, byNumber, currentPage, onCite, `th-${i}-${hi}`)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-edge bg-surface">
              {rows.map((row, ri) => (
                <tr key={ri}>
                  {headers.map((_, ci) => (
                    <td key={ci} className="px-3 py-2 text-ink align-top">
                      {renderInline(row[ci] ?? '', byNumber, currentPage, onCite, `td-${i}-${ri}-${ci}`)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
      continue;
    }

    // Unordered list
    if (/^[-*]\s+/.test(trimmed)) {
      const items: string[] = [];
      const start = i;
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*[-*]\s+/, ''));
        i += 1;
      }
      blocks.push(
        <ul key={`ul-${start}`} className="my-2.5 pl-5 list-disc space-y-1.5 text-sm leading-relaxed text-ink">
          {items.map((item, idx) => (
            <li key={idx}>{renderInline(item, byNumber, currentPage, onCite, `ul-${start}-${idx}`)}</li>
          ))}
        </ul>
      );
      continue;
    }

    // Ordered list
    if (/^\d+\.\s+/.test(trimmed)) {
      const items: string[] = [];
      const start = i;
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+\.\s+/, ''));
        i += 1;
      }
      blocks.push(
        <ol key={`ol-${start}`} className="my-2.5 pl-5 list-decimal space-y-1.5 text-sm leading-relaxed text-ink">
          {items.map((item, idx) => (
            <li key={idx}>{renderInline(item, byNumber, currentPage, onCite, `ol-${start}-${idx}`)}</li>
          ))}
        </ol>
      );
      continue;
    }

    // Blockquote
    if (trimmed.startsWith('>')) {
      const quoteLines: string[] = [];
      const start = i;
      while (i < lines.length && lines[i].trim().startsWith('>')) {
        quoteLines.push(lines[i].trim().replace(/^>\s?/, ''));
        i += 1;
      }
      blocks.push(
        <blockquote key={`bq-${start}`} className="my-2.5 border-l-2 border-action pl-3 text-sm text-muted italic">
          {renderInline(quoteLines.join(' '), byNumber, currentPage, onCite, `bq-${start}`)}
        </blockquote>
      );
      continue;
    }

    // Paragraph (gather consecutive plain lines)
    const paraLines: string[] = [];
    const start = i;
    while (
      i < lines.length &&
      lines[i].trim() &&
      !lines[i].trim().startsWith('```') &&
      !/^#{1,3}\s+/.test(lines[i].trim()) &&
      !/^\s*[-*]\s+/.test(lines[i]) &&
      !/^\s*\d+\.\s+/.test(lines[i]) &&
      !lines[i].trim().startsWith('>') &&
      !(lines[i].trim().includes('|') && i + 1 < lines.length && isTableSeparator(lines[i + 1]))
    ) {
      paraLines.push(lines[i].trim());
      i += 1;
    }
    blocks.push(
      <p key={`p-${start}`} className="text-sm leading-relaxed text-ink my-2 first:mt-0 last:mb-0">
        {renderInline(paraLines.join(' '), byNumber, currentPage, onCite, `p-${start}`)}
      </p>
    );
  }

  return <div className="space-y-1">{blocks}</div>;
}
