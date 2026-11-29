import { test, expect } from '@playwright/test';

test('question bank shows uploaded questions with generated answers', async ({ page }) => {
  let uploads = 0;
  let generations = 0;
  const bank = {
    id: 'bank-1',
    name: 'questions.txt',
    source: 'uploaded',
    status: 'ready',
    item_count: 1,
    items: [{
      question: 'What is the invoice total?',
      answer: 'The total is $250.00 [1].',
      headline: 'Invoice total',
      citations: [{ n: 1, page_start: 1 }],
      grounding: { supported: 1, total: 1 },
      status: 'done',
    }],
  };

  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({ json: [{ id: 'doc-1', name: 'bank.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }] })
  );
  await page.route('**/api/v1/documents/doc-1/pages', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/documents/doc-1/file', (route) => route.fulfill({ status: 404, json: {} }));
  await page.route('**/api/v1/documents/doc-1/question-bank', (route) => {
    if (route.request().method() === 'GET') return route.fulfill({ json: [bank] });
    return route.continue();
  });
  await page.route('**/api/v1/documents/doc-1/question-bank/upload', (route) => {
    uploads += 1;
    route.fulfill({ json: { id: 'bank-1', status: 'processing', count: 1 } });
  });
  await page.route('**/api/v1/documents/doc-1/question-bank/generate', (route) => {
    generations += 1;
    route.fulfill({ json: { id: 'bank-2', status: 'processing', count: 10 } });
  });

  await page.goto('/');
  await page.getByRole('button', { name: 'bank.pdf ready · 1 PP' }).click();
  await page.getByRole('button', { name: 'BANK' }).click();

  await expect(page.getByText('What is the invoice total?')).toBeVisible();
  await expect(page.getByText('The total is $250.00 [1].')).toBeVisible();
  await expect(page.locator('article').getByText('P.1')).toBeVisible();

  await page.locator('input[type=file]').setInputFiles({
    name: 'questions.txt', mimeType: 'text/plain', buffer: Buffer.from('What is the invoice total?\n'),
  });
  await page.getByRole('button', { name: 'QUESTIONS FROM PDF' }).click();
  expect(uploads).toBe(1);
  expect(generations).toBe(1);
});
