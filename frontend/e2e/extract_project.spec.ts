import { test, expect } from '@playwright/test';

const DOC_ONE = { id: 'doc-1', name: 'invoice.pdf', status: 'ready', page_count: 2, chunk_count: 2, is_demo: false };
const DOC_TWO = { id: 'doc-2', name: 'contract.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false };

const PAGES: Record<string, unknown[]> = {
  'doc-1': [
    { page_no: 1, text: '# Invoice\nVendor: Acme Supply Co.', width: 595, height: 842 },
    { page_no: 2, text: 'Total due: $1,240.00 on 2026-12-24', width: 595, height: 842 },
  ],
  'doc-2': [{ page_no: 1, text: '# Services Agreement\nTermination: 30 days notice.', width: 595, height: 842 }],
};

const EXTRACT_REPORT = {
  id: 'ext-1',
  document_id: 'doc-1',
  name: 'invoice',
  schema: { type: 'object', properties: {} },
  result: {
    vendor: {
      value: 'Acme Supply Co.',
      confidence: 'high',
      source: { page: 1, quote: 'Vendor: Acme Supply Co.', verified: true, bboxes: [] },
    },
    total: {
      value: '$1,240.00',
      confidence: 'low',
      source: { page: 2, quote: 'Total due: possibly elsewhere', verified: false, bboxes: [] },
    },
  },
  usage: { model: 'fake', prompt_tokens: 10, completion_tokens: 5, cost_usd: 0 },
};

test('extract tab renders provenance fields and exports CSV', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) => route.fulfill({ json: { access_token: 'test-token' } }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [DOC_ONE, DOC_TWO] }));
  await page.route('**/api/v1/documents/doc-1/pages', (route) => route.fulfill({ json: PAGES['doc-1'] }));
  await page.route('**/api/v1/documents/doc-2/pages', (route) => route.fulfill({ json: PAGES['doc-2'] }));
  await page.route('**/api/v1/documents/*/file', (route) => route.fulfill({ status: 404, json: {} }));

  let extractPayload: any = null;
  await page.route('**/api/v1/documents/doc-1/extract', async (route) => {
    extractPayload = route.request().postDataJSON();
    route.fulfill({ json: EXTRACT_REPORT });
  });
  let exportUrl = '';
  await page.route('**/api/v1/extractions/*/export**', (route) => {
    exportUrl = route.request().url();
    route.fulfill({ status: 200, contentType: 'text/csv', body: 'field,value\nvendor,Acme Supply Co.\n' });
  });

  await page.goto('/');
  await page.getByRole('button', { name: 'invoice.pdf ready · 2 PP' }).click();
  await page.getByRole('button', { name: 'extract', exact: true }).click();

  await page.getByRole('button', { name: 'CONTRACT' }).click();
  await page.getByRole('button', { name: 'RUN EXTRACTION' }).click();

  await expect(page.getByText('Acme Supply Co.', { exact: true })).toBeVisible();
  await expect(page.getByText('QUOTE NOT VERIFIED IN DOCUMENT · TREAT AS LOW TRUST')).toBeVisible();
  expect(extractPayload).toEqual({ preset: 'contract', name: 'contract' });

  await page.getByRole('button', { name: 'P.1' }).click();
  await page.getByRole('button', { name: 'EXPORT CSV' }).click();
  await expect.poll(() => exportUrl).toContain('/api/v1/extractions/ext-1/export?format=csv');
});

test('compare report exports markdown from the report already on screen', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) => route.fulfill({ json: { access_token: 'test-token' } }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [DOC_ONE, DOC_TWO] }));
  await page.route('**/api/v1/documents/*/pages', (route) => {
    const id = route.request().url().split('/documents/')[1].split('/')[0];
    route.fulfill({ json: PAGES[id] ?? [] });
  });
  await page.route('**/api/v1/documents/*/file', (route) => route.fulfill({ status: 404, json: {} }));

  const report = {
    doc_a: { id: 'doc-1', name: 'invoice.pdf', page_count: 2 },
    doc_b: { id: 'doc-2', name: 'contract.pdf', page_count: 1 },
    topic: 'termination notice',
    summary: 'Both files name the same vendor.',
    counts: { contradiction: 0, aligned: 1, unique_a: 0, unique_b: 0 },
    comparisons: [
      {
        topic: 'Notice period',
        status: 'aligned',
        explanation: 'Both specify 30 days.',
        source_a: { document_id: 'doc-1', document_name: 'invoice.pdf', page: 2, quote: '30 days notice' },
        source_b: { document_id: 'doc-2', document_name: 'contract.pdf', page: 1, quote: 'Termination: 30 days notice.' },
      },
    ],
  };
  await page.route('**/api/v1/compare', (route) => route.fulfill({ json: report }));

  let exportPayload: any = null;
  await page.route('**/api/v1/compare/export', (route) => {
    exportPayload = route.request().postDataJSON();
    route.fulfill({ status: 200, contentType: 'text/markdown', body: '# Comparison: invoice.pdf vs contract.pdf\n' });
  });

  await page.goto('/');
  await page.getByRole('button', { name: 'invoice.pdf ready · 2 PP' }).click();
  await page.getByRole('button', { name: 'compare', exact: true }).click();
  await page.getByRole('button', { name: 'COMPARE DOCUMENTS' }).click();

  await expect(page.getByText('Both files name the same vendor.')).toBeVisible();
  await page.getByRole('button', { name: 'EXPORT MD' }).click();
  await expect.poll(() => exportPayload?.format).toBe('md');
  expect(exportPayload.comparisons[0].topic).toBe('Notice period');
});

test('outline aggregates sections across every project file', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) => route.fulfill({ json: { access_token: 'test-token' } }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [DOC_ONE, DOC_TWO] }));
  await page.route('**/api/v1/documents/*/pages', (route) => {
    const id = route.request().url().split('/documents/')[1].split('/')[0];
    route.fulfill({ json: PAGES[id] ?? [] });
  });
  await page.route('**/api/v1/documents/*/file', (route) => route.fulfill({ status: 404, json: {} }));
  await page.route('**/api/v1/collections', (route) =>
    route.fulfill({
      json: [
        {
          id: 'proj-1',
          name: 'Deal Pack',
          description: null,
          document_ids: ['doc-1', 'doc-2'],
          document_count: 2,
          created_at: '2026-12-04T00:00:00Z',
        },
      ],
    })
  );

  await page.goto('/');
  await page.getByRole('button', { name: 'Deal Pack (2)' }).click();
  await page.getByRole('button', { name: 'OPEN PROJECT WORKSPACE' }).click();
  await page.getByRole('button', { name: 'outline', exact: true }).click();

  await expect(page.getByRole('button', { name: 'ALL 2 FILES' })).toBeVisible();
  await page.getByRole('button', { name: 'ALL 2 FILES' }).click();

  await expect(page.getByText('SECTIONS (2) · ALL FILES')).toBeVisible();
  await expect(page.getByText('Services Agreement')).toBeVisible();
});
