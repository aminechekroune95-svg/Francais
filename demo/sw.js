// Service worker : interface complète hors-ligne, et déchiffrement des audios à la volée.
const V='ffc49b18', SHELL='demofr-shell-'+V, AUDIO='demofr-audio-v1', FILES=["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./d/44dae8361ae22765e55b6d3534fc4ec9.bin", "./d/760b9c1f53c36c69e4e0a4725b5ccef4.bin", "./d/8cfc3972ea5f3bc70ea374de01690749.bin", "./d/936b05b43b2bb84bbaf2fe55c2715757.bin", "./d/a428b81f9c70ebaa012302dbcf5d1bfb.bin", "./d/df1337108546887c049df0d68feb0bfe.bin", "./polices/atkinson-i.woff2", "./polices/atkinson.woff2", "./polices/bitter-i.woff2", "./polices/bitter.woff2", "./polices/figtree.woff2", "./polices/hanken.woff2", "./polices/jetbrains.woff2", "./polices/literata-i.woff2", "./polices/literata.woff2", "./polices/newsreader-i.woff2", "./polices/newsreader.woff2", "./polices/plexsans-400-normal.woff2", "./polices/plexsans-600-normal.woff2", "./polices/plexserif-400-italic.woff2", "./polices/plexserif-400-normal.woff2", "./polices/plexserif-600-normal.woff2", "./polices/schibsted.woff2", "./polices/spectral-400-italic.woff2", "./polices/spectral-400-normal.woff2", "./polices/spectral-600-normal.woff2", "./polices/stix-400-italic.woff2", "./polices/stix-400-normal.woff2", "./polices/stix-600-normal.woff2"];
self.addEventListener('install',e=>e.waitUntil((async()=>{ const c=await caches.open(SHELL); await c.addAll(FILES.map(f=>new Request(f,{cache:'reload'}))); await self.skipWaiting(); })()));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('demofr-')&&k!==SHELL&&k!==AUDIO).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
function cles(){ return new Promise(ok=>{ const r=indexedDB.open('demofr',1); r.onupgradeneeded=()=>r.result.createObjectStore('k'); r.onerror=()=>ok(null); r.onsuccess=()=>{ const d=r.result, q=d.transaction('k').objectStore('k').get('cles'); q.onsuccess=()=>{ d.close(); ok(q.result||null); }; q.onerror=()=>{ d.close(); ok(null); }; }; }); }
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
  const g=/bytes=(\d*)-(\d*)/.exec(req.headers.get('range')||''), T=b.byteLength;
  if(!g) return new Response(b,{headers:{'Content-Type':'audio/mpeg','Content-Length':String(T),'Accept-Ranges':'bytes'}});
  let s=g[1]?+g[1]:0, f=g[2]?+g[2]:T-1; if(!g[1]&&g[2]){ s=T-+g[2]; f=T-1; } f=Math.min(f,T-1);
  return new Response(b.slice(s,f+1),{status:206,headers:{'Content-Type':'audio/mpeg','Content-Range':'bytes '+s+'-'+f+'/'+T,'Content-Length':String(f-s+1),'Accept-Ranges':'bytes'}});
}
async function coquille(req){
  const c=await caches.open(SHELL); let h=await c.match(req,{ignoreSearch:true}); if(!h&&req.mode==='navigate') h=await c.match('./index.html'); if(h) return h;
  try{ return await fetch(req); }catch(e){ return Response.error(); }
}
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url); if(e.request.method!=='GET'||u.origin!==location.origin) return;
  if(u.pathname.endsWith('/version.json')||u.pathname.startsWith(new URL('demo/',self.registration.scope).pathname)) return; // la démonstration est une application à part
  const m=/\/a\/([0-9a-f]{32}\.mp3)$/.exec(u.pathname); if(m){ if(u.search==='?brut') return; e.respondWith(audio(e.request,m[1])); return; }
  e.respondWith(coquille(e.request));
});
