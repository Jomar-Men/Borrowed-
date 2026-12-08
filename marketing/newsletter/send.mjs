// Send a Borrowed newsletter issue to the Resend audience.
//
//   RESEND_API_KEY=re_... RESEND_AUDIENCE_ID=... EMAIL_FROM="Borrowed <hello@yourdomain.com>" \
//     node marketing/newsletter/send.mjs marketing/newsletter/issues/2026-12-collection-01.json [--test you@email.com | --send]
//
// With no flag it only creates a draft broadcast you can review in the Resend dashboard.
// --test emails a single preview copy. --send creates the broadcast and sends it to the whole list.
import { readFile, writeFile } from "node:fs/promises";
import { emailShell, esc } from "../../netlify/lib/email-shell.mjs";

const [file, flag, testTo] = process.argv.slice(2);
if (!file) { console.error("Usage: node send.mjs <issue.json> [--test you@email.com | --send | --preview]"); process.exit(1); }
const issue = JSON.parse(await readFile(file, "utf8"));
const SITE = process.env.SITE_URL || "https://borrowed-rentals.netlify.app";
const utm = (u) => u + (u.includes("?") ? "&" : "?") + "utm_source=newsletter&utm_medium=email&utm_campaign=" + encodeURIComponent(issue.campaign || "newsletter");

const items = (issue.items || []).map((it) => `
<tr><td style="padding:14px 0;border-top:1px solid #DAD3C8">
  <div style="font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:#8C8378">${esc(it.brand)}</div>
  <div style="font-family:Georgia,serif;font-size:21px;margin:2px 0">${esc(it.name)}</div>
  <div style="font-size:14px;color:#3A352F">$${it.rent} for 4 days <span style="color:#8C8378;text-decoration:line-through">$${it.retail.toLocaleString("en-US")}</span></div>
</td></tr>`).join("");

const html = (unsub) => emailShell({
  preheader: issue.preheader,
  heading: esc(issue.heading),
  bodyHtml: issue.paragraphs.map((p) => `<p style="margin:0 0 14px">${esc(p)}</p>`).join("") +
    (items ? `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:10px">${items}</table>` : ""),
  cta: issue.cta && { label: issue.cta.label, href: utm(SITE + issue.cta.path) },
  footer: `You're getting this because you joined the Borrowed list. <a href="${SITE}/account" style="color:#8C8378">Email preferences</a> · <a href="${unsub}" style="color:#8C8378">Unsubscribe</a>`,
});
const text = [issue.heading, "", ...issue.paragraphs, "", ...(issue.items || []).map((it) => `${it.brand} ${it.name}: $${it.rent} for 4 days`), "", issue.cta ? `${issue.cta.label}: ${utm(SITE + issue.cta.path)}` : "", "", "Unsubscribe: {{{RESEND_UNSUBSCRIBE_URL}}}"].join("\n");

if (flag === "--preview") {
  const out = file.replace(/\.json$/, ".preview.html");
  await writeFile(out, html("#unsubscribe"));
  console.log("Wrote", out);
  process.exit(0);
}

const key = process.env.RESEND_API_KEY, from = process.env.EMAIL_FROM, audience = process.env.RESEND_AUDIENCE_ID;
if (!key || !from || (!audience && flag !== "--test")) { console.error("Set RESEND_API_KEY, EMAIL_FROM and RESEND_AUDIENCE_ID."); process.exit(1); }
const resend = async (path, body) => {
  const r = await fetch("https://api.resend.com" + path, { method: "POST", headers: { Authorization: "Bearer " + key, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`Resend ${r.status}: ${d.message || JSON.stringify(d)}`);
  return d;
};

if (flag === "--test") {
  if (!testTo) { console.error("Add the address: --test you@email.com"); process.exit(1); }
  const d = await resend("/emails", { from, to: [testTo], subject: "[Test] " + issue.subject, html: html(SITE + "/account"), text });
  console.log("Test sent:", d.id);
} else {
  const b = await resend("/broadcasts", { audience_id: audience, from, subject: issue.subject, name: issue.campaign || issue.subject, html: html("{{{RESEND_UNSUBSCRIBE_URL}}}"), text });
  console.log("Draft broadcast created:", b.id);
  if (flag === "--send") { await resend(`/broadcasts/${b.id}/send`, {}); console.log("Sending to the list now."); }
  else console.log("Review it in Resend → Broadcasts, or run again with --send.");
}
