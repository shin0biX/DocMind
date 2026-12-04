import { test, expect } from '@playwright/test';

const PDF_BASE64 = 'JVBERi0xLjMKJZOMi54gUmVwb3J0TGFiIEdlbmVyYXRlZCBQREYgZG9jdW1lbnQgKG9wZW5zb3VyY2UpCjEgMCBvYmoKPDwKL0YxIDIgMCBSCj4+CmVuZG9iagoyIDAgb2JqCjw8Ci9CYXNlRm9udCAvSGVsdmV0aWNhIC9FbmNvZGluZyAvV2luQW5zaUVuY29kaW5nIC9OYW1lIC9GMSAvU3VidHlwZSAvVHlwZTEgL1R5cGUgL0ZvbnQKPj4KZW5kb2JqCjMgMCBvYmoKPDwKL0NvbnRlbnRzIDcgMCBSIC9NZWRpYUJveCBbIDAgMCA1OTUuMjc1NiA4NDEuODg5OCBdIC9QYXJlbnQgNiAwIFIgL1Jlc291cmNlcyA8PAovRm9udCAxIDAgUiAvUHJvY1NldCBbIC9QREYgL1RleHQgL0ltYWdlQiAvSW1hZ2VDIC9JbWFnZUkgXQo+PiAvUm90YXRlIDAgL1RyYW5zIDw8Cgo+PiAKICAvVHlwZSAvUGFnZQo+PgplbmRvYmoKNCAwIG9iago8PAovUGFnZU1vZGUgL1VzZU5vbmUgL1BhZ2VzIDYgMCBSIC9UeXBlIC9DYXRhbG9nCj4+CmVuZG9iago1IDAgb2JqCjw8Ci9BdXRob3IgKGFub255bW91cykgL0NyZWF0aW9uRGF0ZSAoRDoyMDI2MTEyOTE2NDY1NyswNScwMCcpIC9DcmVhdG9yIChhbm9ueW1vdXMpIC9LZXl3b3JkcyAoKSAvTW9kRGF0ZSAoRDoyMDI2MTEyOTE2NDY1NyswNScwMCcpIC9Qcm9kdWNlciAoUmVwb3J0TGFiIFBERiBMaWJyYXJ5IC0gXChvcGVuc291cmNlXCkpIAogIC9TdWJqZWN0ICh1bnNwZWNpZmllZCkgL1RpdGxlICh1bnRpdGxlZCkgL1RyYXBwZWQgL0ZhbHNlCj4+CmVuZG9iago2IDAgb2JqCjw8Ci9Db3VudCAxIC9LaWRzIFsgMyAwIFIgXSAvVHlwZSAvUGFnZXMKPj4KZW5kb2JqCjcgMCBvYmoKPDwKL0ZpbHRlciBbIC9BU0NJSTg1RGVjb2RlIC9GbGF0ZURlY29kZSBdIC9MZW5ndGggMTQyCj4+CnN0cmVhbQpHYXBRaDBFPUYsMFVcSDNUXHBOWVReUUtrP3RjPklQLDtXI1UxXjIzaWhQRU1fP0NXNEtJU2k8IVs3YCNPQl9xdVFpKENPYmUrWEQhI0lTSllmdFZmZTA5VS5lRF8qOEtvZGo+JjFwUyhBc08hVnJeRTc+UjxhV0xAI1k+SGwpQXUiPXFuSUhtUURlZn4+ZW5kc3RyZWFtCmVuZG9iagp4cmVmCjAgOAowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwNjEgMDAwMDAgbiAKMDAwMDAwMDA5MiAwMDAwMCBuIAowMDAwMDAwMTk5IDAwMDAwIG4gCjAwMDAwMDA0MDIgMDAwMDAgbiAKMDAwMDAwMDQ3MCAwMDAwMCBuIAowMDAwMDAwNzMxIDAwMDAwIG4gCjAwMDAwMDA3OTAgMDAwMDAgbiAKdHJhaWxlcgo8PAovSUQgCls8YWQ0MzVjYjdiMGZlMjQ5NzY2YzRlYzMyNzBkNmNjMDk+PGFkNDM1Y2I3YjBmZTI0OTc2NmM0ZWMzMjcwZDZjYzA5Pl0KJSBSZXBvcnRMYWIgZ2VuZXJhdGVkIFBERiBkb2N1bWVudCAtLSBkaWdlc3QgKG9wZW5zb3VyY2UpCgovSW5mbyA1IDAgUgovUm9vdCA0IDAgUgovU2l6ZSA4Cj4+CnN0YXJ0eHJlZgoxMDIyCiUlRU9GCg==';

