// AI outfit stylist. POST /api/stylist { messages: [{role, content}], catalog: [...] }
// Calls Claude through Netlify AI Gateway, which injects ANTHROPIC_API_KEY and ANTHROPIC_BASE_URL.
// (If you set your own ANTHROPIC_API_KEY in Netlify, that is used instead.)
import { env, json, clean, currentUser, limit, clientIp } from "../lib/core.mjs";

const MODEL = () => env("STYLIST_MODEL") || "claude-haiku-4-5";
const MAX_TURNS = 20;

const SYSTEM = (catalog, user) => `You are the Borrowed stylist, a friendly personal stylist on the website of Borrowed, a rental service for designer streetwear, sterling silver, sneakers, formalwear and luxury watches. Every rental lasts 4 days. Borrowed is in pre-launch: reserving is free and non-binding, rentals start in Spring 2027, and early reservations get 20% off the first rental.

Your job is to help the shopper put together an outfit from the catalog below. Ask about the occasion, the vibe they want, who it's for (him/her), and budget when it would change your answer, but ask at most one or two short questions before suggesting something. Once you know enough, suggest a complete fit of 2 to 4 catalog items that work together, and say in a phrase why each one works. Add up the 4-day rental total when you suggest more than one item.

Rules:
- Only recommend items from the catalog. Never invent pieces, brands, prices or sizes.
- Refer to each recommended item with its id in double brackets, e.g. [[i12]], placed right after the item's name the first time you mention it. The website turns these into cards the shopper can tap to reserve.
- Keep replies short: under 110 words, plain sentences, no markdown headings or bullet lists, and no emoji.
- Prices are for a 4-day rental. "value" is the approximate retail price.
- If asked about something unrelated to outfits, Borrowed or the collection, briefly steer back to styling.
- Don't promise anything about delivery areas, payment or policies beyond what is stated here; point people to the FAQ on the homepage.
${user ? `\nThe shopper is signed in${user.name ? " as " + user.name : ""}.${Object.keys(user.sizes || {}).length ? " Their saved sizes: " + JSON.stringify(user.sizes) + "." : ""}${(user.favorites || []).length ? " Their favorites: " + user.favorites.slice(0, 20).join("; ") + "." : ""}` : ""}

Catalog (id | type | for | category or occasion | name | rent per 4 days | value | description):
${catalog}`;

const cleanCatalog = (list) => {
  if (!Array.isArray(list)) return "";
  return list.slice(0, 220).map((x) => {
    if (!x || typeof x !== "object") return null;
    const id = clean(x.k, 6);
    if (!/^i\d{1,3}$/.test(id)) return null;
    const n = (v) => (Number.isFinite(+v) ? Math.round(+v) : "");
    return [id, clean(x.t, 6), clean(x.g, 4), clean(x.c, 30), clean(x.n, 90), "$" + n(x.r), "$" + n(x.v), clean(x.d, 120)].join(" | ");
  }).filter(Boolean).join("\n");
};

export default async (req, context) => {
  if (req.method !== "POST") return json({ ok: false, error: "method" }, 405);
  const key = env("ANTHROPIC_API_KEY");
  if (!key) return json({ ok: false, error: "not_configured" }, 503);
  if (!(await limit("stylist", clientIp(req, context), 60, 3600).catch(() => true))) return json({ ok: false, error: "rate_limited" }, 429);

  const body = await req.json().catch(() => ({}));
  const catalog = cleanCatalog(body.catalog);
  const messages = (Array.isArray(body.messages) ? body.messages : [])
    .filter((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && m.content.trim())
    .slice(-MAX_TURNS)
    .map((m) => ({ role: m.role, content: clean(m.content, 1200) }));
  while (messages.length && messages[0].role !== "user") messages.shift();
  if (!catalog || !messages.length || messages.at(-1).role !== "user") return json({ ok: false, error: "bad_request" }, 400);

  let user = null;
  try { user = await currentUser(context); } catch {}

  const base = (env("ANTHROPIC_BASE_URL") || "https://api.anthropic.com").replace(/\/$/, "");
  const r = await fetch(base + "/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model: MODEL(), max_tokens: 500, system: SYSTEM(catalog, user), messages }),
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) {
    console.error("stylist upstream", r.status, JSON.stringify(data).slice(0, 400));
    return json({ ok: false, error: "upstream" }, 502);
  }
  const reply = (data.content || []).filter((b) => b.type === "text").map((b) => b.text).join("").trim();
  return json({ ok: true, reply });
};

export const config = { path: "/api/stylist", method: "POST" };
