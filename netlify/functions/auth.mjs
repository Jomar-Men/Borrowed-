// Sign-in: 6-digit email code (via Resend) and Google OAuth. Sessions are a signed httpOnly cookie.
//   POST /api/auth/code      {email}          -> emails a code
//   POST /api/auth/verify    {email, code}    -> starts a session
//   GET  /api/auth/google                     -> redirects to Google
//   GET  /api/auth/google/callback            -> starts a session, back to /account
//   POST /api/auth/logout
import {
  env, json, clean, EMAIL_RE, normEmail, sign, unsign, sha256, store, getUser, upsertUser, startSession, endSession,
  publicUser, limit, clientIp, emailReady, sendEmail, emailShell, setNewsletter, toAirtable,
} from "../lib/core.mjs";

const CODE_MINUTES = 10;
const siteUrl = (req) => env("URL") || new URL(req.url).origin;

const codeEmail = (code) => emailShell({
  preheader: `Your Borrowed sign-in code is ${code}`,
  heading: "Your sign-in code",
  bodyHtml: `<p style="margin:0 0 20px">Enter this code on the Borrowed site to sign in. It expires in ${CODE_MINUTES} minutes.</p>
<p style="margin:0;font-family:Georgia,serif;font-size:44px;letter-spacing:.18em">${code}</p>
<p style="margin:20px 0 0;font-size:13px;color:#8C8378">Didn't ask for this? You can ignore this email.</p>`,
});

const welcomeOnFirstSignIn = async (user, newsletter) => {
  if (newsletter) {
    await setNewsletter(user.email, true, user.name).catch(() => {});
    await toAirtable({ type: "signup", email: user.email, utm: "account", submittedAt: new Date().toISOString() }).catch(() => {});
  }
};

const sendCode = async (req, context) => {
  const body = await req.json().catch(() => ({}));
  const email = normEmail(body.email);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "bad_email" }, 400);
  if (!emailReady()) return json({ ok: false, error: "email_not_configured" }, 503);
  if (!(await limit("code_ip", clientIp(req, context), 10, 3600)) || !(await limit("code_email", email, 5, 3600)))
    return json({ ok: false, error: "rate_limited" }, 429);

  const code = String(crypto.getRandomValues(new Uint32Array(1))[0] % 1e6).padStart(6, "0");
  await store("codes").setJSON(await sha256(email), { hash: await sha256(code + env("AUTH_SECRET")), exp: Date.now() + CODE_MINUTES * 6e4, tries: 0 });
  try {
    await sendEmail({ to: email, subject: `${code} is your Borrowed code`, html: codeEmail(code), text: `Your Borrowed sign-in code is ${code}. It expires in ${CODE_MINUTES} minutes.` });
  } catch (e) {
    console.error("send code failed", e.message);
    return json({ ok: false, error: "send_failed" }, 502);
  }
  return json({ ok: true });
};

const verifyCode = async (req, context) => {
  const body = await req.json().catch(() => ({}));
  const email = normEmail(body.email);
  const code = clean(body.code, 10).replace(/\D/g, "");
  if (!EMAIL_RE.test(email) || code.length !== 6) return json({ ok: false, error: "bad_code" }, 400);
  const codes = store("codes");
  const key = await sha256(email);
  const rec = await codes.get(key, { type: "json" });
  if (!rec || Date.now() > rec.exp || rec.tries >= 5) { if (rec) await codes.delete(key); return json({ ok: false, error: "expired" }, 400); }
  if (rec.hash !== (await sha256(code + env("AUTH_SECRET")))) {
    rec.tries++; await codes.setJSON(key, rec);
    return json({ ok: false, error: "wrong_code", left: 5 - rec.tries }, 400);
  }
  await codes.delete(key);
  const { user, isNew } = await upsertUser(email, { name: clean(body.name, 80) || undefined, newsletter: isNewsletter(body) });
  if (isNew) await welcomeOnFirstSignIn(user, user.newsletter);
  await startSession(context, user);
  return json({ ok: true, user: publicUser(user), isNew });
};
const isNewsletter = (body) => (body.newsletter === true ? true : undefined);

// ---------------------------------------------------------------- Google
const googleStart = async (req, context) => {
  const id = env("GOOGLE_CLIENT_ID");
  if (!id) return new Response("Google sign-in isn't set up yet.", { status: 503 });
  const url = new URL(req.url);
  const next = url.searchParams.get("next") || "/account";
  const nonce = crypto.randomUUID();
  context.cookies.set({ name: "bw_oauth", value: await sign({ nonce, next: next.startsWith("/") ? next : "/account", exp: Date.now() + 6e5 }), httpOnly: true, secure: true, sameSite: "Lax", path: "/api/auth" });
  const g = new URL("https://accounts.google.com/o/oauth2/v2/auth");
  g.search = new URLSearchParams({
    client_id: id, redirect_uri: siteUrl(req) + "/api/auth/google/callback", response_type: "code",
    scope: "openid email profile", state: nonce, prompt: "select_account",
  });
  return Response.redirect(g.toString(), 302);
};

const googleCallback = async (req, context) => {
  const url = new URL(req.url);
  const st = await unsign(context.cookies.get("bw_oauth"));
  context.cookies.delete({ name: "bw_oauth", path: "/api/auth" });
  const fail = (why) => Response.redirect(siteUrl(req) + "/account?signin=" + why, 302);
  if (!st || st.nonce !== url.searchParams.get("state")) return fail("expired");
  if (!url.searchParams.get("code")) return fail("cancelled");
  const r = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      code: url.searchParams.get("code"), client_id: env("GOOGLE_CLIENT_ID"), client_secret: env("GOOGLE_CLIENT_SECRET"),
      redirect_uri: siteUrl(req) + "/api/auth/google/callback", grant_type: "authorization_code",
    }),
  });
  const tok = await r.json().catch(() => ({}));
  if (!r.ok || !tok.id_token) return fail("google_error");
  // The id_token came straight from Google's token endpoint over TLS, so its claims can be read directly.
  const claims = JSON.parse(Buffer.from(tok.id_token.split(".")[1], "base64url").toString("utf8"));
  if (claims.aud !== env("GOOGLE_CLIENT_ID") || !claims.email || !claims.email_verified) return fail("google_error");
  const email = normEmail(claims.email);
  const existing = await getUser(email);
  const { user, isNew } = await upsertUser(email, { picture: claims.picture, name: existing?.name ? undefined : clean(claims.name, 80) });
  if (isNew) await welcomeOnFirstSignIn(user, false);
  await startSession(context, user);
  return Response.redirect(siteUrl(req) + st.next + (isNew ? (st.next.includes("?") ? "&" : "?") + "welcome=1" : ""), 302);
};

export default async (req, context) => {
  const path = new URL(req.url).pathname.replace(/\/$/, "");
  try {
    if (path.endsWith("/auth/code") && req.method === "POST") return await sendCode(req, context);
    if (path.endsWith("/auth/verify") && req.method === "POST") return await verifyCode(req, context);
    if (path.endsWith("/auth/google/callback")) return await googleCallback(req, context);
    if (path.endsWith("/auth/google")) return await googleStart(req, context);
    if (path.endsWith("/auth/logout") && req.method === "POST") { endSession(context); return json({ ok: true }); }
    return json({ ok: false, error: "not_found" }, 404);
  } catch (e) {
    console.error("auth error", e);
    return json({ ok: false, error: "server_error" }, 500);
  }
};

export const config = { path: ["/api/auth/code", "/api/auth/verify", "/api/auth/google", "/api/auth/google/callback", "/api/auth/logout"] };