test('viewer renders the original PDF canvas instead of extracted text', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({ json: [{ id: 'pdf-1', name: 'original.pdf', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }] })
  );
  await page.route('**/api/v1/documents/pdf-1/pages', (route) =>
    route.fulfill({ json: [{ page_no: 1, text: 'Extracted text should not replace the PDF.', width: 595, height: 842 }] })
  );
  await page.route('**/api/v1/documents/pdf-1/file', (route) =>
    route.fulfill({ status: 200, contentType: 'application/pdf', body: Buffer.from(PDF_BASE64, 'base64') })
  );

  await page.goto('/');
  await page.getByRole('button', { name: 'original.pdf ready · 1 PP' }).click();

  const canvas = page.locator('canvas[aria-label="PDF page 1"]');
  await expect(canvas).toBeVisible();
  await expect.poll(() => canvas.evaluate((el) => (el as HTMLCanvasElement).width)).toBeGreaterThan(0);
  await expect(page.getByText('Extracted text should not replace the PDF.')).toHaveCount(0);

  await page.getByRole('button', { name: 'Back to library' }).click();
  await expect(page.getByRole('heading', { name: 'Your files' })).toBeVisible();
});

test('viewer renders visual 16:9 slides for PPTX instead of raw text only', async ({ page }) => {
  await page.route('**/api/v1/auth/guest', (route) =>
    route.fulfill({ json: { access_token: 'test-token' } })
  );
  await page.route('**/api/v1/documents', (route) =>
    route.fulfill({
      json: [{ id: 'ppt-1', name: 'pitch.pptx', status: 'ready', page_count: 1, chunk_count: 1, is_demo: false }],
    })
  );
  await page.route('**/api/v1/documents/ppt-1/pages', (route) =>
    route.fulfill({
      json: [{ page_no: 1, text: '## Slide 1: Q4 Strategy\n\nExpand enterprise.', width: null, height: null }],
    })
  );
  await page.route('**/api/v1/documents/ppt-1/file', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
      body: Buffer.from('PK'),
    })
  );
  await page.route('**/api/v1/documents/ppt-1/preview', (route) =>
    route.fulfill({ status: 204, body: '' })
  );
  await page.route('**/api/v1/documents/ppt-1/slides', (route) =>
    route.fulfill({
      json: {
        aspect_ratio: 1.7778,
        source: 'pptx',
        slides: [
          {
            slide_no: 1,
            bg_color: '#FFFFFF',
            title: 'Q4 Strategy',
            notes: 'Highlight enterprise growth.',
            elements: [
              {
                kind: 'text',
                role: 'title',
                x: 0.08,
                y: 0.08,
                w: 0.84,
                h: 0.16,
                paragraphs: [{ text: 'Q4 Strategy Visual Slide', level: 0, bold: true, font_pt: 28, align: 'left' }],
              },
            ],
          },
        ],
      },
    })
  );

  await page.goto('/');
  await page.getByRole('button', { name: 'pitch.pptx ready · 1 PP' }).click();
  await expect(page.getByText('Q4 Strategy Visual Slide')).toBeVisible();
  await expect(page.getByText('Highlight enterprise growth.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'SLIDE VIEW' })).toBeVisible();
  await page.getByRole('button', { name: 'RAW TEXT' }).click();
  await expect(page.getByText(/## Slide 1: Q4 Strategy/)).toBeVisible();
});
