/* Expediente México · service worker v1.7 · © 2026 Héctor Valencia */
const CACHE = "expediente-mexico-v1.7";
const ASSETS = ["./", "index.html", "hv-intro.js", "app/", "app/index.html",
  "descarga.html", "privacidad.html", "terminos.html", "eliminacion-datos.html",
  "manifest.webmanifest", "icon-192.png", "icon-512.png", "version.json",
  "qr-descarga.png", "cartel.png", "img/angel.jpg"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))
  ).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  if (url.pathname.endsWith("version.json")) return; /* siempre fresco */
  if (url.origin !== self.location.origin) return; /* fuentes y servidor directo */
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(hit =>
      hit || fetch(e.request).then(res => {
        if (res.ok) { const copy = res.clone();
          caches.open(CACHE).then(c => c.put(e.request, copy)); }
        return res;
      }).catch(() => caches.match("index.html"))
    )
  );
});
