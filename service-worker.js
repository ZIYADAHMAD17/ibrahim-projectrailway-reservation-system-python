const CACHE_NAME = 'walkietalkie-v1';
const ASSETS = [
    '/',
    '/index.html',
    '/style.css',
    '/app.js',
    'https://unpkg.com/lucide@latest',
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap'
];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => cache.addAll(ASSETS))
    );
});

self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request)
            .then(response => response || fetch(event.request))
    );
});

// Handle Background Messaging
self.addEventListener('push', event => {
    const data = event.data.json();
    const options = {
        body: data.body,
        icon: '/icon.png',
        badge: '/badge.png',
        tag: 'walkietalkie-msg'
    };
    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});
