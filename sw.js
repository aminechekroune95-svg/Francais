// Service worker : interface complète hors-ligne, et déchiffrement des audios à la volée.
const V='765f2685', SHELL='bacfr-shell-'+V, AUDIO='bacfr-audio-v1', FILES=["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./d/04d9753623a1b5d9b953fcc1d48d3fae.bin", "./d/06676ce26ef7f57af47d9b1b1254f4e2.bin", "./d/0dfecb40f4790183fc9c55a1a3fecd20.bin", "./d/12e02c79f8034bd370c369b291843b78.bin", "./d/2af33956ffbfc45a82beba259e33fc90.bin", "./d/343b1a76909ae8d48d484641106e51c3.bin", "./d/4dc185f18b878194b50403f11aedf2c5.bin", "./d/505bbcfac169236428da1467c2bade5a.bin", "./d/56fec77fab6ba679d9ecdf5f42061e18.bin", "./d/5c47e1add62978864300d73a3df9478e.bin", "./d/687e7c46e1405519a05e51c5c0d5a00d.bin", "./d/74b3dc6426ca407145b1d779df811a8d.bin", "./d/839d817c0c77ac5c657d64ab485aeaca.bin", "./d/8f426a3f144199ca1e92601df45a9ab2.bin", "./d/af053964a159ed1a637a6815c5a1672b.bin", "./d/b0551e668ce0a21be2d58db8271805ea.bin", "./d/d155eb74a5af37a152206a62fdafa944.bin", "./d/db47d1d493476e97a3796179e250ccde.bin", "./d/df21e7f81813f257f00791799c1c02a5.bin", "./d/e24fc3b0d9f75be4077c6d23b808781c.bin", "./d/eef62020ef50f1bd2e8378b2a26e0d3e.bin", "./d/ef08b3bc3a4ba4facbcbdacf29642aa4.bin", "./d/f2919eb8ca505f79a23245a368ecf331.bin", "./d/fbf5dc5ee11bcce40e969f8ab21db95e.bin", "./d/ff8c6606a752c9283a9bf95e93c46d52.bin", "./polices/atkinson-i.woff2", "./polices/atkinson.woff2", "./polices/bitter-i.woff2", "./polices/bitter.woff2", "./polices/figtree.woff2", "./polices/hanken.woff2", "./polices/jetbrains.woff2", "./polices/literata-i.woff2", "./polices/literata.woff2", "./polices/newsreader-i.woff2", "./polices/newsreader.woff2", "./polices/plexsans-400-normal.woff2", "./polices/plexsans-600-normal.woff2", "./polices/plexserif-400-italic.woff2", "./polices/plexserif-400-normal.woff2", "./polices/plexserif-600-normal.woff2", "./polices/schibsted.woff2", "./polices/spectral-400-italic.woff2", "./polices/spectral-400-normal.woff2", "./polices/spectral-600-normal.woff2", "./polices/stix-400-italic.woff2", "./polices/stix-400-normal.woff2", "./polices/stix-600-normal.woff2"];
self.addEventListener('install',e=>e.waitUntil((async()=>{ const c=await caches.open(SHELL); await c.addAll(FILES.map(f=>new Request(f,{cache:'reload'}))); await self.skipWaiting(); })()));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('bacfr-')&&k!==SHELL&&k!==AUDIO).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
function cles(){ return new Promise(ok=>{ const r=indexedDB.open('bacfr',1); r.onupgradeneeded=()=>r.result.createObjectStore('k'); r.onerror=()=>ok(null); r.onsuccess=()=>{ const d=r.result, q=d.transaction('k').objectStore('k').get('cles'); q.onsuccess=()=>{ d.close(); ok(q.result||null); }; q.onerror=()=>{ d.close(); ok(null); }; }; }); }
let memoire={nom:'',p:null};
async function clair(nom){
  const k=await cles(); if(!k) throw new Error('verrou');
  const c=await caches.open(AUDIO), u=new URL('a/'+nom,self.registration.scope).href; let r=await c.match(u);
  if(!r){ r=await fetch(u); if(!r.ok) throw new Error('reseau'); c.put(u,r.clone()).catch(()=>{}); }
  const n=new Uint8Array(16); for(let i=0;i<8;i++) n[i]=parseInt(nom.substr(i*2,2),16);
  return crypto.subtle.decrypt({name:'AES-CTR',counter:n,length:64},k.audio,await r.arrayBuffer());
}
async function audio(req,nom){
  if(memoire.nom!==nom){ const p=clair(nom); memoire={nom,p}; p.catch(()=>{ if(memoire.p===p) memoire={nom:'',p:null}; }); }
  let b; try{ b=await memoire.p; }catch(e){ return new Response('',{status:503}); }
  const ty=nom.endsWith('4')?'video/mp4':'audio/mpeg', g=/bytes=(\d*)-(\d*)/.exec(req.headers.get('range')||''), T=b.byteLength;
  if(!g) return new Response(b,{headers:{'Content-Type':ty,'Content-Length':String(T),'Accept-Ranges':'bytes'}});
  let s=g[1]?+g[1]:0, f=g[2]?+g[2]:T-1; if(!g[1]&&g[2]){ s=T-+g[2]; f=T-1; } f=Math.min(f,T-1);
  return new Response(b.slice(s,f+1),{status:206,headers:{'Content-Type':ty,'Content-Range':'bytes '+s+'-'+f+'/'+T,'Content-Length':String(f-s+1),'Accept-Ranges':'bytes'}});
}
async function coquille(req){
  const c=await caches.open(SHELL); let h=await c.match(req,{ignoreSearch:true}); if(!h&&req.mode==='navigate') h=await c.match('./index.html'); if(h) return h;
  try{ return await fetch(req); }catch(e){ return Response.error(); }
}
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url); if(e.request.method!=='GET'||u.origin!==location.origin) return;
  if(u.pathname.endsWith('/version.json')||u.pathname.startsWith(new URL('demo/',self.registration.scope).pathname)) return; // la démonstration est une application à part
  const m=/\/a\/([0-9a-f]{32}\.mp[34])$/.exec(u.pathname); if(m){ if(u.search==='?brut') return; e.respondWith(audio(e.request,m[1])); return; }
  e.respondWith(coquille(e.request));
});
