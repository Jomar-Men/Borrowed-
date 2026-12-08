// The signed-in account.
//   GET   /api/me  -> { user | null, providers }
//   PATCH /api/me  { name?, sizes?, favorites?, newsletter? }
import { env, json, clean, currentUser, saveUser, publicUser, emailReady, setNewsletter, toAirtable } from "../lib/core.mjs";

const SIZE_KEYS = ["top", "jacket", "waist", "inseam", "dress", "shoe", "ring", "wjacket", "wpants"];

export default async (req, context) => {
  const providers = { email: emailReady(), google: !!env("GOOGLE_CLIENT_ID") };
  let user = null;
  try { user = await currentUser(context); } catch (e) { console.error("me: session/store error", e.message); }

  if (req.method === "GET") return json({ user: publicUser(user), providers }, 200, { "Cache-Control": "no-store" });
  if (req.method !== "PATCH") return json({ ok: false, error: "method" }, 405);
  if (!user) return json({ ok: false, error: "signed_out" }, 401);

  const body = await req.json().catch(() => ({}));
  if (typeof body.name === "string") user.name = clean(body.name, 80);
  if (body.sizes && typeof body.sizes === "object") {
    user.sizes = {};
    for (const k of SIZE_KEYS) { const v = clean(body.sizes[k], 12); if (v) user.sizes[k] = v; }
  }
  if (Array.isArray(body.favorites)) user.favorites = [...new Set(body.favorites.map((f) => clean(f, 120)).filter(Boolean))].slice(0, 200);
  if (typeof body.newsletter === "boolean" && body.newsletter !== !!user.newsletter) {
    user.newsletter = body.newsletter;
    await setNewsletter(user.email, user.newsletter, user.name).catch((e) => console.error("newsletter sync", e.message));
    if (user.newsletter) await toAirtable({ type: "signup", email: user.email, utm: "account", submittedAt: new Date().toISOString() }).catch(() => {});
  }
  await saveUser(user);
  return json({ ok: true, user: publicUser(user) });
};

export const config = { path: "/api/me", method: ["GET", "PATCH"] };
