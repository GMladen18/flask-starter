// Service worker for the installable "Обмени умение" app.
// It caches only static files and a neutral offline page. Private pages are
// never cached, so shared devices cannot see another person's data offline.

const CACHE_NAME = "obmeni-umenie-v1";
const OFFLINE_URL = "/offline";
const PRECACHE = [
    OFFLINE_URL,
    "/static/css/style.css",
    "/static/js/main.js",
    "/static/js/sign_language.js",
    "/static/manifest.webmanifest",
    "/static/img/logo-mark.svg",
    "/static/img/icon-192.png",
    "/static/img/icon-512.png",
    "/static/img/hero/learning.jpg",
];

self.addEventListener("install", (event) => {
    event.waitUntil(
        caches
            .open(CACHE_NAME)
            .then((cache) =>
                Promise.all(
                    PRECACHE.map((url) =>
                        cache.add(url).catch(() => undefined)
                    )
                )
            )
            .then(() => self.skipWaiting())
    );
});

self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches
            .keys()
            .then((keys) =>
                Promise.all(
                    keys
                        .filter((key) => key !== CACHE_NAME)
                        .map((key) => caches.delete(key))
                )
            )
            .then(() => self.clients.claim())
    );
});

self.addEventListener("fetch", (event) => {
    const request = event.request;
    if (request.method !== "GET") {
        return;
    }
    const url = new URL(request.url);
    if (url.origin !== self.location.origin) {
        return;
    }
    if (url.pathname === "/sw.js") {
        return;
    }

    if (request.mode === "navigate") {
        event.respondWith(
            fetch(request).catch(() =>
                caches.match(OFFLINE_URL).then(
                    (cached) =>
                        cached ||
                        new Response(
                            "<!doctype html><html lang='bg'><meta charset='utf-8'><title>Няма връзка</title><body><h1>Няма връзка</h1><p>Провери интернет връзката и опитай отново.</p></body></html>",
                            { headers: { "Content-Type": "text/html; charset=utf-8" } }
                        )
                )
            )
        );
        return;
    }

    if (url.pathname.startsWith("/static/")) {
        event.respondWith(
            caches.match(request).then((cached) => {
                const network = fetch(request)
                    .then((response) => {
                        if (response && response.ok) {
                            const copy = response.clone();
                            caches.open(CACHE_NAME).then((cache) => {
                                cache.put(request, copy);
                            });
                        }
                        return response;
                    })
                    .catch(() => cached);
                return cached || network;
            })
        );
    }
});
