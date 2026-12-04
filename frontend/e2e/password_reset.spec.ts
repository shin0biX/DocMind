import { test, expect } from '@playwright/test';

test('forgot-password flow requests a token and sets a new password', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'guest-token' } })
  );
  await page.route('**/api/v1/usage', (route) =>
    route.fulfill({
      json: {
        today_usd: 0,
        daily_cap_usd: 0.25,
        is_guest: true,
        email: null,
        tokens_today: 0,
        by_kind: {},
        max_upload_mb: 50,
        account_max_upload_mb: 100,
        max_pages: 100,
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

  let forgotBody: any = null;
  await page.route('**/api/v1/auth/password/forgot', (route) => {
    forgotBody = route.request().postDataJSON();
    route.fulfill({ json: { ok: true, delivered: false, reset_token: 'reset-token-xyz' } });
  });
  let resetBody: any = null;
  await page.route('**/api/v1/auth/password/reset', (route) => {
    resetBody = route.request().postDataJSON();
    route.fulfill({ json: { access_token: 'fresh-token', email: 'reader@example.com' } });
  });

  await page.goto('/');
  await page.getByRole('button', { name: 'ACCOUNT' }).click();
  await page.getByRole('button', { name: 'FORGOT PASSWORD?' }).click();
  await page.locator('#auth-email').fill('reader@example.com');
  await page.getByRole('button', { name: 'SEND RESET LINK' }).click();

  await expect(page.getByRole('heading', { name: 'NEW PASSWORD' })).toBeVisible();
  expect(forgotBody).toEqual({ email: 'reader@example.com' });

  await page.locator('#auth-password').fill('brand-new-pass');
  await page.locator('#auth-confirm').fill('does-not-match');
  await page.getByRole('button', { name: 'SET NEW PASSWORD' }).click();
  await expect(page.getByText('PASSWORDS DO NOT MATCH')).toBeVisible();

  await page.locator('#auth-confirm').fill('brand-new-pass');
  await page.getByRole('button', { name: 'SET NEW PASSWORD' }).click();

  await expect(page.getByRole('dialog', { name: 'Account' })).toHaveCount(0);
  expect(resetBody).toEqual({ token: 'reset-token-xyz', password: 'brand-new-pass' });
  expect(await page.evaluate(() => localStorage.getItem('dm_access'))).toBe('fresh-token');
});

test('a reset link in the URL opens the new-password form directly', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'guest-token' } })
  );
  await page.route('**/api/v1/usage', (route) =>
    route.fulfill({
      json: {
        today_usd: 0,
        daily_cap_usd: 0.25,
        is_guest: true,
        email: null,
        tokens_today: 0,
        by_kind: {},
        max_upload_mb: 50,
        account_max_upload_mb: 100,
        max_pages: 100,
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

  let resetBody: any = null;
  await page.route('**/api/v1/auth/password/reset', (route) => {
    resetBody = route.request().postDataJSON();
    route.fulfill({ json: { access_token: 'fresh-token', email: 'reader@example.com' } });
  });

  await page.goto('/?reset=from-email-token');
  await expect(page.getByRole('heading', { name: 'NEW PASSWORD' })).toBeVisible();
  await page.locator('#auth-password').fill('brand-new-pass');
  await page.locator('#auth-confirm').fill('brand-new-pass');
  await page.getByRole('button', { name: 'SET NEW PASSWORD' }).click();

  await expect(page.getByRole('dialog', { name: 'Account' })).toHaveCount(0);
  expect(resetBody).toEqual({ token: 'from-email-token', password: 'brand-new-pass' });
});
