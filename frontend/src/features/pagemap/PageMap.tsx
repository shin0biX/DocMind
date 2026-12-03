import { useEffect, useRef } from 'react';

interface Props {
  pageCount: number;
  heat: Record<string, number>;
  currentPage: number;
  onSelect: (page: number) => void;
  processing?: boolean;
}

export default function PageMap({ pageCount, heat, currentPage, onSelect, processing }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const arrowNav = useRef(false);

  useEffect(() => {
    if (!arrowNav.current) return;
    arrowNav.current = false;
    const el = ref.current?.querySelector<HTMLButtonElement>(`[data-page="${currentPage}"]`);
    el?.focus();
  }, [currentPage]);

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (!['ArrowRight', 'ArrowLeft'].includes(e.key)) return;
    e.preventDefault();
    arrowNav.current = true;
    const next = Math.min(pageCount, Math.max(1, currentPage + (e.key === 'ArrowRight' ? 1 : -1)));
    onSelect(next);
  };

  return (
    <section aria-label="Page map" className="mb-6">
      <div className="flex items-center justify-between mb-3">
        <h2 className="font-mono text-xs uppercase tracking-widest">PAGE MAP · {pageCount} PP</h2>
        <div className="flex gap-4 font-mono text-[11px] uppercase tracking-wider">
          <span><i className="inline-block w-3 h-3 bg-evidence border-2 border-ink mr-1" />ANSWER LIVES HERE</span>
          <span><i className="inline-block w-3 h-3 bg-[#FBF2A0] border-2 border-ink mr-1" />NOT RELEVANT</span>
          <span><i className="inline-block w-3 h-3 border-4 border-action mr-1" />VIEWING</span>
        </div>
      </div>
      <div ref={ref} onKeyDown={onKeyDown}
        className="grid gap-2 grid-cols-24 max-[1280px]:grid-cols-16 max-[1024px]:grid-cols-8 max-[640px]:flex max-[640px]:overflow-x-auto">
        {Array.from({ length: pageCount }, (_, i) => i + 1).map((page) => {
          const state = heat[String(page)] === 2 ? 'hit' : heat[String(page)] === 1 ? 'warm' : 'idle';
          const cls = state === 'hit' ? 'bg-evidence hard-shadow' : state === 'warm' ? 'bg-[#FBF2A0]' : 'bg-paper';
          return (
            <button key={page} data-page={page} onClick={() => onSelect(page)}
              aria-label={`Page ${page}`} aria-current={currentPage === page ? 'true' : undefined}
              className={`aspect-[3/4] border-2 border-ink p-1 flex flex-col justify-between ${cls} ${currentPage === page ? 'outline outline-4 outline-action' : ''} ${processing ? 'animate-pulse' : ''}`}>
              <span className="block space-y-0.5">
                <i className="block h-0.5 bg-ink/30" /><i className="block h-0.5 bg-ink/30" />
                <i className="block h-0.5 bg-ink/30" />
              </span>
              <span className="font-mono text-[10px] text-ink">P.{page}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
