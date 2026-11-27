interface Page { page_no: number; text: string; width: number | null; height: number | null }

interface Props {
  pages: Page[];
  current: number;
  onNavigate: (p: number) => void;
}

export default function Viewer({ pages, current, onNavigate }: Props) {
  const page = pages.find((p) => p.page_no === current);
  return (
    <section className="h-full flex flex-col" aria-label="Document viewer">
      <div className="flex items-center gap-2 border-b-3 border-ink pb-3 mb-4">
        <button onClick={() => onNavigate(Math.max(1, current - 1))} className="w-11 h-11 border-2 border-ink bg-paper">←</button>
        <span className="bg-ink text-bone px-3 py-2 font-mono text-xs">P.{current} / {pages.length}</span>
        <button onClick={() => onNavigate(Math.min(pages.length, current + 1))} className="w-11 h-11 border-2 border-ink bg-paper">→</button>
      </div>
      <div className="flex-1 overflow-auto bg-[#E3DED0]" style={{ backgroundImage: 'linear-gradient(#D2CCBB 1px, transparent 1px), linear-gradient(90deg, #D2CCBB 1px, transparent 1px)', backgroundSize: '32px 32px' }}>
        <div className="bg-paper border-3 border-ink shadow-[8px_8px_0_#111] p-8 m-4 min-h-[600px]">
          <p className="font-serif text-base leading-loose whitespace-pre-wrap">{page?.text ?? 'No page selected'}</p>
        </div>
      </div>
    </section>
  );
}
