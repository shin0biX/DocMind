import { test, expect } from '@playwright/test';

test('a verification link confirms the email and opens the account panel', async ({ page }) => {
  let verifiedBody: any = null;
  await page.route('**/api/v1/auth/verify', (route) => {
    verifiedBody = route.request().postDataJSON();
    route.fulfill({ json: { ok: true, email: 'reader@example.com' } });
  });
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'guest-token' } })
  );
  await page.route('**/api/v1/usage', (route) =>
    route.fulfill({
      json: {
        today_usd: 0,
        daily_cap_usd: 2,
        is_guest: false,
        email: 'reader@example.com',
        email_verified: true,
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

  await page.goto('/?verify=from-the-email');
  await expect(page.getByRole('dialog', { name: 'Account' })).toBeVisible();
  await expect(page.getByText('EMAIL CONFIRMED · PASSWORD RESET CAN NOW REACH YOU')).toBeVisible();
  await expect(page.getByText('EMAIL VERIFIED', { exact: true })).toBeVisible();
  await expect(page.getByText('SIGNED IN AS')).toBeVisible();
  expect(verifiedBody).toEqual({ token: 'from-the-email' });
  await expect
    .poll(() => new URL(page.url()).searchParams.get('verify'))
    .toBeNull();
});

test('the account panel offers a verification link when the email is unverified', async ({ page }) => {
  let requested = false;
  await page.route('**/api/v1/auth/verify/request', (route) => {
    requested = true;
    route.fulfill({ json: { ok: true, already_verified: false, sent: true } });
  });
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'guest-token' } })
  );
  await page.route('**/api/v1/usage', (route) =>
    route.fulfill({
      json: {
        today_usd: 0,
        daily_cap_usd: 2,
        is_guest: false,
        email: 'reader@example.com',
        email_verified: false,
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
  await page.getByRole('button', { name: 'ACCOUNT' }).click();
  await expect(page.getByText('EMAIL NOT VERIFIED')).toBeVisible();
  await page.getByRole('button', { name: 'VERIFY EMAIL' }).click();
  await expect(page.getByText('CHECK YOUR INBOX FOR THE VERIFICATION LINK')).toBeVisible();
  expect(requested).toBe(true);
});
