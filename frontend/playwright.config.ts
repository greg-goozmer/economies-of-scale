import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  workers: 1,
  timeout: 60000,
  use: { baseURL: process.env.COSTS_TEST_URL || 'http://127.0.0.1:3000', ignoreHTTPSErrors: process.env.COSTS_TEST_URL?.startsWith('https:') || false, channel: 'chrome', headless: true, viewport: { width: 1100, height: 850 } },
  outputDir: 'test-results',
});
