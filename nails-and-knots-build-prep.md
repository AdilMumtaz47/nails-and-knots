# Nails and Knots — Build Prep, Dec 9, 2026 (for build day Dec 10)

## Decided already
- Site: Nails and Knots, nailsandknots.com. Domain bought Dec 6, 2026, order 221515874, $12.28, active to Dec 6, 2027, auto-renew ON, Domain Privacy ON.
- Email: nailsknots@gmail.com (Pinterest, Search Console, contact). GitHub AdilMumtaz47, Vercel team cozy-nest1, same as Cozy Nest.
- Design reference: Shanty 2 Chic, Adil's pick Dec 8. Take its look and structure (filters by project type, room and skill level, trending projects up top, big project cards, warm wood tones). Not its furniture-only focus, not its personal sisters branding. Nails and Knots stays brand-only.
- Same features as Cozy Nest, different layout and design, not a clone.
- Launch buffer: 6 screened articles. First to build is DIY Vase Ideas.
  1. DIY Vase Ideas, STRONG
  2. DIY Mason Jar Candle Holder Ideas, STRONG
  3. DIY Christmas Garland Ideas, WINNABLE, making angle only (Cozy Nest covers garland display)
  4. Thrift Flip Ideas Easy, WINNABLE
  5. Easy DIY Coasters Ideas, WINNABLE
  6. DIY Wall Decor Ideas with Cardboard, WINNABLE
- Full screen record: ~/workspace/diy-blog/keyword-screen-diy.md
- Competitor brief: ~/workspace/goals/twelve-site-website-portfolio/files/Nails_and_Knots_DIY_Competitor_Brief_Dec06.md
- Pinterest account confirmed set by Adil Dec 9 evening (created Dec 8 under nailsknots@gmail.com, name Nails and knots, handle @nailsknots, email Confirmed). Warm-up until about Dec 15. No own pins until then. Claim code fetched Dec 9 evening: 0e25182b40d9cd7f2f1340fe8f37c9da, already placed in build.py PINTEREST_VERIFY. The claim itself is NOT submitted yet. It gets submitted on build day after the site is live, from the Nails and knots account settings.
- Article format follows the Cozy Nest playbook: narrow long-tail listicles, real photos sharpness-first, FAQs plus Key Takeaways plus tip boxes, most-specific categories, pin-it button linked to the article's own pin once live.

## Design LOCKED Dec 9, 2026 (browser study done)
- Study ran Dec 9 evening in Adil's browser, shanty-2-chic.com and thediyplaybook.com, top to footer, read-only. Hex codes sampled from Shanty 2 Chic's own pages.
- Structure follows Shanty 2 Chic, Adil's pick: announcement bar on top, centred logo, centred nav row, blush BROWSE BY filter bar (by project type, by room, by skill level, by tools), Trending Projects carousel with tall portrait cards, Latest cards 4 across, dark taupe 4-column footer (Topics, Shortcuts, Follow Along, search box). Cards show photo and title only, no date or category on the card.
- From DIY Playbook: serif section headings with small-caps eyebrow labels, calmer editorial touch, category tiles and Browse by Room grid idea.
- Locked palette: white page #ffffff, charcoal text #444444, dark warm-brown headings #3a2e26, tan announcement bar #aa927f, blush filter bar #dfb8b4, rose accent #c58a8a, pale blush hero #f7e8e3, warm taupe footer #897263, greige hairlines #d9d5cf.
- Tokens locked in build.py DESIGN_TOKENS and styles.css :root. Both files updated Dec 9 evening. Builder re-verified after the change.
- Layout work DONE Dec 9 evening (subagent): announcement bar, centred logo and nav with dark links on white, blush BROWSE BY bar, Trending Projects section, taupe 4-column footer. All in build.py and styles.css, builder re-verified clean. The BROWSE BY bar currently shows only Vases, the one category with a live article; the other five categories appear automatically as their articles are written.
- Shanty 2 Chic is furniture-plans heavy and personal (two founders). Nails and Knots takes the structure only, stays brand-only and broader DIY crafts.

## Browser study running Dec 9 evening
- Adil's browser is studying shanty-2-chic.com and thediyplaybook.com homepages: colors, fonts, nav, filters, trending section, card size and content, footer, search box, first project titles. Result arrives as a handoff. Lock the design from that report before building.

## Build plan for Dec 10 (in order)
1. Read the browser study result. Lock design tokens: colors, fonts, header, nav, card style, homepage sections.
2. Copy Cozy Nest build.py (902 lines, ~/workspace/pinterest-blog/build.py) to ~/workspace/diy-blog/build.py and adapt: site name Nails and Knots, new design tokens, new categories, new Pinterest verification code, new Formspree endpoints, new sitemap and robots, new JSON-LD Organization name.
3. Categories from the six launch articles: Vases, Candle Holders, Christmas Crafts, Thrift Flips, Coasters, Wall Decor. Homepage grouped by category with the Christmas article first (seasonal, same as Cozy Nest).
4. Write article 1, DIY Vase Ideas, 30 ideas with 30 real photos, tip boxes, FAQs, Key Takeaways. Other five articles follow the same format.
5. Trust pages: About, Contact, Privacy Policy, Terms. No personal names, no address, no country mention.
6. GitHub repo: Adil creates the repo (same pattern as Cozy Nest). Push with the helper pattern from the Cozy Nest push script.
7. Vercel project: new project under team cozy-nest1, connect nailsandknots.com, handle the Vercel 2FA prompt at launch (deferred to this launch).
8. DNS: point nailsandknots.com to Vercel (Namecheap, Adil's account).
9. Search Console: verify under nailsknots@gmail.com, submit sitemap.
10. Pinterest: claim nailsandknots.com with the new verification meta tag. No pins until warm-up ends about Dec 15.

## Open items needing Adil (do not guess)
- Formspree: new newsletter and contact forms under nailsknots@gmail.com, or reuse pattern from Cozy Nest with new endpoints.
- GitHub repo creation for nails-and-knots.
- Namecheap DNS for nailsandknots.com to Vercel.
- Vercel 2FA prompt when it appears.
- Pinterest website claim code for the new site.

## Do not do
- Do not clone Cozy Nest's cream and dark-olive design. Workshop look, warm wood tones, bolder type.
- Do not post own Pinterest pins before Dec 15.
- Do not use Google for keyword research. Pinterest search and autocomplete only.
