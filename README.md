# Borrowed Rentals

Designer looks, luxury streetwear and watches, rented for four days.
A pre-launch demand test: reservations are free and non-binding, and early reservations get 20% off at launch (Spring 2027).

**Team:** Jomar Mena, Sagar, Rhyon, Luis

| | |
|---|---|
| Website | https://borrowed-rentals.netlify.app |
| Instagram | https://www.instagram.com/borrowed.rentals.co/ |
| Project plan | https://docs.google.com/document/d/1jXYgDoA4ZmFZc-3QC9g4mtQ1GZbK_SKKQdS-mxyJq6o |

## How it fits together

```
Instagram (@borrowed.rentals.co)
   │  link in bio (tagged utm_source=ig)
   ▼
Website (Netlify)  ── /him · /her · /watches · home
   │  reserve form + email signup            AI stylist chat        sign-in / account
   ▼                                          ▼                      ▼
/api/submit                               /api/stylist           /api/auth/* · /api/me
   │  POST JSON           │ signups          │ Claude via           │ email codes + welcome
   ▼                      ▼                  ▼ Netlify AI Gateway   ▼ emails via Resend
Airtable automation    Resend audience                          Netlify Blobs (accounts:
(Reservations /        (newsletter list)                        favorites, sizes,
 Email List)                                                    reservations)
                                    │
Google Analytics 4 (G-0BJMXHXVPB) ──┴──► Business dashboard
```

## Repository layout

| Path | What it is |
|---|---|
| `site/` | The live website: `index.html` (home), `him.html`, `her.html`, `watches.html`, `app.js` (catalog, sizing, reserve form), `styles.css` |
| `site/images/` | Product photos. A photo named `<item-slug>.jpg` appears on the site automatically; see `docs/photo-filenames.md` |
| `site/assist.js` | AI stylist chat, sign-in dialog, favorites, account page (`account.html`) |
| `netlify/functions/submit.mjs` | Form backend: forwards to Airtable, adds signups to the newsletter, emails reservation confirmations |
| `netlify/functions/stylist.mjs` | AI stylist: sends the chat and the catalog to Claude through Netlify AI Gateway |
| `netlify/functions/auth.mjs` | Sign-in with a 6-digit email code or Google; signed session cookie |
| `netlify/functions/me.mjs` | The signed-in account: favorites, sizes, reservations, newsletter on/off |
| `netlify/lib/` | Shared helpers (sessions, Netlify Blobs store, Resend, email layout) |
| `marketing/newsletter/` | Newsletter issues (`issues/*.json`) and `send.mjs`, which sends them through Resend |
| `netlify.toml` | Netlify build settings and the `/him`, `/her`, `/watches` routes |
| `airtable/` | Database tables, fields and the automation that receives form data |
| `marketing/instagram/` | The 9 grid posts in posting order, the story ad, and every caption (`captions.md`) |
| `marketing/brand/` | Profile picture |
| `marketing/reel/` | Reel end card and the Higgsfield shot list |
| `docs/` | Investor pitch deck (`Borrowed-Investor-Pitch.pptx`), earlier pitch deck, photo filename list |
| `docs/investor/` | 12-month financial model (`model.py` → `model.json`) and the full speaker script |

## Deploying

The site is hosted on Netlify (project `borrowed-rentals`). To deploy automatically from this repo:
Netlify → Project configuration → Build & deploy → **Link repository** → choose this repo.
Publish directory and functions directory are read from `netlify.toml`.

Environment variables (Netlify → Project configuration → Environment variables). None of them are stored in this repo.

| Variable | Needed for | Where it comes from |
|---|---|---|
| `AIRTABLE_WEBHOOK_URL` | Reserve form and signups | The Airtable automation's webhook URL |
| `AUTH_SECRET` | Sign-in | Any random string of 32+ characters (e.g. `openssl rand -hex 32`). Changing it signs everyone out |
| `RESEND_API_KEY` | Sign-in codes, confirmations, newsletter | resend.com → API Keys |
| `EMAIL_FROM` | Same | A sender on your verified Resend domain, e.g. `Borrowed <hello@yourdomain.com>` |
| `RESEND_AUDIENCE_ID` | Newsletter list | resend.com → Audiences |
| `EMAIL_REPLY_TO` | Optional | Where replies to emails go |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | "Continue with Google" | Google Cloud → APIs & Services → Credentials → OAuth client (Web). Authorized redirect URI: `https://borrowed-rentals.netlify.app/api/auth/google/callback` |
| `STYLIST_MODEL` | Optional | Claude model for the stylist (default `claude-haiku-4-5`) |

The AI stylist needs no key: **Netlify AI Gateway** supplies `ANTHROPIC_API_KEY` and `ANTHROPIC_BASE_URL` to functions automatically on deploys built by Netlify (usage is billed as Netlify credits). Setting your own `ANTHROPIC_API_KEY` overrides it.

Each feature switches itself off cleanly until its variables are set: the Google button is hidden without `GOOGLE_CLIENT_ID`, email sign-in is hidden without Resend, and the stylist says it's "getting ready" without a key.

Accounts are stored in Netlify Blobs (`users` store), so the site needs a Netlify build (the `@netlify/blobs` dependency in `package.json` is installed during the build).

## Newsletter

Signups from the site, and accounts that opt in, are added to the Resend audience. To send an issue:

```
RESEND_API_KEY=... RESEND_AUDIENCE_ID=... EMAIL_FROM="Borrowed <hello@yourdomain.com>" \
  node marketing/newsletter/send.mjs marketing/newsletter/issues/2026-12-collection-01.json --test you@email.com
# then, when it looks right:
  node marketing/newsletter/send.mjs marketing/newsletter/issues/2026-12-collection-01.json --send
```

`--preview` writes an HTML preview next to the issue file without sending anything. You can also write and send issues in the Resend dashboard (Broadcasts).

## Analytics

- **Google Analytics 4:** Measurement ID `G-0BJMXHXVPB`, installed on every page.
  Custom events: `view_item`, `view_collection`, `generate_lead`, `reserve_look`, `sign_up`, `login`, `add_to_wishlist`, `stylist_message`, `cta_click`.
- **Reservation source:** every reservation stores its UTM source in Airtable, so Instagram traffic shows up as `ig / social`.

## Disclaimer

Pre-launch venture. Brand names describe pieces the business plans to source; Borrowed is not affiliated with or endorsed by any brand named here.
