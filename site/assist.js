// Borrowed: accounts (sign-in, favorites, sizes, newsletter) and the AI stylist.
// Loaded after app.js on every page; uses window.Borrowed from app.js.
(() => {
  const B = window.Borrowed;
  if (!B) return;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const ss = { get: (k) => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch {} } };
  const api = async (path, opts = {}) => {
    const r = await fetch(path, { credentials: "same-origin", headers: { "Content-Type": "application/json" }, ...opts, body: opts.body ? JSON.stringify(opts.body) : undefined });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) { const e = new Error(data.error || "request_failed"); e.data = data; e.status = r.status; throw e; }
    return data;
  };
  const byName = {};
  Object.values(B.ITEMS).forEach((it) => { byName[it.name] = it; });
  const gFor = (it) => (it.g === "him" || it.g === "her" ? it.g : "uni");

  // ---------------------------------------------------------------- state
  const state = { user: null, providers: { email: false, google: false }, loaded: false };
  const listeners = [];
  const onUser = (fn) => { listeners.push(fn); if (state.loaded) fn(state.user); };
  const setUser = (u) => { state.user = u; state.loaded = true; listeners.forEach((fn) => fn(u)); };
  const loadMe = async () => {
    try { const d = await api("/api/me"); state.providers = d.providers || state.providers; setUser(d.user); }
    catch { setUser(null); }
  };
  const patchMe = async (body) => { const d = await api("/api/me", { method: "PATCH", body }); setUser(d.user); return d.user; };

  // ---------------------------------------------------------------- toast
  const toast = (msg) => {
    let t = $("#bwToast");
    if (!t) { t = document.createElement("div"); t.id = "bwToast"; t.className = "bw-toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("is-on");
    clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("is-on"), 2600);
  };

  // ---------------------------------------------------------------- nav account link
  const nav = $(".nav");
  if (nav) {
    const a = document.createElement("a");
    a.className = "nav-account"; a.href = "/account"; a.textContent = "Sign in";
    const cta = $(".nav > .btn", nav);
    nav.insertBefore(a, cta || null);
    a.addEventListener("click", (e) => { if (!state.user && location.pathname !== "/account") { e.preventDefault(); openAuth(); } });
    onUser((u) => {
      if (u) {
        const initial = (u.name || u.email).trim()[0].toUpperCase();
        a.innerHTML = `<span class="na-dot" aria-hidden="true">${u.picture ? `<img src="${esc(u.picture)}" alt="" referrerpolicy="no-referrer">` : esc(initial)}</span><span class="na-label">Account</span>`;
        a.setAttribute("aria-label", "Your account");
      } else {
        a.innerHTML = `<span class="na-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg></span><span class="na-label">Sign in</span>`;
        a.setAttribute("aria-label", "Sign in");
      }
    });
  }

  // ---------------------------------------------------------------- sign-in dialog
  document.body.insertAdjacentHTML("beforeend", `
<dialog class="auth" id="authDialog" aria-labelledby="authTitle">
  <button class="close" type="button" aria-label="Close" data-auth-close>×</button>
  <div class="auth-body">
    <p class="eyebrow">Your Borrowed account</p>
    <h2 id="authTitle">Sign in</h2>
    <p class="auth-sub" id="authSub">Save favorites and sizes, see your reservations and get styled faster.</p>
    <div id="authStep1">
      <a class="btn btn-outline btn-block auth-google" id="authGoogle" href="/api/auth/google" hidden>
        <svg width="16" height="16" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>
        Continue with Google</a>
      <p class="auth-or" id="authOr" hidden><span>or</span></p>
      <form id="authEmailForm" novalidate>
        <div class="field"><label for="authEmail">Email</label><input id="authEmail" type="email" autocomplete="email" required></div>
        <label class="check"><input type="checkbox" id="authNews" checked> Send me the Borrowed newsletter (one email a month, at most)</label>
        <button class="btn btn-block" type="submit" id="authSend">Email me a code</button>
      </form>
    </div>
    <form id="authStep2" novalidate hidden>
      <p class="auth-sent">We sent a 6-digit code to <b id="authTo"></b>.</p>
      <div class="field"><label for="authCode">Code</label><input id="authCode" inputmode="numeric" autocomplete="one-time-code" maxlength="6" pattern="[0-9]{6}" required></div>
      <button class="btn btn-block" type="submit" id="authVerify">Sign in</button>
      <button class="link-arrow auth-back" type="button" id="authBack">Use a different email</button>
    </form>
    <p class="form-msg" id="authMsg" role="status"></p>
    <p class="fine">By signing in you agree to get emails about your account. Unsubscribe from the newsletter any time.</p>
  </div>
</dialog>`);
  const ad = $("#authDialog");
  let afterAuth = null;
  const authMsg = (m) => { $("#authMsg").textContent = m; };
  const openAuth = (reason, then) => {
    afterAuth = then || null;
    $("#authSub").textContent = reason || "Save favorites and sizes, see your reservations and get styled faster.";
    $("#authStep1").hidden = false; $("#authStep2").hidden = true; authMsg("");
    const g = state.providers.google, em = state.providers.email;
    $("#authGoogle").hidden = !g; $("#authOr").hidden = !(g && em); $("#authEmailForm").hidden = !em;
    $("#authGoogle").href = "/api/auth/google?next=" + encodeURIComponent(location.pathname === "/" ? "/account" : location.pathname + location.hash);
    if (!g && !em) authMsg("Accounts are almost ready. Check back soon.");
    ad.showModal();
    if (em) setTimeout(() => $("#authEmail").focus(), 50);
    B.track("cta_click", { cta: "open_sign_in" });
  };
  ad.addEventListener("click", (e) => { if (e.target === ad || e.target.closest("[data-auth-close]")) ad.close(); });
  let pendingEmail = "";
  $("#authEmailForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = $("#authEmail").value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return authMsg("Please enter a valid email.");
    const btn = $("#authSend"); btn.disabled = true; authMsg("Sending your code…");
    try {
      await api("/api/auth/code", { method: "POST", body: { email } });
      pendingEmail = email; $("#authTo").textContent = email;
      $("#authStep1").hidden = true; $("#authStep2").hidden = false; authMsg("");
      $("#authCode").value = ""; $("#authCode").focus();
    } catch (err) {
      authMsg(err.message === "rate_limited" ? "Too many codes requested. Try again in an hour." : "We couldn't send a code right now. Please try again.");
    } finally { btn.disabled = false; }
  });
  $("#authBack").addEventListener("click", () => { $("#authStep1").hidden = false; $("#authStep2").hidden = true; authMsg(""); });
  $("#authCode").addEventListener("input", (e) => { e.target.value = e.target.value.replace(/\D/g, "").slice(0, 6); if (e.target.value.length === 6) $("#authStep2").requestSubmit(); });
  $("#authStep2").addEventListener("submit", async (e) => {
    e.preventDefault();
    const code = $("#authCode").value;
    if (code.length !== 6) return authMsg("Enter the 6-digit code from your email.");
    const btn = $("#authVerify");
    if (btn.disabled) return;
    btn.disabled = true; authMsg("Checking…");
    try {
      const d = await api("/api/auth/verify", { method: "POST", body: { email: pendingEmail, code, newsletter: $("#authNews").checked } });
      setUser(d.user); ad.close();
      B.track(d.isNew ? "sign_up" : "login", { method: "email_code" });
      toast(d.isNew ? "Welcome to Borrowed." : "Signed in.");
      if (afterAuth) { const f = afterAuth; afterAuth = null; f(d.user); }
    } catch (err) {
      const m = err.message;
      authMsg(m === "wrong_code" ? `That code isn't right.${err.data?.left ? " " + err.data.left + " tries left." : ""}` : m === "expired" ? "That code expired. Go back and request a new one." : "Something went wrong. Please try again.");
      $("#authCode").select();
    } finally { btn.disabled = false; }
  });
  const requireUser = (reason, fn) => (state.user ? fn(state.user) : openAuth(reason, fn));

  // ---------------------------------------------------------------- favorites
  const isFav = (name) => !!state.user?.favorites?.includes(name);
  const toggleFav = (it) => requireUser("Sign in to save favorites.", async (u) => {
    const favs = new Set(u.favorites || []);
    const adding = !favs.has(it.name);
    adding ? favs.add(it.name) : favs.delete(it.name);
    try { await patchMe({ favorites: [...favs] }); toast(adding ? "Saved to favorites." : "Removed from favorites."); if (adding) B.track("add_to_wishlist", { item_name: it.name, value: it.rent, currency: "USD" }); }
    catch { toast("Couldn't save that. Try again."); }
  });

  // Reserve dialog: save button + prefill
  let openItem = null;
  const favBtn = document.createElement("button");
  favBtn.type = "button"; favBtn.className = "fav-btn";
  const paintFav = () => { const on = openItem && isFav(openItem.name); favBtn.classList.toggle("is-on", !!on); favBtn.setAttribute("aria-pressed", !!on); favBtn.innerHTML = `<span aria-hidden="true">${on ? "♥" : "♡"}</span> ${on ? "Saved" : "Save"}`; };
  favBtn.addEventListener("click", () => openItem && toggleFav(openItem));
  const rPrice = $("#reserveDialog .r-price");
  if (rPrice) rPrice.insertAdjacentElement("afterend", favBtn);
  const prefill = () => {
    const u = state.user, n = $("#fName"), em = $("#fEmail");
    if (u && n && em) { if (u.name && !n.value) n.value = u.name; if (!em.value) em.value = u.email; }
  };
  onUser(() => { paintFav(); if ($("#reserveDialog")?.open) prefill(); });
  document.addEventListener("borrowed:open", (e) => { openItem = e.detail; paintFav(); prefill(); });
  document.addEventListener("borrowed:reserved", () => { if (state.user) setTimeout(loadMe, 800); });

  // ---------------------------------------------------------------- mini cards (stylist + account)
  const thumb = (it) => it.type === "look"
    ? `<img src="${B.IMG(it.img, 300)}" alt="" loading="lazy">`
    : B.art(it);
  const miniCard = (it) => `<button type="button" class="mini" data-key="${it.key}">
      <span class="mini-img">${thumb(it)}</span>
      <span class="mini-meta"><span class="mini-brand">${esc(it.type === "look" ? B.occLabel(it.c) : it.brand || it.cat)}</span><span class="mini-name">${esc(it.short || it.name)}</span><span class="mini-price">${B.fmt(it.rent)} <small>/ 4 days</small></span></span>
    </button>`;
  document.addEventListener("click", (e) => {
    const m = e.target.closest(".mini[data-key]");
    if (m) { const it = B.ITEMS[m.dataset.key]; if (it) { if ($("#stylist")?.contains(m)) B.track("cta_click", { cta: "stylist_card" }); B.open(it, gFor(it)); } }
  });

  // ---------------------------------------------------------------- AI stylist
  const CATALOG = Object.values(B.ITEMS).map((it) => ({ k: it.key, t: it.type, g: it.g, c: it.type === "look" ? B.occLabel(it.c) : it.cat, n: it.name + (it.ref ? " (" + it.ref + ")" : ""), r: it.rent, v: it.retail, d: it.desc }));
  const STARTERS = ["Fit for a concert this weekend", "Black-tie gala, under $150", "Birthday dinner, all silver everything", "First Rolex for a wedding"];
  document.body.insertAdjacentHTML("beforeend", `
<button class="stylist-fab" id="stylistFab" type="button" aria-expanded="false" aria-controls="stylist">
  <span class="sf-spark" aria-hidden="true">✦</span><span>Style me</span>
</button>
<section class="stylist" id="stylist" role="dialog" aria-label="Borrowed AI stylist" hidden>
  <header class="st-head">
    <div><p class="st-title">The Borrowed Stylist</p><p class="st-sub">AI · picks from Collection 01</p></div>
    <div class="st-actions"><button type="button" class="st-reset" id="stReset" title="Start over">New chat</button><button type="button" class="close st-close" id="stClose" aria-label="Close stylist">×</button></div>
  </header>
  <div class="st-log" id="stLog" aria-live="polite"></div>
  <div class="st-starters" id="stStarters">${STARTERS.map((s) => `<button type="button" class="st-chip">${esc(s)}</button>`).join("")}</div>
  <form class="st-form" id="stForm">
    <label class="sr-only" for="stInput">Tell the stylist about your event</label>
    <textarea id="stInput" rows="1" maxlength="600" placeholder="Where are you going, and what's the vibe?"></textarea>
    <button class="st-send" type="submit" aria-label="Send">→</button>
  </form>
  <p class="st-fine">AI suggestions can be off. Check sizes and details before you reserve.</p>
</section>`);
  const panel = $("#stylist"), fab = $("#stylistFab"), log = $("#stLog"), input = $("#stInput");
  let convo = ss.get("bw_stylist") || [];
  const GREETING = "Hey, I'm the Borrowed stylist. Tell me where you're headed and the vibe you want, and I'll pull a fit from the collection.";
  const renderMsg = (m) => {
    if (m.role === "user") return `<div class="st-msg st-user">${esc(m.content)}</div>`;
    const keys = [];
    const text = esc(m.content).replace(/\s*\[\[(i\d+)\]\]/g, (_, k) => { if (B.ITEMS[k] && !keys.includes(k)) keys.push(k); return ""; }).replace(/ +([.,;:!?])/g, "$1").replace(/\n/g, "<br>");
    return `<div class="st-msg st-bot">${text}</div>${keys.length ? `<div class="st-cards">${keys.map((k) => miniCard(B.ITEMS[k])).join("")}</div>` : ""}`;
  };
  const paint = () => {
    log.innerHTML = renderMsg({ role: "assistant", content: GREETING }) + convo.map(renderMsg).join("");
    $("#stStarters").hidden = convo.length > 0;
    log.scrollTop = log.scrollHeight;
  };
  const openPanel = (on) => {
    panel.hidden = !on; fab.setAttribute("aria-expanded", on); fab.classList.toggle("is-hidden", on);
    if (on) { paint(); setTimeout(() => input.focus(), 30); B.track("cta_click", { cta: "open_stylist" }); }
  };
  fab.addEventListener("click", () => openPanel(true));
  $("#stClose").addEventListener("click", () => openPanel(false));
  $("#stReset").addEventListener("click", () => { convo = []; ss.set("bw_stylist", convo); paint(); input.focus(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !panel.hidden && !document.querySelector("dialog[open]")) openPanel(false); });
  document.querySelectorAll("[data-open-stylist]").forEach((b) => b.addEventListener("click", (e) => { e.preventDefault(); openPanel(true); }));

  let busy = false;
  const ask = async (text) => {
    text = text.trim();
    if (!text || busy) return;
    busy = true;
    convo.push({ role: "user", content: text });
    paint();
    log.insertAdjacentHTML("beforeend", `<div class="st-msg st-bot st-typing" id="stTyping"><span></span><span></span><span></span></div>`);
    log.scrollTop = log.scrollHeight;
    try {
      const d = await api("/api/stylist", { method: "POST", body: { messages: convo.slice(-20), catalog: CATALOG } });
      convo.push({ role: "assistant", content: d.reply || "Sorry, I blanked on that one. Try asking another way?" });
      B.track("stylist_message", { turns: convo.length });
    } catch (err) {
      convo.pop();
      paint();
      log.insertAdjacentHTML("beforeend", `<div class="st-msg st-bot st-err">${err.message === "rate_limited" ? "I need a short break. Try again in a little while." : err.message === "not_configured" ? "The stylist is getting ready. Check back soon." : "I couldn't reach the styling room. Try again in a moment."}</div>`);
      input.value = text;
      busy = false; log.scrollTop = log.scrollHeight;
      return;
    }
    ss.set("bw_stylist", convo);
    busy = false;
    paint();
  };
  $("#stForm").addEventListener("submit", (e) => { e.preventDefault(); const v = input.value; input.value = ""; input.style.height = ""; ask(v); });
  input.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("#stForm").requestSubmit(); } });
  input.addEventListener("input", () => { input.style.height = ""; input.style.height = Math.min(input.scrollHeight, 120) + "px"; });
  $("#stStarters").addEventListener("click", (e) => { const c = e.target.closest(".st-chip"); if (c) ask(c.textContent); });

  // ---------------------------------------------------------------- account page
  const acct = $("#account");
  if (acct) {
    const SIZE_FIELDS = [
      ["top", "Tops & hoodies", ["XS", "S", "M", "L", "XL", "XXL"]],
      ["jacket", "Suit jacket", [36, 38, 40, 42, 44, 46, 48].flatMap((c) => ["S", "R", "L"].map((l) => c + l))],
      ["waist", "Jeans waist", Array.from({ length: 18 }, (_, i) => String(23 + i))],
      ["inseam", "Inseam", ["28", "29", "30", "31", "32", "33", "34"]],
      ["dress", "Dress (US)", ["0", "2", "4", "6", "8", "10", "12", "14", "16"]],
      ["shoe", "Shoe (US)", ["5", "5.5", "6", "6.5", "7", "7.5", "8", "8.5", "9", "9.5", "10", "10.5", "11", "11.5", "12", "13", "14"]],
      ["ring", "Ring (US)", ["5", "6", "7", "8", "9", "10", "11", "12", "13"]],
    ];
    const params = new URLSearchParams(location.search);
    const signinErr = { expired: "That sign-in link expired. Please try again.", cancelled: "Google sign-in was cancelled.", google_error: "Google sign-in didn't work. Try the email code instead." }[params.get("signin")];
    const fmtDate = (d) => { try { return new Date(d + (d.length === 10 ? "T12:00:00" : "")).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }); } catch { return d; } };

    const renderSignedOut = () => {
      acct.innerHTML = `<div class="acct-out">
        <p class="eyebrow">Your account</p>
        <h1 class="acct-h1">Sign in to <em>Borrowed</em></h1>
        <p class="lede">Save the pieces you love, keep your sizes on file so reserving takes seconds, see every reservation in one place and choose what we email you.</p>
        ${signinErr ? `<p class="form-msg acct-err">${esc(signinErr)}</p>` : ""}
        <button class="btn" type="button" id="acctSignIn">Sign in or create an account</button>
      </div>`;
      $("#acctSignIn").addEventListener("click", () => openAuth());
    };

    const renderSignedIn = (u) => {
      const favs = (u.favorites || []).map((n) => byName[n]).filter(Boolean);
      const res = u.reservations || [];
      acct.innerHTML = `
      <div class="acct-head">
        <div><p class="eyebrow">Your account</p><h1 class="acct-h1">${u.name ? `Hey, <em>${esc(u.name.split(" ")[0])}</em>.` : "Your <em>Borrowed</em>"}</h1><p class="acct-email">${esc(u.email)}</p></div>
        <button class="link-arrow" type="button" id="acctOut">Sign out</button>
      </div>
      <div class="acct-grid">
        <section class="acct-card acct-wide">
          <div class="acct-card-head"><h2>Favorites</h2><span class="acct-count">${favs.length}</span></div>
          ${favs.length ? `<div class="acct-favs">${favs.map(miniCard).join("")}</div>` : `<p class="acct-empty">Tap <b>♡ Save</b> on any piece to keep it here, or ask the stylist for ideas.</p><button class="btn btn-outline btn-small" type="button" data-open-stylist>Get styled</button>`}
        </section>
        <section class="acct-card acct-wide">
          <div class="acct-card-head"><h2>Reservations</h2><span class="acct-count">${res.length}</span></div>
          ${res.length ? `<ul class="acct-res">${res.map((r) => `<li><span class="ar-look">${esc(r.look)}</span><span class="ar-meta">${esc(r.size || "")}${r.eventType ? " · " + esc(r.eventType) : ""}</span><span class="ar-date">${esc(fmtDate(r.eventDate))}</span></li>`).join("")}</ul>` : `<p class="acct-empty">No reservations yet. Reserving is free, and early reservations get 20% off at launch.</p><a class="btn btn-small" href="/him">Browse the collection</a>`}
        </section>
        <section class="acct-card">
          <h2>Profile &amp; sizes</h2>
          <p class="acct-note">We use these to pre-fill reservations and to style you.</p>
          <form id="acctProfile" novalidate>
            <div class="field"><label for="acctName">Name</label><input id="acctName" value="${esc(u.name)}" autocomplete="name"></div>
            <div class="acct-sizes">${SIZE_FIELDS.map(([k, label, opts]) => `<div class="field"><label for="sz_${k}">${label}</label><select id="sz_${k}" data-size="${k}"><option value="">Not set</option>${opts.map((o) => `<option${u.sizes?.[k] === o ? " selected" : ""}>${o}</option>`).join("")}</select></div>`).join("")}</div>
            <button class="btn btn-small" type="submit">Save</button> <span class="form-msg" id="acctProfileMsg" role="status"></span>
          </form>
        </section>
        <section class="acct-card">
          <h2>Email</h2>
          <label class="switch"><input type="checkbox" id="acctNews" ${u.newsletter ? "checked" : ""}><span class="sw" aria-hidden="true"></span><span><b>The Borrowed newsletter</b><br><small>New drops, the Collection 01 launch and your 20% code. One email a month, at most.</small></span></label>
          <p class="acct-note">You'll always get emails about your reservations and sign-in codes.</p>
        </section>
      </div>`;
      $("#acctOut").addEventListener("click", async () => { await api("/api/auth/logout", { method: "POST" }).catch(() => {}); setUser(null); toast("Signed out."); });
      $("#acctProfile").addEventListener("submit", async (e) => {
        e.preventDefault();
        const sizes = {}; acct.querySelectorAll("[data-size]").forEach((s) => { if (s.value) sizes[s.dataset.size] = s.value; });
        $("#acctProfileMsg").textContent = "Saving…";
        try { await patchMe({ name: $("#acctName").value, sizes }); toast("Saved."); } catch { $("#acctProfileMsg").textContent = "Couldn't save. Try again."; }
      });
      $("#acctNews").addEventListener("change", async (e) => {
        try { await patchMe({ newsletter: e.target.checked }); toast(e.target.checked ? "You're on the newsletter." : "Unsubscribed from the newsletter."); if (e.target.checked) B.track("sign_up", { method: "newsletter_account" }); }
        catch { e.target.checked = !e.target.checked; toast("Couldn't update that. Try again."); }
      });
      acct.querySelectorAll("[data-open-stylist]").forEach((b) => b.addEventListener("click", () => openPanel(true)));
    };
    onUser((u) => (u ? renderSignedIn(u) : renderSignedOut()));
  }

  if (new URLSearchParams(location.search).get("welcome")) setTimeout(() => toast("Welcome to Borrowed."), 400);
  loadMe();
})();
