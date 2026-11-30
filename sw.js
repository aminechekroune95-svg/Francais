// Service worker — Bac de français.
// Rôle : enregistrer l'interface de l'app sur le téléphone (elle s'ouvre alors sans réseau)
// et servir les audios téléchargés. Il ne touche qu'à ses propres caches (préfixe « bacfr- »).
const V = 'db1275b043';
const SHELL = 'bacfr-shell-' + V, AUDIO = 'bacfr-audio-v1', FONTS = 'bacfr-fonts-v1';
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./data/catalogue.json", "./data/ecrit/douai.json", "./data/oral/ma-boheme.json", "./data/oral/cabaret-vert.json", "./data/oral/dormeur-du-val.json", "./data/oral/une-charogne.json", "./data/oral/p2-presentation-douai.json"];
const FONT_CSS = "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;1,9..144,400&family=Inter:wght@400;500;600&display=swap";

async function cacheFonts() {
  const c = await caches.open(FONTS);
  const r = await fetch(FONT_CSS, { mode: 'cors' });
  if (!r.ok) return;
  await c.put(FONT_CSS, r.clone());
  const css = await r.text();
  const urls = [...css.matchAll(/url\((https:[^)]+)\)/g)].map(m => m[1]);
  await Promise.all(urls.map(u => c.match(u).then(hit => hit || fetch(u, { mode: 'cors' }).then(x => x.ok && c.put(u, x))).catch(() => {})));
}

self.addEventListener('install', e => {
  // Si une seule pièce de l'interface manque, l'installation échoue et l'ancienne version reste en place.
  e.waitUntil((async () => {
    const c = await caches.open(SHELL);
    await c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })));
    try { await cacheFonts(); } catch (err) {}
    await self.skipWaiting();
  })());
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

// Interface et données : d'abord la copie enregistrée (ouverture instantanée, même sans réseau),
// sinon le réseau. Une nouvelle version du site installe un nouveau service worker, et l'app propose de recharger.
async function shellFirst(req) {
  const c = await caches.open(SHELL);
  let hit = await c.match(req, { ignoreSearch: true });
  if (!hit && req.mode === 'navigate') hit = await c.match('./index.html');
  if (hit) return hit;
  try {
    const r = await fetch(req);
    if (r.ok && r.type === 'basic') c.put(req, r.clone()).catch(() => {});
    return r;
  } catch (err) {
    return Response.error();
  }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === 'https://fonts.googleapis.com' || url.origin === 'https://fonts.gstatic.com') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req.url);
      if (hit) return hit;
      try { const r = await fetch(req); if (r.ok || r.type === 'opaque') c.put(req.url, r.clone()).catch(() => {}); return r; }
      catch (err) { return Response.error(); }
    }));
    return;
  }
  if (url.origin !== location.origin) return;
  if (url.pathname.endsWith('.mp3')) { e.respondWith(fromAudioCache(req, url)); return; }
  e.respondWith(shellFirst(req));
});
