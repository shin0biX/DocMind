import { test, expect } from '@playwright/test';

// Happy path: first-visit demo replays, Page Map lights up, citation chip jumps to evidence.
test('guest sees demo answer with lit tiles and evidence highlight', async ({ page }) => {
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({ json: [{ id: 'demo-1', name: 'msa.pdf', status: 'ready', page_count: 12, chunk_count: 24, is_demo: true }] })
  );
  await page.route('**/api/v1/documents/demo-1/pages', (route) =>
    route.fulfill({ json: Array.from({ length: 12 }, (_, i) => ({
      page_no: i + 1, text: i === 5 ? 'Termination notice period: 30 days written notice.' : `Page ${i + 1} text.`,
      width: null, height: null,
    })) })
  );

  await page.goto('/');
  await expect(page.getByText('DOCMIND')).toBeVisible();
  await expect(page.getByRole('heading', { name: /30 DAYS/ })).toBeVisible({ timeout: 10000 });
  await expect(page.getByText('GROUNDED 1/1 CLAIMS')).toBeVisible();
  await expect(page.locator('button[aria-label="Page 6"]')).toHaveClass(/bg-evidence/);
});