/* Dot 試玩版 service worker: precache everything, serve cache-first so /play/ works offline. */
var VERSION = 'dot-play-7941bb94a8';
var FILES = [
  './',
  './index.html',
  './play.css',
  './play.js',
  './questions.js',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-192.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) { return c.addAll(FILES); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== VERSION; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') {
    // app shell: serve cached copy instantly (works offline), refresh it in the background
    e.respondWith(caches.open(VERSION).then(function (c) {
      return c.match('./').then(function (hit) {
        var net = fetch(req).then(function (res) {
          if (res.ok && new URL(req.url).pathname.replace(/index\.html$/, '') === new URL('./', location).pathname) c.put('./', res.clone());
          return res;
        });
        if (hit) { net.catch(function () {}); return hit; }
        return net;
      });
    }));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) {
    return hit || fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    });
  }));
});
