const CACHE_NAME='hotelconnect-shell-v2';
const APP_SHELL=['/','/index.html','/hotelconnect-app-icon.svg','/manifest.webmanifest'];
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE_NAME).then(cache=>cache.addAll(APP_SHELL)));self.skipWaiting()});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CACHE_NAME).map(key=>caches.delete(key)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{const request=event.request;const url=new URL(request.url);if(request.method!=='GET'||url.origin!==self.location.origin||url.pathname.startsWith('/api/'))return;event.respondWith(fetch(request).then(response=>{if(response.ok&&request.mode==='navigate'){const copy=response.clone();caches.open(CACHE_NAME).then(cache=>cache.put('/index.html',copy))}return response}).catch(()=>caches.match(request).then(cached=>cached||caches.match('/index.html'))))});
