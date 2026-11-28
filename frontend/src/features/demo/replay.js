export const DEMO_EVENTS = [
    { event: 'status', data: { stage: 'retrieving', message: 'Searching documents' } },
    { event: 'heat', data: { page_heat: { '3': 1, '6': 2, '9': 1 } } },
    { event: 'sources', data: { sources: [] } },
    { event: 'token', data: { text: 'The termination notice period is ' } },
    { event: 'token', data: { text: '30 days' } },
    { event: 'token', data: { text: ' [2].' } },
    { event: 'citations', data: {
            citations: [{ n: 2, chunk_id: 'demo', document_id: 'demo', page_start: 6,
                    snippet: 'Termination notice period: 30 days written notice.' }],
            grounding: { supported: 1, total: 1 },
        } },
    { event: 'usage', data: { model: 'fake', tokens: 9, cost_usd: 0, latency_ms: 42, headline: '30 DAYS' } },
    { event: 'done', data: { ok: true } },
];
export const DEMO_QUESTION = 'What is the termination notice period?';
export const DEMO_FLAG = 'docmind:demo-seen';
export function replay(callbacks, signal) {
    let i = 0;
    return new Promise((resolve) => {
        const tick = () => {
            if (signal?.aborted || i >= DEMO_EVENTS.length)
                return resolve();
            const ev = DEMO_EVENTS[i++];
            callbacks[ev.event]?.(ev.data);
            window.setTimeout(tick, ev.event === 'token' ? 90 : 180);
        };
        tick();
    });
}
