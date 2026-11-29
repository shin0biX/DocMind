import { test, expect } from '@playwright/test';

test('refreshes a stale guest token and uploads a PDF', async ({ page }) => {
  let guestCalls = 0;
  let documentLists = 0;
  let uploads = 0;
  let docs: unknown[] = [];

  await page.addInitScript(() => localStorage.setItem('dm_access', 'stale.token.value'));
  await page.route('**/api/v1/auth/guest', (route) => {
    guestCalls += 1;
    route.fulfill({ json: { access_token: 'fresh.token.value' } });
  });
  await page.route('**/api/v1/documents/doc-1/pages', (route) =>
    route.fulfill({ json: [] })
  );
  await page.route('**/api/v1/documents/doc-1/file', (route) =>
    route.fulfill({ status: 404, json: { detail: 'Not found' } })
  );
  await page.route('**/api/v1/documents', (route) => {
    if (route.request().method() === 'GET') {
      documentLists += 1;
      if (documentLists === 1) return route.fulfill({ status: 401, json: { detail: 'Not authenticated' } });
      return route.fulfill({ json: docs });
    }
    uploads += 1;
    if (uploads === 1) return route.fulfill({ status: 401, json: { detail: 'Not authenticated' } });
    docs = [{ id: 'doc-1', name: 'retry.pdf', status: 'ready', page_count: 1, chunk_count: 1 }];
    return route.fulfill({ json: docs });
  });

  await page.goto('/');
  await expect(page.getByText('LIBRARY · 0 FILES')).toBeVisible();

  await page.locator('input[type=file]').setInputFiles({
    name: 'retry.pdf',
    mimeType: 'application/pdf',
    buffer: Buffer.from('%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF'),
  });

  await expect(page.getByText('retry.pdf')).toBeVisible();
  await page.getByRole('button', { name: 'Open retry.pdf' }).click();
  await expect(page.getByRole('button', { name: 'ASK' })).toBeVisible();
  expect(guestCalls).toBeGreaterThan(0);
  expect(uploads).toBe(2);
});
