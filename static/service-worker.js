// STH ERP Service Worker
// Version: 1.0.0

// Bump this on every deploy that changes cached assets so old caches are deleted.
const CACHE_VERSION = 'v1.1.0';
const STATIC_CACHE_NAME = `sth-erp-static-${CACHE_VERSION}`;
const DYNAMIC_CACHE_NAME = `sth-erp-dynamic-${CACHE_VERSION}`;
const OFFLINE_PAGE = '/offline';

// Assets to cache on install
const STATIC_ASSETS = [
  '/dashboard',
  '/static/css/styles.css',
  '/static/css/calendar.css',
  '/static/css/initial_measure_sheet_styles.css',
  '/static/css/final_measure_sheet_styles.css',
  '/static/css/order_processing_styles.css',
  '/static/js/accordion.js',
  '/static/js/final_measure.js',
  '/static/js/final_measure_sheet.js',
  '/static/js/line_items.js',
  '/static/js/materials.js',
  '/static/js/review_table.js',
  '/static/js/toggles.js',
  '/static/js/validation.js',
  '/static/images/logo.png',
  '/static/sth-logo.png',
  '/static/icons/icon-192x192.png',
  '/static/icons/icon-512x512.png',
  '/static/manifest.json'
];

// External resources to cache (CDN)
const EXTERNAL_ASSETS = [
  'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css',
  'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap'
];

// Install event - cache static assets
self.addEventListener('install', (event) => {
  console.log('[Service Worker] Installing...');

  event.waitUntil(
    caches.open(STATIC_CACHE_NAME)
      .then((cache) => {
        console.log('[Service Worker] Caching static assets...');

        // Cache static assets with lenient error handling
        const cachePromises = STATIC_ASSETS.map(url => {
          return cache.add(url).catch(err => {
            console.warn(`[Service Worker] Failed to cache ${url}:`, err);
          });
        });

        // Cache external assets
        const externalPromises = EXTERNAL_ASSETS.map(url => {
          return cache.add(url).catch(err => {
            console.warn(`[Service Worker] Failed to cache external ${url}:`, err);
          });
        });

        return Promise.all([...cachePromises, ...externalPromises]);
      })
      .then(() => {
        console.log('[Service Worker] Static assets cached successfully');
        // Force the waiting service worker to become the active service worker
        return self.skipWaiting();
      })
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('[Service Worker] Activating...');

  event.waitUntil(
    caches.keys()
      .then((cacheNames) => {
        return Promise.all(
          cacheNames
            .filter((cacheName) => {
              // Delete any caches that don't match the current version
              return cacheName.startsWith('sth-erp-') &&
                     cacheName !== STATIC_CACHE_NAME &&
                     cacheName !== DYNAMIC_CACHE_NAME;
            })
            .map((cacheName) => {
              console.log('[Service Worker] Deleting old cache:', cacheName);
              return caches.delete(cacheName);
            })
        );
      })
      .then(() => {
        console.log('[Service Worker] Activated successfully');
        // Take control of all pages immediately
        return self.clients.claim();
      })
  );
});

// Fetch event - serve from cache, fallback to network
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // Skip non-GET requests
  if (request.method !== 'GET') {
    return;
  }

  // Skip chrome extensions and dev tools
  if (url.protocol !== 'http:' && url.protocol !== 'https:') {
    return;
  }

  // Handle different types of requests with appropriate strategies
  event.respondWith(
    handleFetchRequest(request)
  );
});

/**
 * Handle fetch requests with appropriate caching strategy
 */
async function handleFetchRequest(request) {
  const url = new URL(request.url);

  // App JavaScript: network-first so online users always get latest deploy after refresh.
  // (Cache-first JS caused stale Final Measure / Initial UIs across devices.)
  if (url.pathname.startsWith('/static/js/') && url.pathname.endsWith('.js')) {
    return networkFirst(request);
  }

  // Strategy 1: Cache-first for static assets (CSS, images, fonts — not /static/js/)
  if (isStaticAsset(url)) {
    return cacheFirst(request);
  }

  // Strategy 2: Cache-first for external CDN resources
  if (isExternalResource(url)) {
    return cacheFirst(request);
  }

  // Strategy 3: Network-first for HTML pages and API calls
  if (isHTMLPage(url) || isAPICall(url)) {
    return networkFirst(request);
  }

  // Strategy 4: Network-only for PDF generation and downloads
  if (isPDFRequest(url)) {
    return networkOnly(request);
  }

  // Default: Network-first strategy
  return networkFirst(request);
}

/**
 * Cache-first strategy: Try cache, fallback to network
 */
