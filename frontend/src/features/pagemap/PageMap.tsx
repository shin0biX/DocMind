import { useEffect, useRef } from 'react';

interface Props {
  pageCount: number;
  heat: Record<string, number>;
  currentPage: number;
  onSelect: (page: number) => void;
  processing?: boolean;
  layout?: 'rail' | 'grid';
}

export default function PageMap({
  pageCount,
  heat,
  currentPage,
  onSelect,
  processing,
  layout = 'grid',
}: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const arrowNav = useRef(false);

  useEffect(() => {
    if (!arrowNav.current) return;
    arrowNav.current = false;
    const el = ref.current?.querySelector<HTMLButtonElement>(`[data-page="${currentPage}"]`);
    el?.focus();
  }, [currentPage]);

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (!['ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp'].includes(e.key)) return;
    e.preventDefault();
    arrowNav.current = true;
    const delta = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : -1;
    const next = Math.min(pageCount, Math.max(1, currentPage + delta));
    onSelect(next);
  };

  if (layout === 'rail') {
    return (
      <section aria-label="Page map" className="flex flex-col h-full overflow-hidden">
        <div className="px-3 py-2.5 border-b border-edge flex items-center justify-between shrink-0">
          <h2 className="font-mono text-[10px] font-semibold uppercase tracking-wider text-muted">
            PAGES · HIT MAP
          </h2>
          <span className="font-mono text-[10px] text-muted">{pageCount} pp</span>
        </div>

        <div
          ref={ref}
          onKeyDown={onKeyDown}
          className="flex-1 overflow-y-auto p-2.5 space-y-2"
        >
          {Array.from({ length: pageCount }, (_, i) => i + 1).map((page) => {
            const state = heat[String(page)] === 2 ? 'hit' : heat[String(page)] === 1 ? 'warm' : 'idle';
            const active = currentPage === page;
            const cls =
              state === 'hit'
                ? 'bg-evidence text-evidence-ink border-amber-400/70 shadow-soft'
                : state === 'warm'
                  ? 'bg-evidence-warm text-ink border-amber-300/60'
                  : 'bg-paper text-ink border-edge hover:bg-subtle';

            return (
              <button
                key={page}
                type="button"
                data-page={page}
                onClick={() => onSelect(page)}
                aria-label={`Page ${page}`}
                aria-current={active ? 'true' : undefined}
                className={`w-full rounded-lg border p-2 flex items-center gap-2.5 text-left transition-all ${cls} ${
                  active ? 'outline outline-2 outline-action ring-2 ring-action/20' : ''
                } ${processing ? 'animate-pulse' : ''}`}
              >
                <span className="w-7 h-9 rounded border border-edge/80 bg-surface shrink-0 flex flex-col justify-center gap-0.5 px-1">
                  <i className="block h-0.5 rounded-full bg-muted/40" />
                  <i className="block h-0.5 rounded-full bg-muted/30 w-4/5" />
                  <i className="block h-0.5 rounded-full bg-muted/30" />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="flex items-center justify-between gap-1">
                    <span className="font-mono text-[11px] font-semibold">P.{page}</span>
                    {active && (
                      <span className="font-mono text-[9px] font-semibold px-1.5 py-0.5 rounded bg-action text-white">
                        Viewing
                      </span>
                    )}
                    {!active && state === 'hit' && (
                      <span className="font-mono text-[9px] font-semibold px-1.5 py-0.5 rounded bg-black/10 text-evidence-ink">
                        Matched
                      </span>
                    )}
                  </span>
                  <span className={`block text-[10px] truncate mt-0.5 ${state === 'hit' ? 'text-evidence-ink/80 font-medium' : 'text-muted/80'}`}>
                    {state === 'hit' ? 'Answer evidence' : state === 'warm' ? 'Related context' : `Page ${page}`}
                  </span>
                </span>
              </button>
            );
          })}
        </div>

        <div className="px-3 py-2 border-t border-edge flex items-center justify-between font-mono text-[9px] uppercase tracking-wider text-muted shrink-0">
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm bg-evidence border border-amber-400" />
            Hit
          </span>
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm bg-evidence-warm border border-amber-300" />
            Warm
          </span>
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm border-2 border-action" />
            Now
          </span>
        </div>
      </section>
    );
  }

  return (
    <section aria-label="Page map" className="mb-4">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-2.5">
        <h2 className="font-mono text-[11px] font-semibold uppercase tracking-wider text-muted">
          PAGE MAP · {pageCount} PP
        </h2>
        <div className="flex flex-wrap gap-x-3 gap-y-1 font-mono text-[10px] uppercase tracking-wider text-muted">
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm bg-evidence border border-amber-400" />
            Matched
          </span>
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm bg-evidence-warm border border-amber-300" />
            Warm
          </span>
          <span className="flex items-center gap-1">
            <i className="inline-block w-2.5 h-2.5 rounded-sm border-2 border-action" />
            Viewing
          </span>
        </div>
      </div>
      <div
        ref={ref}
        onKeyDown={onKeyDown}
        className="grid gap-1.5 grid-cols-16 max-[1024px]:grid-cols-8 max-[640px]:flex max-[640px]:overflow-x-auto pb-1"
      >
        {Array.from({ length: pageCount }, (_, i) => i + 1).map((page) => {
          const state = heat[String(page)] === 2 ? 'hit' : heat[String(page)] === 1 ? 'warm' : 'idle';
          const cls =
            state === 'hit'
              ? 'bg-evidence text-evidence-ink border-amber-400/70 shadow-soft'
              : state === 'warm'
                ? 'bg-evidence-warm text-ink border-amber-300/60'
                : 'bg-paper text-ink border-edge hover:bg-subtle';
          return (
            <button
              key={page}
              type="button"
              data-page={page}
              onClick={() => onSelect(page)}
              aria-label={`Page ${page}`}
              aria-current={currentPage === page ? 'true' : undefined}
              className={`aspect-[3/4] min-w-[40px] max-[640px]:min-w-[44px] rounded-md border p-1 flex flex-col justify-between transition-all ${cls} ${
                currentPage === page ? 'outline outline-2 outline-action ring-2 ring-action/20' : ''
              } ${processing ? 'animate-pulse' : ''}`}
            >
              <span className="block space-y-0.5">
                <i className="block h-0.5 rounded-full bg-current opacity-25" />
                <i className="block h-0.5 rounded-full bg-current opacity-20" />
              </span>
              <span className="font-mono text-[10px]">P.{page}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
