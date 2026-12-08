// Shared helpers for the Borrowed functions: env, sessions, user store, email.
import { getStore } from "@netlify/blobs";

export const env = (k) => (globalThis.Netlify?.env?.get(k) ?? process.env[k] ?? "");
export const json = (data, status = 200, headers = {}) => Response.json(data, { status, headers });
export const clean = (v, max = 200) => (typeof v === "string" ? v.trim().slice(0, max) : "");
export const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
export const normEmail = (e) => clean(e, 120).toLowerCase();

const enc = new TextEncoder();
const b64u = (buf) => Buffer.from(buf).toString("base64url");
const fromB64u = (s) => Buffer.from(s, "base64url");

let keyPromise;
const hmacKey = () => {
  const secret = env("AUTH_SECRET");
  if (!secret || secret.length < 32) throw new Error("AUTH_SECRET missing or shorter than 32 characters");
  return (keyPromise ??= crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]));
};
export const sign = async (obj) => {
  const body = b64u(enc.encode(JSON.stringify(obj)));
  const sig = await crypto.subtle.sign("HMAC", await hmacKey(), enc.encode(body));
  return body + "." + b64u(sig);
};
export const unsign = async (token) => {
  if (typeof token !== "string" || !token.includes(".")) return null;
  const [body, sig] = token.split(".");
  try {
    const ok = await crypto.subtle.verify("HMAC", await hmacKey(), fromB64u(sig), enc.encode(body));
    if (!ok) return null;
    const obj = JSON.parse(fromB64u(body).toString("utf8"));
    if (obj.exp && Date.now() > obj.exp) return null;
    return obj;
  } catch { return null; }
};
export const sha256 = async (s) => b64u(await crypto.subtle.digest("SHA-256", enc.encode(s)));

// ---------------------------------------------------------------- sessions (signed, httpOnly cookie)
export const SESSION_COOKIE = "bw_session";
const SESSION_DAYS = 30;
export const startSession = async (context, user) => {
  const exp = Date.now() + SESSION_DAYS * 864e5;
  context.cookies.set({
    name: SESSION_COOKIE, value: await sign({ email: user.email, exp }),
    httpOnly: true, secure: true, sameSite: "Lax", path: "/", expires: new Date(exp),
  });
};
export const endSession = (context) => context.cookies.delete({ name: SESSION_COOKIE, path: "/" });
export const sessionEmail = async (context) => {
  const s = await unsign(context.cookies.get(SESSION_COOKIE));
  return s?.email || null;
};

// ---------------------------------------------------------------- user store (Netlify Blobs)
export const store = (name) => getStore({ name, consistency: "strong" });
const userKey = async (email) => "u_" + (await sha256(email)).slice(0, 32);
export const getUser = async (email) => (email ? store("users").get(await userKey(email), { type: "json" }) : null);
export const saveUser = async (user) => { user.updatedAt = new Date().toISOString(); await store("users").setJSON(await userKey(user.email), user); return user; };
export const upsertUser = async (email, patch = {}) => {
  const now = new Date().toISOString();
  const existing = await getUser(email);
  const user = existing || { email, name: "", createdAt: now, sizes: {}, favorites: [], reservations: [], newsletter: false };
  for (const [k, v] of Object.entries(patch)) if (v !== undefined && v !== "") user[k] = v;
  await saveUser(user);
  return { user, isNew: !existing };
};
export const currentUser = async (context) => getUser(await sessionEmail(context));
export const publicUser = (u) => u && ({
  email: u.email, name: u.name || "", picture: u.picture || "", sizes: u.sizes || {},
  favorites: u.favorites || [], reservations: u.reservations || [], newsletter: !!u.newsletter, createdAt: u.createdAt,
});

// Fixed-window rate limit, e.g. limit(context, "code", ip, 5, 600)
export const limit = async (bucket, id, max, windowSec) => {
  const s = store("ratelimit");
  const key = bucket + "_" + (await sha256(String(id))).slice(0, 24) + "_" + Math.floor(Date.now() / 1000 / windowSec);
  const n = ((await s.get(key, { type: "json" })) || 0) + 1;
  await s.setJSON(key, n);
  return n <= max;
};
export const clientIp = (req, context) => context.ip || req.headers.get("x-nf-client-connection-ip") || "unknown";

// ---------------------------------------------------------------- email (Resend)
const resend = async (path, method, body) => {
  const key = env("RESEND_API_KEY");
  if (!key) throw new Error("RESEND_API_KEY not set");
  const r = await fetch("https://api.resend.com" + path, {
    method, headers: { Authorization: "Bearer " + key, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error("Resend " + r.status + ": " + (data.message || JSON.stringify(data)));
  return data;
};
export const emailReady = () => !!env("RESEND_API_KEY") && !!env("EMAIL_FROM");
export const sendEmail = ({ to, subject, html, text }) =>
  resend("/emails", "POST", { from: env("EMAIL_FROM"), to: [to], subject, html, text, reply_to: env("EMAIL_REPLY_TO") || undefined });

// Newsletter list = a Resend audience (RESEND_AUDIENCE_ID). Adds or updates the contact.
export const setNewsletter = async (email, subscribed, firstName = "") => {
  const aud = env("RESEND_AUDIENCE_ID");
  if (!env("RESEND_API_KEY") || !aud) return false;
  try {
    await resend(`/audiences/${aud}/contacts`, "POST", { email, first_name: firstName || undefined, unsubscribed: !subscribed });
  } catch (e) {
    // Already on the list: update instead
    await resend(`/audiences/${aud}/contacts/${encodeURIComponent(email)}`, "PATCH", { unsubscribed: !subscribed });
  }
  return true;
};

// Forward a record to the existing Airtable automation (Reservations / Email List)
export const toAirtable = async (payload) => {
  const hook = env("AIRTABLE_WEBHOOK_URL");
  if (!hook) return false;
  const r = await fetch(hook, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  return r.ok;
};

export { emailShell, esc } from "./email-shell.mjs";
