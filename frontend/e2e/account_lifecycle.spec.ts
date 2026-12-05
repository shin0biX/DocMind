import { test, expect } from '@playwright/test';

const usage = (verified: boolean) => ({
  today_usd: 0,
  daily_cap_usd: 2,
  is_guest: false,
  email: 'reader@example.com',
  email_verified: verified,
  tokens_today: 0,
  by_kind: {},
  max_upload_mb: 100,
  account_max_upload_mb: 100,
  max_pages: 300,
});

const settings = {
  provider: 'opencode-go',
  chat_model: 'glm-5.3-flash',
  fast_model: 'glm-5.3-flash',
  vision_model: 'glm-5.3-flash',
  is_custom: false,
  has_custom_key: false,
  key_hint: null,
  providers: [],
};

test('deleting an account asks twice, then starts a fresh guest session', async ({ page }) => {
  const calls: string[] = [];
  await page.route('**/api/v1/auth/guest', (route) => {
    calls.push('guest');
    route.fulfill({ json: { access_token: 'guest-token' } });
  });
  await page.route('**/api/v1/auth/me', (route) => {
    calls.push(`delete:${route.request().method()}`);
    route.fulfill({ json: { ok: true, documents_removed: 3 } });
  });
  await page.route('**/api/v1/usage', (route) => route.fulfill({ json: usage(true) }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/collections', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/models/settings', (route) => route.fulfill({ json: settings }));

  await page.goto('/');
  await page.getByRole('button', { name: 'ACCOUNT' }).click();
  await page.getByRole('button', { name: 'DELETE ACCOUNT' }).click();
  await expect(page.getByText('CANNOT BE UNDONE', { exact: false })).toBeVisible();

  // Backing out first proves the confirmation is not just decoration.
  await page.getByRole('button', { name: 'KEEP MY ACCOUNT' }).click();
  await expect(page.getByRole('button', { name: 'DELETE ACCOUNT' })).toBeVisible();
  expect(calls).not.toContain('delete:DELETE');

  await page.getByRole('button', { name: 'DELETE ACCOUNT' }).click();
  await page.getByRole('button', { name: 'DELETE EVERYTHING' }).click();
  await expect(page.getByRole('dialog', { name: 'Account' })).toHaveCount(0);
  expect(calls).toContain('delete:DELETE');
  expect(calls).toContain('guest');
  await expect(page.locator('body')).not.toContainText('DELETE EVERYTHING');
});

test('the account panel exports data as a downloaded file', async ({ page }) => {
  let exported = false;
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'guest-token' } })
  );
  await page.route('**/api/v1/auth/me/export', (route) => {
    exported = true;
    route.fulfill({
      json: { account: { email: 'reader@example.com' }, documents: [], conversations: [] },
      headers: { 'Content-Disposition': 'attachment; filename="docmind-account-export.json"' },
    });
  });
  await page.route('**/api/v1/usage', (route) => route.fulfill({ json: usage(true) }));
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/collections', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/models/settings', (route) => route.fulfill({ json: settings }));

  await page.goto('/');
  await page.getByRole('button', { name: 'ACCOUNT' }).click();
  await page.getByRole('button', { name: 'EXPORT MY DATA' }).click();

  await expect(page.getByText('EXPORT DOWNLOADED', { exact: false })).toBeVisible();
  expect(exported).toBe(true);
});
