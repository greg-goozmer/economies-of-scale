import { test, expect } from '@playwright/test';

const demo = 'http://127.0.0.1:4174/economies-of-scale-frontend/';
test('Pages: no API, responsive columns, filter return, offline reload and video ranges', async ({ browser }) => {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await context.newPage();
  const errors: string[] = [], api: string[] = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (/\/api\//.test(r.url())) api.push(r.url()); });
  await page.goto(demo);
  await expect(page.getByText('Найдено: 6')).toBeVisible();
  await expect(page.locator('.cost-app-controls')).toBeEnabled();
  await page.waitForFunction(() => [...document.querySelectorAll<HTMLImageElement>('.cost-card img')].every(img => img.complete && img.naturalWidth > 0));
  for (const [width, columns] of [[320, 2], [390, 2], [820, 3], [1280, 4]]) {
    await page.setViewportSize({ width, height: 844 });
    expect(await page.locator('.cost-grid').evaluate(el => getComputedStyle(el).gridTemplateColumns.split(' ').length)).toBe(columns);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByLabel('Код издержки от', { exact: true }).fill('25');
  await page.getByLabel('Код издержки до', { exact: true }).fill('26');
  await page.getByRole('button', { name: 'Применить', exact: true }).click();
  await expect(page.getByText('Найдено: 2')).toBeVisible();
  await page.locator('.cost-card').first().click();
  await expect(page.getByRole('heading', { name: 'Аренда кофемашины' })).toBeVisible();
  await page.getByRole('button', { name: 'Плитка', exact: true }).click();
  await expect(page.getByLabel('Код издержки от', { exact: true })).toHaveValue('25');
  await expect(page.getByText('Найдено: 2')).toBeVisible();
  await page.evaluate(async () => { await navigator.serviceWorker.ready; if (!navigator.serviceWorker.controller) await new Promise<void>(r => navigator.serviceWorker.addEventListener('controllerchange', () => r(), { once: true })); });
  await context.setOffline(true);
  await page.reload();
  await expect(page.getByText('Найдено: 6')).toBeVisible();
  await page.locator('.cost-card').first().click();
  await expect(page.locator('video')).toBeVisible();
  expect(await page.evaluate(async () => { const r = await fetch(new URL('media/coffee_machine_rental.mp4', document.baseURI), {headers:{Range:'bytes=0-99'}}); return [r.status, (await r.arrayBuffer()).byteLength]; })).toEqual([206, 100]);
  expect(api).toEqual([]);
  expect(errors).toEqual([]);
  await context.close();
});
