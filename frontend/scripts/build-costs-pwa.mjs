import { readdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

async function files(dir) {
  const entries = await readdir(dir, { withFileTypes: true });
  return (await Promise.all(entries.map(e => e.isDirectory() ? files(join(dir, e.name)) : join(dir, e.name)))).flat();
}
const paths = (await files('dist')).filter(p => !p.endsWith('costs-sw.js')).sort();
const hash = createHash('sha256');
for (const path of paths) hash.update(await readFile(path));
const version = hash.digest('hex').slice(0, 16);
const assets = paths.map(p => './' + p.replaceAll('\\', '/').replace(/^dist\//, ''));
await writeFile('dist/.nojekyll', '');
await writeFile('dist/costs-sw.js', `
const CACHE = 'costs-${version}';
const BASE = new URL('./', self.location).pathname;
const ASSETS = ${JSON.stringify(assets)};
self.addEventListener('install', event => event.waitUntil(
  caches.open(CACHE).then(cache => cache.addAll(ASSETS)).then(() => self.skipWaiting())
));
self.addEventListener('activate', event => event.waitUntil(
  caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('costs-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
));
self.addEventListener('fetch', event => {
  const request = event.request, url = new URL(request.url);
  // Never cache private API responses, cookie sessions or MinIO uploads.
  if (request.method !== 'GET' || url.origin !== self.location.origin || !url.pathname.startsWith(BASE) ||
      url.pathname.startsWith('/api/') || url.pathname.startsWith('/s3/')) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(url.pathname);
    if (cached) {
      const range = request.headers.get('range');
      if (range) {
        const match = /^bytes=(\\d*)-(\\d*)$/.exec(range);
        if (match) {
          const bytes = await cached.arrayBuffer(), size = bytes.byteLength;
          const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
          const end = match[1] && match[2] ? Math.min(Number(match[2]), size - 1) : size - 1;
          if (start > end || start >= size) return new Response(null, {status:416,headers:{'Content-Range':'bytes */'+size}});
          return new Response(bytes.slice(start, end + 1), {status:206,headers:{
            'Content-Type':cached.headers.get('Content-Type') || 'application/octet-stream',
            'Content-Range':'bytes '+start+'-'+end+'/'+size,'Content-Length':String(end-start+1),'Accept-Ranges':'bytes'
          }});
        }
      }
      return cached;
    }
    try { return await fetch(request); }
    catch (error) {
      if (request.mode === 'navigate') return await cache.match(BASE+'index.html') || Response.error();
      throw error;
    }
  })());
});
`);
console.log('PWA: precached', assets.length, 'files; cache', version);
