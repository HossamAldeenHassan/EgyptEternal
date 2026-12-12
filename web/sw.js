/* ===== service worker — موسوعة مصر الخالدة (نسخة الويب) =====
   بيخزّن الصفحة والصور عشان الموقع يفتح أوفلاين بعد أول زيارة.
   لو غيّرت أي حاجة في الموقع، غيّر رقم CACHE_VERSION عشان الزوار
   ياخدوا النسخة الجديدة بدل القديمة. */

const CACHE_VERSION = "egypt-eternal-1.4-web-1";

const CORE = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png"
];

const PHOTOS = [
  "./photos/abu-simbel-nefertari.webp",
  "./photos/abu-simbel-temple.webp",
  "./photos/ahmed-orabi.webp",
  "./photos/ahmose-head.webp",
  "./photos/akhenaten-statue.webp",
  "./photos/al-azhar-mosque.webp",
  "./photos/alexandria-pompey-pillar.webp",
  "./photos/amenhotep3-memnon.webp",
  "./photos/ancient-egypt-map.webp",
  "./photos/daily-life-tomb.webp",
  "./photos/djoser-statue.webp",
  "./photos/fatimid-bab-zuweila.webp",
  "./photos/great-pyramid-giza.webp",
  "./photos/great-sphinx.webp",
  "./photos/hatshepsut-statue.webp",
  "./photos/hatshepsut-temple.webp",
  "./photos/hieroglyphs-wall.webp",
  "./photos/karnak-temple.webp",
  "./photos/khafre-statue.webp",
  "./photos/khufu-statuette.webp",
  "./photos/luxor-temple.webp",
  "./photos/muhammad-ali-pasha.webp",
  "./photos/mummification-papyrus.webp",
  "./photos/narmer-palette.webp",
  "./photos/nefertiti-bust.webp",
  "./photos/nile-farming-relief.webp",
  "./photos/papyrus-ani.webp",
  "./photos/philae-temple.webp",
  "./photos/ptolemy-bust.webp",
  "./photos/pyramids-aerial.webp",
  "./photos/ramses2-statue.webp",
  "./photos/ramses3-statue.webp",
  "./photos/revolution-1919.webp",
  "./photos/revolution-1952.webp",
  "./photos/rosetta-stone.webp",
  "./photos/royal-mummy.webp",
  "./photos/saad-zaghloul.webp",
  "./photos/saladin-citadel.webp",
  "./photos/sneferu-red-pyramid.webp",
  "./photos/step-pyramid-djoser.webp",
  "./photos/suez-canal.webp",
  "./photos/thutmose1-head.webp",
  "./photos/thutmose3-statue.webp",
  "./photos/tut-mask.webp",
  "./photos/tut-tomb.webp",
  "./photos/valley-of-kings.webp"
];

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_VERSION);
    /* كل ملف لوحده: لو واحد فشل (شبكة قطعت مثلًا) الباقي بيتخزن عادي */
    await Promise.all(
      CORE.concat(PHOTOS).map((url) =>
        cache.add(new Request(url, { cache: "reload" })).catch(() => {})
      )
    );
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "skip-waiting") {
    self.skipWaiting();
  }
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  let url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;

  /* فتح الصفحة: من الشبكة الأول، ولو مفيش نت من الكاش */
  if (req.mode === "navigate") {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE_VERSION);
      try {
        const fresh = await fetch(req);
        if (fresh && fresh.ok) cache.put("./index.html", fresh.clone());
        return fresh;
      } catch (e) {
        return (await cache.match("./index.html")) || (await cache.match("./")) || Response.error();
      }
    })());
    return;
  }

  /* الصور وباقي الملفات: من الكاش الأول، ولو مش موجودة نجيبها من الشبكة ونخزنها */
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_VERSION);
    const hit = await cache.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res && res.ok && res.type === "basic") cache.put(req, res.clone());
      return res;
    } catch (e) {
      return new Response("", { status: 504, statusText: "offline" });
    }
  })());
});
