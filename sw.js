// Keeps the game working offline. Bump VERSION whenever the game changes.
const VERSION="scriptorium-v70";
const SHELL=["./","index.html","tower.js","floors/floors.json","floors/observatory.json","floors/laboratory.json","floors/anatomy.json","floors/probes.json","manifest.webmanifest","books/catalog.json","icons/icon-192.png","icons/icon-512.png","icons/apple-touch-icon.png","art/splash.png","art/wall.png","art/still.png","art/wood.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const r=e.request;if(r.method!=="GET")return;
  const url=new URL(r.url);
  // The visit counter (GoatCounter) must always go to the network, never the saved copy.
  if(/goatcounter\.com$|(^|\.)zgo\.at$/.test(url.hostname))return;
  // The page itself and the book list: try the network first so updates arrive, fall back to the saved copy offline.
  if(r.mode==="navigate"||url.pathname.endsWith("catalog.json")){
    e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(VERSION).then(x=>x.put(r,c));return res}).catch(()=>caches.match(r).then(m=>m||caches.match("index.html"))));return}
  // Books, icons, fonts: use the saved copy if there is one, otherwise download and save it.
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==="opaque"){const c=res.clone();caches.open(VERSION).then(x=>x.put(r,c))}return res})));
});
