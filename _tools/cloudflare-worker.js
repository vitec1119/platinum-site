/**
 * Cloudflare Worker для сайту Platinum Group. Робить дві речі:
 *   POST /          → пересилає заявку з форми в Telegram
 *   GET  /reviews   → віддає рейтинг і відгуки з Google Business (Places API)
 *
 * Усі ключі зберігаються тут, на сервері Cloudflare, а не в коді сайту.
 *
 * Змінні (Settings → Variables and Secrets у Cloudflare):
 *   BOT_TOKEN       — токен бота від @BotFather            (Secret)
 *   CHAT_ID         — ваш chat id (кілька — через кому)    (Text)
 *   PLACES_API_KEY  — ключ Google Places API               (Secret)
 *   PLACE_ID        — Place ID компанії в Google (не обов'язково:
 *                     якщо не вказати, Worker знайде його сам за назвою)  (Text)
 *   ALLOWED_ORIGINS — адреси сайту через кому, напр.:
 *                     https://www.platinum-group.com.ua,https://platinum-group.com.ua
 */
const REVIEWS_CACHE_SECONDS = 12 * 60 * 60; // оновлювати відгуки раз на 12 годин
// За цим запитом Worker знаходить компанію в Google, якщо PLACE_ID не вказано
const PLACE_QUERY = "Платинум Девелопмент Груп, вулиця Галицька 34б, Івано-Франківськ";

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
    const okOrigin = allowed.length === 0 || allowed.includes(origin);

    const cors = {
      "Access-Control-Allow-Origin": okOrigin ? origin || "*" : "null",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Vary": "Origin",
    };

    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });

    if (request.method === "GET" && url.pathname.replace(/\/+$/, "") === "/reviews") {
      return reviews(env, ctx, cors);
    }
    if (request.method !== "POST") return new Response("Not found", { status: 404, headers: cors });
    if (!okOrigin) return new Response("Forbidden", { status: 403, headers: cors });
    return telegram(request, env, cors);
  },
};

/* ---------------- Відгуки Google ---------------- */
async function reviews(env, ctx, cors) {
  if (!env.PLACES_API_KEY) {
    return json({ ok: false, error: "not_configured" }, 503, cors);
  }
  const cache = caches.default;
  const placeId = env.PLACE_ID || (await findPlaceId(env, cache));
  if (!placeId) return json({ ok: false, error: "place_not_found" }, 502, cors);
  const cacheKey = new Request("https://cache.internal/google-reviews-v2/" + placeId);
  const cached = await cache.match(cacheKey);
  if (cached) {
    const body = await cached.text();
    return new Response(body, { headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "public, max-age=3600" } });
  }

  const get = (lang) => fetch(`https://places.googleapis.com/v1/places/${encodeURIComponent(placeId)}${lang ? "?languageCode=" + lang : ""}`, {
    headers: {
      "X-Goog-Api-Key": env.PLACES_API_KEY,
      "X-Goog-FieldMask": "displayName,rating,userRatingCount,googleMapsUri,reviews",
    },
  });
  let res = await get("uk");
  if (!res.ok) return json({ ok: false, error: "google_" + res.status }, 502, cors);
  let p = await res.json();
  // Якщо українською Google не віддав відгуків — пробуємо без прив'язки до мови
  if (!(p.reviews || []).length) {
    const res2 = await get("");
    if (res2.ok) { const p2 = await res2.json(); if ((p2.reviews || []).length) p = { ...p, reviews: p2.reviews }; }
  }

  const data = {
    ok: true,
    name: p.displayName?.text || "",
    rating: p.rating || null,
    count: p.userRatingCount || 0,
    mapsUrl: p.googleMapsUri || "",
    writeReviewUrl: "https://search.google.com/local/writereview?placeid=" + encodeURIComponent(placeId),
    reviews: (p.reviews || []).map((r) => ({
      author: r.authorAttribution?.displayName || "Клієнт",
      authorUrl: r.authorAttribution?.uri || "",
      photo: r.authorAttribution?.photoUri || "",
      rating: r.rating || 5,
      when: r.relativePublishTimeDescription || "",
      text: (r.text?.text || r.originalText?.text || "").trim(),
      link: r.googleMapsUri || "",
    })),
  };
  const body = JSON.stringify(data);
  ctx.waitUntil(cache.put(cacheKey, new Response(body, { headers: { "Cache-Control": `public, max-age=${REVIEWS_CACHE_SECONDS}` } })));
  return new Response(body, { headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "public, max-age=3600" } });
}

/* Пошук Place ID за назвою (найдешевший запит «тільки ID»), результат кешується на 30 днів */
async function findPlaceId(env, cache) {
  const key = new Request("https://cache.internal/place-id/" + encodeURIComponent(PLACE_QUERY));
  const hit = await cache.match(key);
  if (hit) return (await hit.text()) || null;
  const res = await fetch("https://places.googleapis.com/v1/places:searchText", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Goog-Api-Key": env.PLACES_API_KEY, "X-Goog-FieldMask": "places.id" },
    body: JSON.stringify({ textQuery: PLACE_QUERY, languageCode: "uk", regionCode: "UA" }),
  });
  if (!res.ok) return null;
  const id = (await res.json()).places?.[0]?.id || "";
  if (id) await cache.put(key, new Response(id, { headers: { "Cache-Control": "public, max-age=2592000" } }));
  return id || null;
}

/* ---------------- Заявки в Telegram ---------------- */
async function telegram(request, env, cors) {
  let data;
  try {
    data = await request.json();
  } catch {
    return new Response("Bad request", { status: 400, headers: cors });
  }
  const text = String(data.text || "").slice(0, 3500).trim();
  if (!text) return new Response("Empty", { status: 400, headers: cors });

  const message = "🏠 Нова заявка з сайту\n\n" + text;
  const chats = String(env.CHAT_ID || "").split(",").map((s) => s.trim()).filter(Boolean);
  const results = await Promise.all(
    chats.map((chat_id) =>
      fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id, text: message, disable_web_page_preview: true }),
      }).then((r) => r.ok)
    )
  );
  const ok = results.length > 0 && results.some(Boolean);
  return json({ ok }, ok ? 200 : 502, cors);
}

function json(obj, status, cors) {
  return new Response(JSON.stringify(obj), { status, headers: { ...cors, "Content-Type": "application/json" } });
}
