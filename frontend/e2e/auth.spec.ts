import { test, expect } from '@playwright/test';

test('account modal shows the signed-in email and can sign out', async ({ page }) => {
  const calls: string[] = [];
  await page.route('**/api/v1/auth/guest', (route) => {
    calls.push('guest');
    route.fulfill({ json: { access_token: 'guest-token' } });
  });
  await page.route('**/api/v1/auth/logout', (route) => {
    calls.push('logout');
    route.fulfill({ json: { ok: true } });
  });
  await page.route('**/api/v1/usage', (route) =>
    route.fulfill({
      json: {
        today_usd: 0,
        daily_cap_usd: 2,
        is_guest: false,
        email: 'reader@example.com',
        tokens_today: 0,
        by_kind: {},
        max_upload_mb: 100,
        account_max_upload_mb: 100,
        max_pages: 300,
      },
    })
  );
  await page.route('**/api/v1/documents', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/collections', (route) => route.fulfill({ json: [] }));
  await page.route('**/api/v1/models/settings', (route) =>
    route.fulfill({
      json: {
        provider: 'opencode-go',
        chat_model: 'glm-5.3-flash',
        fast_model: 'glm-5.3-flash',
        vision_model: 'glm-5.3-flash',
        is_custom: false,
        has_custom_key: false,
        key_hint: null,
        providers: [],
      },
    })
  );

  await page.goto('/');
  await page.evaluate(() => localStorage.setItem('dm_access', 'signed-in-token'));

  await page.getByRole('button', { name: 'ACCOUNT' }).click();
  const dialog = page.getByRole('dialog', { name: 'Account' });
  await expect(dialog.getByText('SIGNED IN AS')).toBeVisible();
  await expect(dialog.getByText('reader@example.com')).toBeVisible();
  await expect(dialog.getByRole('button', { name: 'SIGN OUT' })).toBeVisible();
  await expect(dialog.getByRole('button', { name: 'REGISTER', exact: true })).toHaveCount(0);

  await dialog.getByRole('button', { name: 'SIGN OUT' }).click();
  await expect.poll(() => calls.slice(-2)).toEqual(['logout', 'guest']);
  await expect(page.getByRole('dialog', { name: 'Account' })).toHaveCount(0);
});
