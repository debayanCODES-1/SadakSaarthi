const CACHE = "rakshadrive-shell-v1";
const CORE = ["/", "/manifest.webmanifest", "/icon.svg"];
const DB_NAME = "rakshadrive-offline";
const STORE = "queued-telemetry";

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(CORE)));
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key)))),
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method === "POST" && url.pathname === "/api/v1/signals") {
    event.respondWith(queueOrSend(request));
    return;
  }
  if (request.method === "GET" && url.origin === self.location.origin) {
    event.respondWith(fetch(request).then((response) => {
      if (response.ok && (
        request.mode === "navigate" ||
        url.pathname.startsWith("/_next/static/") ||
        CORE.includes(url.pathname)
      )) {
        const copy = response.clone();
        caches.open(CACHE).then((cache) => cache.put(request, copy));
      }
      return response;
    }).catch(async () => (await caches.match(request)) || (await caches.match("/"))));
  }
});

self.addEventListener("sync", (event) => {
  if (event.tag === "rd-sync-signals") event.waitUntil(flushQueue());
});

self.addEventListener("message", (event) => {
  if (event.data === "flush-telemetry") event.waitUntil(flushQueue());
});

function openDb() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(STORE, { keyPath: "id", autoIncrement: true });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function queueOrSend(request) {
  try {
    return await fetch(request.clone());
  } catch {
    const body = await request.clone().text();
    const db = await openDb();
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE, "readwrite");
      tx.objectStore(STORE).add({ url: request.url, body, queuedAt: Date.now() });
      tx.oncomplete = resolve;
      tx.onerror = () => reject(tx.error);
    });
    try { await self.registration.sync.register("rd-sync-signals"); } catch { /* online event retries where Sync is unsupported */ }
    return new Response(JSON.stringify({ queued: true, simulated: true }), {
      status: 202,
      headers: { "Content-Type": "application/json" },
    });
  }
}

async function flushQueue() {
  const db = await openDb();
  const items = await new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, "readonly");
    const request = tx.objectStore(STORE).getAll();
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  for (const item of items) {
    const response = await fetch(item.url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: item.body,
    });
    if (!response.ok) throw new Error(`Telemetry sync failed: ${response.status}`);
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE, "readwrite");
      tx.objectStore(STORE).delete(item.id);
      tx.oncomplete = resolve;
      tx.onerror = () => reject(tx.error);
    });
  }
}
