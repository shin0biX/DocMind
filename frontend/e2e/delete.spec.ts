import { test, expect } from '@playwright/test';

test('deletes an uploaded document after confirmation', async ({ page }) => {
  let docs = [{ id: 'doc-1', name: 'delete-me.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }];

  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({ json: docs })
  );
  await page.route('**/api/v1/documents/doc-1', (route) => {
    if (route.request().method() !== 'DELETE') return route.continue();
    docs = [];
    route.fulfill({ json: { ok: true } });
  });

  await page.goto('/');
  await expect(page.getByText('delete-me.pdf')).toBeVisible();

  await page.getByRole('button', { name: 'Delete delete-me.pdf' }).click();
  await expect(page.getByText('DELETE delete-me.pdf?')).toBeVisible();
  await page.getByRole('button', { name: 'CONFIRM DELETE' }).click();

  await expect(page.getByText('NO DOCUMENTS YET')).toBeVisible();
});
