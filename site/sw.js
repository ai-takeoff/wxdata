/* WxData service worker: makes the site installable and lets it open offline.
 * Network first for everything, so new code and new forecasts always win;
 * the cache is only a fallback. Forecast data is not cached (it is large and
 * changes constantly); the last-viewed page shell is. */
const CACHE = "wxdata-shell-v1";
const SHELL = ["./", "index.html", "app.js", "style.css", "manifest.webmanifest", "icons/icon-192.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).catch(() => {}));
  self.skipWaiting();
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
  self.clients.claim();
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;
  if (sameOrigin && url.pathname.includes("/data/")) return;          // forecast data: network only
  const cacheable = sameOrigin || url.hostname === "cdnjs.cloudflare.com";
  if (!cacheable) return;                                               // map tiles etc.: browser default
  e.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
        return res;
      })
      .catch(() => caches.match(req).then((r) => r || caches.match("index.html")))
  );
});
