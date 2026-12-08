// Website forms (reservations + newsletter signups).
// Sends each record to the Airtable automation (AIRTABLE_WEBHOOK_URL), adds signups to the Resend
// newsletter audience with a welcome email, and saves reservations to the signed-in account.
import {
  json, clean, EMAIL_RE, normEmail, env, toAirtable, store, sha256, currentUser, saveUser,
  emailReady, sendEmail, emailShell, esc, setNewsletter,
} from "../lib/core.mjs";

const welcomeEmail = (site) => emailShell({
  preheader: "You're on the list for Collection 01.",
  heading: "You're on the list.",
  bodyHtml: `<p style="margin:0 0 14px">Thanks for joining Borrowed. Designer streetwear, silver and watches, rented for four days at a fraction of retail.</p>
<p style="margin:0">Collection 01 opens in Spring 2027. You'll hear about it first, with 20% off your first rental. One email a month, at most.</p>`,
  cta: { label: "Browse the collection", href: site + "/?utm_source=newsletter&utm_medium=email&utm_campaign=welcome" },
  footer: `You're getting this because you joined the Borrowed list. <a href="${site}/account" style="color:#8C8378">Manage email preferences</a>.`,
});

const reservationEmail = (site, p) => emailShell({
  preheader: `${p.look} is on hold for you.`,
  heading: "It's on hold for you.",
  bodyHtml: `<p style="margin:0 0 14px">We've saved <b>${esc(p.look)}</b>${p.size && p.size !== "One size" ? ` (${esc(p.size)})` : ""} for ${esc(p.eventDate)}.</p>
<p style="margin:0">Nothing to pay now. Before rentals open in Spring 2027 we'll email your fitting details and your 20% code.</p>`,
  cta: { label: "View your account", href: site + "/account" },
});

export default async (req, context) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
  let body;
  try { body = await req.json(); } catch { return json({ ok: false, error: "bad_json" }, 400); }

  const type = body.type === "reservation" ? "reservation" : "signup";
  const email = normEmail(body.email);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: "bad_email" }, 400);
  if (clean(body.website)) return json({ ok: true }); // honeypot

  const payload = {
    type,
    name: clean(body.name, 100),
    email,
    look: clean(body.look, 140),
    collection: clean(body.collection, 40),
    size: clean(body.size, 80),
    eventType: clean(body.eventType, 40),
    eventDate: clean(body.eventDate, 10),
    heardAbout: clean(body.heardAbout, 40),
    utm: clean(body.utm, 120),
    submittedAt: new Date().toISOString(),
  };

  if (!env("AIRTABLE_WEBHOOK_URL")) return json({ ok: false, error: "not_configured" }, 500);
  if (!(await toAirtable(payload))) return json({ ok: false, error: "upstream" }, 502);

  const site = env("URL") || new URL(req.url).origin;
  const extras = [];

  if (type === "signup") {
    extras.push((async () => {
      await setNewsletter(email, true);
      const seen = store("subscribers"), key = await sha256(email);
      if (emailReady() && !(await seen.get(key))) {
        await seen.set(key, payload.submittedAt);
        await sendEmail({ to: email, subject: "You're on the Borrowed list", html: welcomeEmail(site),
          text: `You're on the list. Collection 01 opens in Spring 2027 and you'll hear first, with 20% off your first rental. ${site}` });
      }
    })());
  } else {
    extras.push((async () => {
      const user = await currentUser(context);
      if (user) {
        user.reservations = [{ look: payload.look, size: payload.size, eventDate: payload.eventDate, eventType: payload.eventType, at: payload.submittedAt }, ...(user.reservations || [])].slice(0, 50);
        if (!user.name && payload.name) user.name = payload.name;
        await saveUser(user);
      }
      if (emailReady()) await sendEmail({ to: email, subject: `Reserved: ${payload.look}`, html: reservationEmail(site, payload),
        text: `We've saved ${payload.look} for ${payload.eventDate}. Nothing to pay now. ${site}/account` });
    })());
  }
  // Extras never block or fail the form
  await Promise.allSettled(extras).then((rs) => rs.forEach((r) => r.status === "rejected" && console.error("submit extra failed", r.reason?.message)));
  return json({ ok: true });
};

export const config = { path: "/api/submit", method: "POST" };
