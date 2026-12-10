# Nails and Knots — DIY blog (nailsandknots.com)

Build day: Dec 10, 2026. Builder adapted Dec 9, 2026 from the Cozy Nest
builder (`~/workspace/pinterest-blog/build.py`) — same features, workshop
look, different site.

## How to build

```
python3 build.py
```

Output lands in this folder: `index.html`, `posts/<slug>/`, `categories/<slug>/`,
static pages, `sitemap.xml`, `robots.txt`, `search-index.json`.

## Files

- `build.py` — the builder. Design tokens live in the `DESIGN_TOKENS` dict
  at the top (PLACEHOLDER values until the Shanty 2 Chic browser study lands).
- `styles.css` — workshop stylesheet. `:root` tokens mirror `build.py`.
- `search.js` — client-side search, same behavior as Cozy Nest.
- `content/posts/` — articles in markdown with YAML frontmatter.
- `content/pages/` — trust pages (about, contact, policies).
- `keyword-screen-diy.md` — Pinterest keyword screens, six launch articles.
- `nails-and-knots-build-prep.md` — build plan for Dec 10.

## Launch articles (screened, in build order)

1. DIY Vase Ideas — STRONG (test scaffold exists, real article to be written)
2. DIY Mason Jar Candle Holder Ideas — STRONG
3. DIY Christmas Garland Ideas — WINNABLE, making angle only
4. Thrift Flip Ideas Easy — WINNABLE
5. Easy DIY Coasters Ideas — WINNABLE
6. DIY Wall Decor Ideas with Cardboard — WINNABLE

## Pending (do not guess — Adil supplies)

- Design tokens: correct `DESIGN_TOKENS` in `build.py` and `:root` in
  `styles.css` from the Shanty 2 Chic browser study when it lands.
- Pinterest domain verification meta tag (from the Nails and Knots
  Pinterest account) — `PINTEREST_VERIFY` in `build.py`.
- Pinterest profile URL — `PINTEREST_PROFILE_URL` in `build.py`.
- Formspree newsletter endpoint — `NEWSLETTER_ENDPOINT` in `build.py`.
- Formspree contact endpoint — `CONTACT_ENDPOINT` in `build.py`.
- Logo: `/images/logo.jpg` still needs designing.
- Favicon: `/favicon.ico` still needed (page_shell references it).
- GitHub repo, Vercel project, Namecheap DNS, Search Console — build day.
- Trust pages are SCAFFOLD DRAFTS — finish the wording on build day.
- No own Pinterest pins until warm-up ends about Dec 15, 2026.
