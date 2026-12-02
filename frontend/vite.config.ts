import { defineConfig } from 'vitest/config';
import { loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync } from 'node:fs';

export default defineConfig(({ mode }) => ({
  base: loadEnv(mode, process.cwd(), '').VITE_COSTS_BASE || '/',
  plugins: [react()],
  server: {
    port: process.env.COSTS_HTTPS === '1' ? 3443 : 3000, strictPort: true, host: process.env.COSTS_HTTPS === '1' ? '0.0.0.0' : '127.0.0.1',
    https: process.env.COSTS_HTTPS === '1' ? { pfx: readFileSync('.certs/costs-server.pfx'), passphrase: readFileSync('.certs/password.txt', 'utf8').trim() } : undefined,
    proxy: {
      '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/s3': { target: 'http://127.0.0.1:9000', changeOrigin: true, rewrite: path => path.replace(/^\/s3/, '') },
    },
  },
  preview: { port: 4173, strictPort: true, host: '127.0.0.1' },
  test: { environment: 'jsdom', setupFiles: './src/tests/setup.ts', css: false, include: ['src/tests/**/*.test.{ts,tsx}'] },
}));
