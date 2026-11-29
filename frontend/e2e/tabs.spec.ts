import { test, expect } from '@playwright/test';

test('summary keeps running when switching tabs', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({ json: [{ id: 'doc-1', name: 'tabs.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }] })
  );
  await page.route('**/api/v1/documents/doc-1/pages', (route) =>
    route.fulfill({ json: [{ page_no: 1, text: 'Page text.', width: 595, height: 842 }] })
  );
  await page.route('**/api/v1/documents/doc-1/summarize', async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 700));
    route.fulfill({ json: { result: { tldr: 'PERSISTED SUMMARY', key_points: [], action_items: [] } } });
  });

  await page.goto('/');
  await page.getByRole('button', { name: 'tabs.pdf ready · 1 PP' }).click();
  await page.getByRole('button', { name: 'SUMMARY' }).click();
  await page.getByRole('button', { name: 'SUMMARIZE' }).click();
  await expect(page.getByText('SUMMARIZING DOCUMENT')).toBeVisible();
  await page.getByRole('button', { name: 'ASK' }).click();
  await expect(page.getByText('PERSISTED SUMMARY')).toHaveCount(0);
  await page.getByRole('button', { name: 'SUMMARY' }).click();

  await expect(page.getByText('PERSISTED SUMMARY')).toBeVisible({ timeout: 5000 });
});
