/*!
 * Lightweight Cross-Origin Isolation Service Worker for GitHub Pages
 * Enables SharedArrayBuffer + Atomics.wait in Pyodide Web Worker without custom server headers.
 */
if (typeof window === 'undefined') {
  self.addEventListener('install', () => self.skipWaiting());
  self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));

  self.addEventListener('fetch', (event) => {
    const req = event.request;
    if (req.cache === 'only-if-cached' && req.mode !== 'same-origin') {
      return;
    }
    // Only attach COOP/COEP headers to same-origin resources; let CDN requests
    // (which already send Cross-Origin-Resource-Policy: cross-origin) bypass SW directly.
    if (new URL(req.url).origin !== self.location.origin) {
      return;
    }

    event.respondWith(
      fetch(req)
        .then((response) => {
          if (!response || response.status === 0 || response.type === 'opaque') {
            return response;
          }
          const headers = new Headers(response.headers);
          headers.set('Cross-Origin-Embedder-Policy', 'require-corp');
          headers.set('Cross-Origin-Opener-Policy', 'same-origin');
          if (!headers.has('Cross-Origin-Resource-Policy')) {
            headers.set('Cross-Origin-Resource-Policy', 'cross-origin');
          }
          return new Response(response.body, {
            status: response.status,
            statusText: response.statusText,
            headers,
          });
        })
        .catch((err) => {
          throw err;
        })
    );
  });
} else {
  (function registerCoiServiceWorker() {
    if (window.crossOriginIsolated) return;
    if (!window.isSecureContext || !('serviceWorker' in navigator)) return;

    const reloadKey = 'lustscript-coi-reloaded';
    navigator.serviceWorker
      .register('./coi-serviceworker.js', { scope: './' })
      .then((reg) => {
        const triggerReloadOnce = () => {
          if (!window.crossOriginIsolated && !sessionStorage.getItem(reloadKey)) {
            sessionStorage.setItem(reloadKey, '1');
            window.location.reload();
          }
        };

        if (reg.active && !navigator.serviceWorker.controller) {
          triggerReloadOnce();
        } else if (reg.installing || reg.waiting) {
          const sw = reg.installing || reg.waiting;
          sw.addEventListener('statechange', () => {
            if (sw.state === 'activated') {
              triggerReloadOnce();
            }
          });
        }
      })
      .catch(() => {
        // Gracefully fall back to non-SAB mode if SW registration is blocked
      });
  })();
}
