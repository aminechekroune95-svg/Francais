// Service worker — Bac de français. Ne touche qu'à ses propres caches (préfixe « bacfr- »).
const V = '0889e28746';
const SHELL = 'bacfr-shell-' + V, AUDIO = 'bacfr-audio-v1', FONTS = 'bacfr-fonts-v1';
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./data/catalogue.json", "./data/ecrit/douai.json", "./data/oral/ma-boheme.json", "./data/oral/cabaret-vert.json", "./data/oral/dormeur-du-val.json", "./data/oral/une-charogne.json", "./data/oral/p2-presentation-douai.json"];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).catch(() => {}));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(ks => Promise.all(ks.filter(k => k.startsWith('bacfr-') && ![SHELL, AUDIO, FONTS].includes(k)).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

async function fromAudioCache(req, url) {
  const cache = await caches.open(AUDIO);
  const hit = await cache.match(url.pathname, { ignoreSearch: true });
  if (!hit) return fetch(req);
  const range = req.headers.get('range');
  if (!range) return hit;
  const buf = await hit.arrayBuffer();
  const m = /bytes=(\d*)-(\d*)/.exec(range) || [];
  let start = m[1] ? Number(m[1]) : 0;
  let end = m[2] ? Number(m[2]) : buf.byteLength - 1;
  if (!m[1] && m[2]) { start = buf.byteLength - Number(m[2]); end = buf.byteLength - 1; }
  end = Math.min(end, buf.byteLength - 1);
  return new Response(buf.slice(start, end + 1), {
    status: 206,
    headers: {
      'Content-Type': 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${buf.byteLength}`,
      'Content-Length': String(end - start + 1),
      'Accept-Ranges': 'bytes'
    }
  });
}

// Réseau d'abord (contenu toujours à jour), cache si le réseau est absent ou trop lent.
function networkFirst(req) {
  return caches.open(SHELL).then(c => new Promise(resolve => {
    let done = false;
    const fallback = async () => {
      const hit = await c.match(req, { ignoreSearch: true }) || (req.mode === 'navigate' ? await c.match('./index.html') : null);
      return hit;
    };
    const timer = setTimeout(async () => { const hit = await fallback(); if (hit && !done) { done = true; resolve(hit); } }, 3500);
    fetch(req).then(r => {
      if (r.ok && r.type === 'basic') { const copy = r.clone(); c.put(req, copy).catch(() => {}); }
      if (!done) { done = true; clearTimeout(timer); resolve(r); }
    }).catch(async () => {
      clearTimeout(timer); if (done) return;
      const hit = await fallback(); done = true; resolve(hit || Response.error());
    });
  }));
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === 'https://fonts.googleapis.com' || url.origin === 'https://fonts.gstatic.com') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req);
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()).catch(() => {}); return r; }).catch(() => hit);
      return hit || net;
    }));
    return;
  }
  if (url.origin !== location.origin) return;
  if (url.pathname.endsWith('.mp3')) { e.respondWith(fromAudioCache(req, url)); return; }
  e.respondWith(networkFirst(req));
});