async function cacheFirst(request) {
  try {
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
      return cachedResponse;
    }

    const networkResponse = await fetch(request);

    // Cache successful responses
    if (networkResponse && networkResponse.status === 200) {
      const cache = await caches.open(DYNAMIC_CACHE_NAME);
      cache.put(request, networkResponse.clone());
    }

    return networkResponse;
  } catch (error) {
    console.error('[Service Worker] Cache-first failed:', error);

    // Try to return cached version as ultimate fallback
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
      return cachedResponse;
    }

    // Return offline page for navigation requests
    if (request.destination === 'document') {
      return caches.match(OFFLINE_PAGE);
    }

    throw error;
  }
}

/**
 * Network-first strategy: Try network, fallback to cache
 */
async function networkFirst(request) {
  try {
    const networkResponse = await fetch(request);

    // Cache successful responses
    if (networkResponse && networkResponse.status === 200) {
      const cache = await caches.open(DYNAMIC_CACHE_NAME);
      cache.put(request, networkResponse.clone());
    }

    return networkResponse;
  } catch (error) {
    console.error('[Service Worker] Network-first failed:', error);

    // Fallback to cache
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
      return cachedResponse;
    }

    // Return offline page for navigation requests
    if (request.destination === 'document') {
      return caches.match(OFFLINE_PAGE);
    }

    throw error;
  }
}

/**
 * Network-only strategy: Always use network
 */
async function networkOnly(request) {
  return fetch(request);
}

/**
 * Check if URL is a static asset
 */
function isStaticAsset(url) {
  return url.pathname.startsWith('/static/') &&
         (url.pathname.endsWith('.css') ||
          url.pathname.endsWith('.js') ||
          url.pathname.endsWith('.png') ||
          url.pathname.endsWith('.jpg') ||
          url.pathname.endsWith('.jpeg') ||
          url.pathname.endsWith('.svg') ||
          url.pathname.endsWith('.ico') ||
          url.pathname.endsWith('.woff') ||
          url.pathname.endsWith('.woff2') ||
          url.pathname.endsWith('.ttf'));
}

/**
 * Check if URL is an external CDN resource
 */
function isExternalResource(url) {
  return url.hostname.includes('cdn.jsdelivr.net') ||
         url.hostname.includes('cdnjs.cloudflare.com') ||
         url.hostname.includes('fonts.googleapis.com') ||
         url.hostname.includes('fonts.gstatic.com');
}

/**
 * Check if URL is an HTML page
 */
function isHTMLPage(url) {
  return url.pathname.startsWith('/dashboard') ||
         url.pathname.startsWith('/measure-sheet/') ||
         url.pathname.startsWith('/final-measure-sheet') ||
         url.pathname.startsWith('/pdf-generation') ||
         url.pathname === '/' ||
         url.pathname.startsWith('/configure/');
}

/**
 * Check if URL is an API call
 */
function isAPICall(url) {
  return url.pathname.startsWith('/api/') ||
         url.pathname.includes('/get-') ||
         url.pathname.includes('/save-') ||
         url.pathname.includes('/submit-');
}

/**
 * Check if URL is a PDF request
 */
function isPDFRequest(url) {
  return url.pathname.includes('/generate-pdf') ||
         url.pathname.includes('/download-pdf') ||
         url.pathname.endsWith('.pdf');
}

// Listen for messages from the client
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    console.log('[Service Worker] Received SKIP_WAITING message');
    self.skipWaiting();
  }

  if (event.data && event.data.type === 'CACHE_URLS') {
    console.log('[Service Worker] Received CACHE_URLS message');
    const urlsToCache = event.data.urls || [];

    caches.open(DYNAMIC_CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
      .then(() => {
        console.log('[Service Worker] URLs cached successfully');
      })
      .catch(err => {
        console.error('[Service Worker] Failed to cache URLs:', err);
      });
  }
});

// Handle push notifications (future enhancement)
self.addEventListener('push', (event) => {
  console.log('[Service Worker] Push notification received:', event);

  const options = {
    body: event.data ? event.data.text() : 'New update available',
    icon: '/static/icons/icon-192x192.png',
    badge: '/static/icons/icon-72x72.png',
    vibrate: [100, 50, 100],
    data: {
      dateOfArrival: Date.now(),
      primaryKey: 1
    }
  };

  event.waitUntil(
    self.registration.showNotification('STH ERP', options)
  );
});

// Handle notification clicks
self.addEventListener('notificationclick', (event) => {
  console.log('[Service Worker] Notification clicked:', event);
  event.notification.close();

  event.waitUntil(
    clients.openWindow('/dashboard')
  );
});

console.log('[Service Worker] Loaded successfully');
