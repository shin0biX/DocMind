import { test, expect } from '@playwright/test';

test('collections, cross-document comparison side-by-side, and evidence inspector work end-to-end', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({
      json: [
        { id: 'doc-a', name: 'msa_2025.pdf', status: 'ready', page_count: 2, chunk_count: 2, is_demo: false },
        { id: 'doc-b', name: 'msa_2026.pdf', status: 'ready', page_count: 2, chunk_count: 2, is_demo: false },
      ],
    })
  );
  let projects = [
    {
      id: 'col-1',
      name: 'Contracts Pack',
      description: 'Master agreements',
      document_ids: ['doc-a', 'doc-b'],
      document_count: 2,
      created_at: '2026-12-04T00:00:00Z',
    },
  ];
  await page.route('**/api/v1/collections', async (route) => {
    if (route.request().method() === 'POST') {
      const body = route.request().postDataJSON() as { name: string; description?: string | null; document_ids?: string[] };
      const created = {
        id: 'col-new',
        name: body.name,
        description: body.description ?? null,
        document_ids: body.document_ids ?? [],
        document_count: (body.document_ids ?? []).length,
        created_at: '2026-12-04T00:00:01Z',
      };
      projects = [created, ...projects];
      await route.fulfill({ json: created });
      return;
    }
    await route.fulfill({ json: projects });
  });
  await page.route('**/api/v1/collections/*', async (route) => {
    if (route.request().method() === 'PATCH') {
      const body = route.request().postDataJSON() as { name?: string; description?: string | null };
      const id = route.request().url().split('/').pop()!;
      projects = projects.map((p) => (p.id === id ? { ...p, ...body } : p));
      await route.fulfill({ json: projects.find((p) => p.id === id) });
      return;
    }
    await route.fulfill({ status: 200, json: { ok: true } });
  });
  await page.route('**/api/v1/documents/doc-a/pages', (route) =>
    route.fulfill({
      json: [{ page_no: 1, text: 'Termination requires 30 days written notice.', width: 595, height: 842 }],
    })
  );
  await page.route('**/api/v1/documents/doc-b/pages', (route) =>
    route.fulfill({
      json: [{ page_no: 1, text: 'Termination requires 60 days written notice.', width: 595, height: 842 }],
    })
  );
  await page.route('**/api/v1/documents/*/file', (route) =>
    route.fulfill({ status: 404, json: {} })
  );
  await page.route('**/api/v1/compare', (route) =>
    route.fulfill({
      json: {
        doc_a: { id: 'doc-a', name: 'msa_2025.pdf', page_count: 2 },
        doc_b: { id: 'doc-b', name: 'msa_2026.pdf', page_count: 2 },
        topic: 'Notice',
        summary: 'Detected a contradiction in notice period requirements.',
        counts: { contradiction: 1, aligned: 0, unique_a: 0, unique_b: 0 },
        comparisons: [
          {
            topic: 'Termination Notice',
            status: 'contradiction',
            explanation: '2025 specifies 30 days while 2026 requires 60 days.',
            source_a: { document_id: 'doc-a', document_name: 'msa_2025.pdf', page: 1, quote: '30 days written notice', verified: true },
            source_b: { document_id: 'doc-b', document_name: 'msa_2026.pdf', page: 1, quote: '60 days written notice', verified: true },
          },
        ],
      },
    })
  );

  const chatEvents = [
    { event: 'conversation', data: { id: 'conv-1' } },
    { event: 'status', data: { stage: 'generating', message: 'Writing answer' } },
    { event: 'token', data: { text: 'The 2025 contract specifies 30 days notice [1].' } },
    {
      event: 'citations',
      data: {
        citations: [
          {
            n: 1,
            chunk_id: 'c1',
            document_id: 'doc-a',
            document_name: 'msa_2025.pdf',
            page_start: 1,
            snippet: 'Termination requires 30 days written notice.',
            context_before: 'Section 1 Scope.',
            context_after: 'Applies to annual renewals.',
            verified: true,
          },
        ],
        grounding: { supported: 1, total: 1 },
        claims: [{ text: 'The 2025 contract specifies 30 days notice [1].', supported: true, markers: [1] }],
      },
    },
    { event: 'usage', data: { tokens: 20, cost_usd: 0.0001, latency_ms: 45, headline: '30 DAYS NOTICE' } },
    { event: 'done', data: { ok: true } },
  ];
  await page.route('**/api/v1/chat', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'text/event-stream',
      body: chatEvents.map((e) => `event: ${e.event}\ndata: ${JSON.stringify(e.data)}\n\n`).join(''),
    })
  );

  await page.goto('/');
  // Create a new project folder, rename it, then switch back to Contracts Pack.
  await page.getByRole('button', { name: /\+ NEW PROJECT/i }).click();
  await page.getByLabel('Project name').fill('Temp Folder');
  await page.getByLabel('Project description').fill('Initial notes');
  await page.getByRole('button', { name: 'CREATE PROJECT' }).click();
  await expect(page.getByRole('heading', { name: 'Temp Folder', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'EDIT PROJECT' }).click();
  await page.getByLabel('Edit project name').fill('Renamed Folder');
  await page.getByRole('button', { name: 'SAVE PROJECT' }).click();
  await expect(page.getByRole('heading', { name: 'Renamed Folder', exact: true })).toBeVisible();
  await page.getByRole('button', { name: /← BACK TO LIBRARY/i }).click();
  await expect(page.getByText('msa_2025.pdf')).not.toBeVisible();
  await expect(page.getByText('msa_2026.pdf')).not.toBeVisible();

  await page.getByRole('button', { name: 'Contracts Pack (2)' }).click();
  await page.getByRole('button', { name: 'OPEN PROJECT WORKSPACE' }).click();

  // Left sidebar immediately shows all project files alongside PageMap, and clicking the 2nd switches viewer without resetting chat
  const sidebar = page.locator('aside');
  await expect(sidebar.getByText('PROJECT · Contracts Pack (2)')).toBeVisible();
  await expect(sidebar.getByRole('button', { name: 'msa_2025.pdf' })).toBeVisible();
  await expect(sidebar.getByRole('button', { name: 'msa_2026.pdf' })).toBeVisible();
  await sidebar.getByRole('button', { name: 'msa_2026.pdf' }).click();
  await expect(page.getByText('Viewing cited source: msa_2026.pdf')).toBeVisible();
  await sidebar.getByRole('button', { name: 'msa_2025.pdf' }).click();

  // Evidence Inspector flow
  await page.getByRole('textbox', { name: 'ASK THIS DOCUMENT' }).fill('What is the notice period?');
  await page.getByRole('button', { name: 'RUN' }).click();
  await expect(page.getByText('GROUNDED 1/1 CLAIMS')).toBeVisible();
  await page.getByRole('button', { name: 'INSPECT' }).click();
  await expect(page.getByText('VERIFIED SOURCE', { exact: true })).toBeVisible();
  await expect(page.getByText(/Section 1 Scope/)).toBeVisible();
  await expect(page.getByText('SENTENCE VERIFICATION (1/1)')).toBeVisible();

  // Cross-Document Compare + Side-by-Side dual viewer flow
  await page.getByRole('button', { name: 'compare', exact: true }).click();
  await page.getByRole('button', { name: 'COMPARE DOCUMENTS' }).click();
  await expect(page.getByText('CONTRADICTION', { exact: true })).toBeVisible();
  await expect(page.getByText('DOCUMENT A · msa_2025.pdf')).toBeVisible();
  await expect(page.getByText('DOCUMENT B · msa_2026.pdf')).toBeVisible();
});
