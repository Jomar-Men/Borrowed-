// Branded HTML email layout (no dependencies, so scripts can use it too).
// ---------------------------------------------------------------- branded email shell
export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
export const emailShell = ({ preheader = "", heading, bodyHtml, cta, footer = "" }) => `<!doctype html><html><body style="margin:0;background:#F3EFE8;font-family:Helvetica,Arial,sans-serif;color:#16130F">
<span style="display:none;max-height:0;overflow:hidden">${esc(preheader)}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3EFE8"><tr><td align="center" style="padding:32px 16px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#FAF8F4;border:1px solid #DAD3C8">
<tr><td style="padding:28px 36px;border-bottom:1px solid #DAD3C8;font-family:Georgia,serif;font-style:italic;font-size:28px">Borrowed</td></tr>
<tr><td style="padding:32px 36px 12px"><h1 style="margin:0 0 16px;font-family:Georgia,serif;font-weight:400;font-size:30px;line-height:1.15">${heading}</h1>
<div style="font-size:15px;line-height:1.6;color:#3A352F">${bodyHtml}</div></td></tr>
${cta ? `<tr><td style="padding:12px 36px 32px"><a href="${esc(cta.href)}" style="display:inline-block;background:#16130F;color:#F3EFE8;text-decoration:none;padding:15px 26px;font-size:12px;letter-spacing:.2em;text-transform:uppercase">${esc(cta.label)}</a></td></tr>` : ""}
<tr><td style="padding:20px 36px;border-top:1px solid #DAD3C8;font-size:11px;line-height:1.5;color:#8C8378">${footer || "Borrowed · Designer pieces and watches, rented for four days."}</td></tr>
</table></td></tr></table></body></html>`;
