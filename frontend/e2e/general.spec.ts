import { test, expect } from '@playwright/test';

test('general answers appear as plain chat without section stamps', async ({ page }) => {
  const events = [
    { event: 'status', data: { stage: 'general', message: 'Answering without document evidence' } },
    { event: 'token', data: { text: 'Hello! How can I help? ' } },
    { event: 'citations', data: { citations: [], grounding: { supported: 0, total: 0 } } },
    { event: 'usage', data: { tokens: 5, cost_usd: null, latency_ms: 12, headline: 'Ready to help', source: 'general' } },
    { event: 'done', data: { ok: true, general: true } },
  ];
  const body = events.map((e) => `event: ${e.event}\ndata: ${JSON.stringify(e.data)}\n\n`).join('');

  await page.route('**/api/v1/auth/guest', (route) => route.fulfill({ json: { access_token: 'test-token' } }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({
    json: [{ id: 'doc-1', name: 'general.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }],
  }));
  await page.route('**/api/v1/documents/doc-1/pages', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/documents/doc-1/file', (route) => route.fulfill({ status: 404, json: {} }));
  await page.route('**/api/v1/chat', (route) => route.fulfill({
    status: 200, contentType: 'text/event-stream', body,
  }));

  await page.goto('/');
  await page.getByRole('button', { name: 'general.pdf ready · 1 PP' }).click();
  await page.getByRole('textbox', { name: 'ASK THIS DOCUMENT' }).fill('hey');
  await page.getByRole('button', { name: 'RUN' }).click();

  await expect(page.getByText('Hello! How can I help?')).toBeVisible();
  await expect(page.getByText('GENERAL ANSWER · NOT FROM THIS DOCUMENT')).toHaveCount(0);
});
