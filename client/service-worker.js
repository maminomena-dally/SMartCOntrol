/**
 * Service Worker pour mode offline (PWA)
 */

const CACHE_NAME = 'smart-remote-v1.2.0';
const ASSETS_TO_CACHE = [
  '/remote',
  '/index.html',
  '/css/reset.css',
  '/css/variables.css',
  '/css/style.css',
  '/js/config.js',
  '/js/utils.js',
  '/js/auth.js',
  '/js/ui.js',
  '/js/websocket.js',
  '/js/gestures.js',
  '/js/app.js',
  '/manifest.json',
];

/**
 * Installation du Service Worker
 */
self.addEventListener('install', (event) => {
  console.log('[SW] Installation...');
  
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      console.log('[SW] Mise en cache des assets');
      return cache.addAll(ASSETS_TO_CACHE);
    })
  );
  
  // Force l'activation immédiate
  self.skipWaiting();
});

/**
 * Activation du Service Worker
 */
self.addEventListener('activate', (event) => {
  console.log('[SW] Activation...');
  
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            console.log('[SW] Suppression ancien cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
  
  // Prendre le contrôle immédiatement
  return self.clients.claim();
});

/**
 * Stratégie de récupération : Network First, Cache Fallback
 */
self.addEventListener('fetch', (event) => {
  // Ignorer les requêtes non-GET
  if (event.request.method !== 'GET') {
    return;
  }
  
  // Ignorer les WebSocket
  if (event.request.url.includes('ws://') || event.request.url.includes('wss://')) {
    return;
  }

  // Ne jamais mettre en cache l'API (réponses liées au jeton) ni la page du QR code
  const path = new URL(event.request.url).pathname;
  if (path.startsWith('/api/') || path === '/' || path === '/qr') {
    return;
  }
  
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        // Mettre en cache la réponse si elle est valide
        if (response && response.status === 200) {
          const responseClone = response.clone();
          caches.open(CACHE_NAME).then((cache) => {
            cache.put(event.request, responseClone);
          });
        }
        return response;
      })
      .catch(() => {
        // En cas d'échec réseau, utiliser le cache
        return caches.match(event.request).then((cachedResponse) => {
          if (cachedResponse) {
            console.log('[SW] Réponse depuis le cache:', event.request.url);
            return cachedResponse;
          }
          
          // Si pas de cache, retourner une page offline
          if (event.request.mode === 'navigate') {
            return caches.match('/index.html');
          }
        });
      })
  );
});

/**
 * Gestion des messages
 */
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});