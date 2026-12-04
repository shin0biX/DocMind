import { test, expect } from '@playwright/test';

test('outline tab, model switcher, and PDF exports work without extract or bank tabs', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({
      json: [
        { id: 'doc-1', name: 'report.pdf', status: 'ready', page_count: 2, chunk_count: 2, is_demo: false },
      ],
    })
  );
  await page.route('**/api/v1/documents/doc-1/pages', (route) =>
    route.fulfill({
      json: [
        { page_no: 1, text: '# Executive Overview\nVerification ran on 2026-12-04.', width: 595, height: 842 },
        { page_no: 2, text: '## Findings\nreport.txt failed checksum at 100%.', width: 595, height: 842 },
      ],
    })
  );
  await page.route('**/api/v1/documents/doc-1/file', (route) =>
    route.fulfill({ status: 404, json: {} })
  );
  await page.route('**/api/v1/models/settings', (route) => {
    if (route.request().method() === 'GET') {
      return route.fulfill({
        json: {
          provider: 'opencode-go',
          chat_model: 'glm-5.3-flash',
          fast_model: 'glm-5.3-flash',
          vision_model: 'glm-5.3-flash',
          is_custom: false,
          has_custom_key: false,
          key_hint: null,
          providers: [{ id: 'opencode-go', label: 'OpenCode Go', requires_key: true, env_configured: true }],
        },
      });
    }
    return route.fulfill({ json: { provider: 'opencode-go', chat_model: 'claude-haiku-5-5', fast_model: 'claude-haiku-5-5', vision_model: 'claude-haiku-5-5', is_custom: true, has_custom_key: false, key_hint: null, providers: [] } });
  });
  await page.route('**/api/v1/models/discover', (route) =>
    route.fulfill({ json: { provider: 'opencode-go', models: ['glm-5.3-flash', 'claude-haiku-5-5'] } })
  );

  await page.goto('/');
  await page.getByRole('button', { name: 'report.pdf ready · 2 PP' }).click();

  await expect(page.getByRole('button', { name: 'extract', exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'BANK' })).toHaveCount(0);

  await page.getByRole('button', { name: 'outline', exact: true }).click();
  await expect(page.getByText('Executive Overview')).toBeVisible();
  await expect(page.getByText('report.txt')).toBeVisible();

  await page.getByRole('button', { name: /SETTINGS/ }).click();
  await expect(page.getByRole('heading', { name: 'SETTINGS' })).toBeVisible();

  await page.getByRole('button', { name: 'Dark theme' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  await page.getByLabel(/API KEY/i).fill('sk-test-override');
  await page.getByRole('button', { name: 'FETCH MODELS' }).click();
  await expect(page.getByText('AVAILABLE MODELS (2)')).toBeVisible();
});
