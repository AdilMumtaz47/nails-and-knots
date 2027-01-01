#!/usr/bin/env python3
"""Static-site builder for the Pinterest DIY blog (Nails and Knots).
Adapted Dec 9, 2026 from the Cozy Nest builder (~/workspace/pinterest-blog/build.py)
— same features, different site and design. See README.md in this folder."""
import hashlib
import html
import json
import os
import re
import sys
import urllib.parse
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(ROOT, "styles.css"), "rb") as _css_f:
        CSS_VERSION = hashlib.md5(_css_f.read()).hexdigest()[:12]
except OSError:
    CSS_VERSION = "1"
try:
    with open(os.path.join(ROOT, "search.js"), "rb") as _js_f:
        JS_VERSION = hashlib.md5(_js_f.read()).hexdigest()[:12]
except OSError:
    JS_VERSION = "1"
POSTS_DIR = os.path.join(ROOT, "content", "posts")
PAGES_DIR = os.path.join(ROOT, "content", "pages")
SITE_NAME = "Nails and Knots"
SITE_URL = "https://www.nailsandknots.com"
SITE_DESC = "DIY project ideas, vases, candle holders, thrift flips, coasters and wall decor, one project list at a time."
HOME_TITLE = "Nails and Knots, Easy DIY Home Decor and Craft Ideas"
HOME_DESC = "Explore easy DIY home decor and craft ideas for vases, lamps, wall decor, plant stands and seasonal projects you can make at home."
SITE_EMAIL = "nailsknots@gmail.com"
ORG_ID = SITE_URL + "/#organization"
WEBSITE_ID = SITE_URL + "/#website"
# ---------------------------------------------------------------------------
# DESIGN TOKENS — LOCKED Dec 9, 2026 from the browser study of Shanty 2 Chic
# and DIY Playbook in Adil's browser, plus hex codes sampled from Shanty 2
# Chic's own pages (blush #dfb8b4, rose #c58a8a, taupe #897263, tan #aa927f,
# greige #d9d5cf, charcoal text #444444). Structure follows Shanty 2 Chic,
# Adil's pick: announcement bar, centred logo, centred nav, blush BROWSE BY
# filter bar, Trending carousel with tall portrait cards, Latest 4 across,
# dark taupe 4-column footer. Headings take the DIY Playbook serif touch.
# Workshop edge kept in the dark warm-brown headings and tan announcement.
# ---------------------------------------------------------------------------
DESIGN_TOKENS = {
    "ink": "#444444",        # charcoal text, from Shanty 2 Chic pages
    "muted": "#6f6257",      # warm grey-brown secondary text
    "faint": "#7d6f61",      # faint warm grey
    "wood_dark": "#3a2e26",  # dark warm brown (headings, nav text)
    "wood": "#74604f",       # warm taupe (footer), from Shanty 2 Chic pages
    "wood_light": "#7a6353", # tan (announcement bar), from Shanty 2 Chic pages
    "cream": "#f7e8e3",      # pale blush hero background
    "bg": "#ffffff",         # white page background, like Shanty 2 Chic
    "card": "#ffffff",       # card white
    "line": "#d9d5cf",       # greige hairline borders, from Shanty 2 Chic pages
    "accent": "#a85f5f",     # rose accent (links, buttons), from Shanty 2 Chic pages
    "blush": "#dfb8b4",      # dusty blush (BROWSE BY filter bar), from Shanty 2 Chic pages
    "heading_font": "Georgia, 'Times New Roman', serif",
    "body_font": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
}
# Categories for the six launch articles (derived from article frontmatter;
# listed here so the shape of the site is visible at a glance):
# Vases, Candle Holders, Christmas Crafts, Thrift Flips, Coasters, Wall Decor.
# Seasonal featured article for the homepage hero (build_home): the best
# article for the current season sits at the top of the site when it opens,
# not just the newest one. Christmas first while it is December; rotate
# later. build_home falls back to articles[0] if no article matches, so a
# typo here never breaks the homepage.
FEATURED_SLUG = "diy-fairy-garden-ideas-easy"
LOGO_URL = "/images/logo.jpg"  # Logo designed Dec 10, 2026: twine wreath with hammer and nail, Cozy Nest style
# TODO: Pinterest domain verification code — Adil to supply the meta tag
# from the Nails and Knots Pinterest account (website claim). Paste the
# full <meta name="p:domain_verify" ...> tag here. Must stay in <head>
# on every page once supplied.
PINTEREST_VERIFY = '<meta name="p:domain_verify" content="0e25182b40d9cd7f2f1340fe8f37c9da"/>'
# TODO: Pinterest profile URL — Adil to supply the Nails and Knots
# Pinterest profile address (account created Dec 8, 2026 under
# nailsknots@gmail.com, name "Nails and knots"). Used in the header
# Follow button and the footer.
PINTEREST_PROFILE_URL = "https://www.pinterest.com/nailsknots/"
# Formspree newsletter endpoint, form under nailsknots@gmail.com
# ("Nails and Knots Newsletter"). Collects ONLY an email.
NEWSLETTER_ENDPOINT = "https://formspree.io/f/mrpklqja"
# Formspree contact endpoint, form under nailsknots@gmail.com
# ("Nails and Knots Contact"). Used by CONTACT_FORM_HTML below.
CONTACT_ENDPOINT = "https://formspree.io/f/xbgykowz"


def cat_slug(category):
    return re.sub(r"[^a-z0-9]+", "-", (category or "General").lower()).strip("-")


def categories_of(articles):
    cats = {}
    for a in articles:
        c = a["meta"].get("category", "General")
        cats.setdefault(c, []).append(a)
    return dict(sorted(cats.items()))


def esc(s):
    return html.escape(s or "", quote=True)


def plain_text(s):
    """Visible words only, for schema text that must match the page.
    Strips the small markdown the builder renders, nothing else."""
    s = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", s or "")
    s = s.replace("**", "").replace("*", "")
    return re.sub(r"\s+", " ", s).strip()


def publisher_org():
    """Explicit publisher Organization with name, logo and url on every
    article and page schema, so tools that do not resolve @id references
    still read the publisher. Matches the visible site name and logo."""
    return {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME,
            "url": SITE_URL + "/",
            "logo": {"@type": "ImageObject", "url": SITE_URL + LOGO_URL}}

def ld_json(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False) + "</script>")


def site_graph_json():
    """Organization and WebSite entity graph, identical on every page so
    search and answer engines can tie each article to one publisher.
    Only facts the site itself states, name, logo and Pinterest profile."""
    return ld_json({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME,
             "url": SITE_URL + "/",
             "logo": {"@type": "ImageObject", "url": SITE_URL + LOGO_URL},
             "sameAs": [PINTEREST_PROFILE_URL]},
            {"@type": "WebSite", "@id": WEBSITE_ID, "name": SITE_NAME,
             "url": SITE_URL + "/", "description": SITE_DESC,
             "inLanguage": "en",
             "publisher": publisher_org()},
        ],
    })


def faq_json_ld(faqs):
    """FAQ schema built only from questions visible on the same page."""
    if not faqs:
        return ""
    return ld_json({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": plain_text(q),
             "acceptedAnswer": {"@type": "Answer", "text": plain_text(ans)}}
            for q, ans in faqs],
    })


def breadcrumb_json_ld(items):
    """Breadcrumb schema matching the visible crumb, items are name and url."""
    return ld_json({
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)],
    })


def fmt_date(iso):
    """2026-11-27 -> 'Nov 27, 2026'. The friend and the big decor sites all
    show a human date on cards and articles, never the raw ISO stamp."""
    try:
        y, mo, d = iso.split("-")
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        return f"{months[int(mo) - 1]} {int(d)}, {y}"
    except Exception:
        return iso or ""


def read_minutes(body):
    """Rough reading time from the article's words, ~200 wpm, min 1 minute.
    The friend shows '10 Min Read' on articles and '8 min read' on cards."""
    words = len(re.findall(r"[A-Za-z0-9']+", body or ""))
    return max(1, round(words / 200))


def pin_create_url(page_url, media_url, description):
    """Pinterest pin-creator link for one photo — same construction as the
    article 'Save this list on Pinterest' button (url + media + description,
    URL-encoded). Opens Pinterest's pin creator for that photo in a new tab."""
    return (
        "https://pinterest.com/pin/create/button/?"
        + urllib.parse.urlencode({
            "url": page_url,
            "media": media_url,
            "description": description,
        })
    )


def parse_frontmatter(text):
    """Minimal frontmatter parser for our known fields. Returns (meta, body)."""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    raw, body = m.group(1), m.group(2)
    meta = {}
    images = []
    current = None
    for line in raw.splitlines():
        if re.match(r"^images:\s*$", line):
            current = "images"
            continue
        if current == "images":
            mm = re.match(r'^\s*-\s*file:\s*"?(.*?)"?\s*$', line)
            if mm:
                images.append({"file": mm.group(1).strip(), "alt": ""})
                continue
            mm = re.match(r'^\s*alt:\s*"?(.*?)"?\s*$', line)
            if mm and images:
                images[-1]["alt"] = mm.group(1).strip()
                continue
        mm = re.match(r'^([A-Za-z_]+):\s*"?(.*?)"?\s*$', line)
        if mm:
            meta[mm.group(1)] = mm.group(2).strip()
    meta["images"] = images
    return meta, body


def md_inline(text):
    """Tiny inline markdown: **bold**, *italic*, [text](url)."""
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
    return text


def render_tip(line):
    """One tip box after an idea. Marker lines in article markdown:
      > TIP:QUICK: <short advice, 1-2 sentences>
      > TIP:CHECK: item one; item two; item three
      > TIP:GUIDE: Label: value | Label: value | Label: value
    Rendered as a warm workshop callout box (cream with a wood-brown
    left border), emoji-led. Rotation across a 30-idea article: idea n%3==1 QUICK,
    n%3==2 CHECK, n%3==0 GUIDE, so each article carries 10 of each."""
    rest = line[len("> TIP:"):].strip()
    kind, _, content = rest.partition(":")
    kind = kind.strip().upper()
    content = content.strip()
    if kind == "CHECK":
        items = [x.strip() for x in content.split(";") if x.strip()]
        lis = "".join(f"<li>{md_inline(x)}</li>" for x in items)
        return ('<aside class="tip-box tip-check">'
                '<p class="tip-label">✅ Before you buy</p>'
                f"<ul>{lis}</ul></aside>")
    if kind == "GUIDE":
        cols = []
        for part in content.split("|"):
            part = part.strip()
            if not part:
                continue
            label, _, value = part.partition(":")
            cols.append(
                f'<div><span class="col-label">{esc(label.strip())}</span>'
                f'<span class="col-value">{md_inline(value.strip())}</span></div>'
            )
        return ('<aside class="tip-box tip-guide">'
                '<p class="tip-label">Quick guide</p>'
                f'<div class="tip-guide-cols">{"".join(cols)}</div></aside>')
    # QUICK (default)
    return ('<aside class="tip-box tip-quick">'
            f"<p><strong>💡 Quick Tip</strong> {md_inline(content)}</p></aside>")


def md_to_html(body, meta):
    """Convert an article body to HTML. Design sections are ## headings with one
    image each (in order, from meta['images']); FAQs are ### under the FAQ H2.
    Each design section gets an "N of 30" counter (the big decor sites all
    number their list items) and an id anchor; a <!--TOC--> marker goes after
    the intro, before idea #1, for build_article to fill with the table of
    contents. Returns (html, faqs, toc) where toc is [(anchor, label)].
    Each figure carries a small red Pinterest "P" badge on its top-left
    corner, and the "Takeaway" H2 gets an id anchor too."""
    total_items = sum(
        1 for ln in body.splitlines()
        if ln.startswith("## ")
        and not ln[3:].strip().lower().startswith(("frequently asked", "takeaway"))
    )
    out = []
    faqs = []
    toc = []
    in_faq = False
    img_idx = 0
    item_idx = 0
    lines = body.splitlines()
    i = 0
    buf = []
    # Takeaway section state: "- " bullets render as a "Key Takeaways" box,
    # plain paragraphs render as before under the same heading. The box
    # renderer only fires when the markdown actually has bullets — nothing
    # is auto-generated from idea titles.
    in_takeaway = False
    takeaway_paras = []
    takeaway_items = []
    takeaway_para_buf = []
    def flush_takeaway():
        nonlocal takeaway_paras, takeaway_items, takeaway_para_buf
        if takeaway_para_buf:
            takeaway_paras.append(" ".join(x.strip() for x in takeaway_para_buf if x.strip()))
            takeaway_para_buf = []
        if not takeaway_paras and not takeaway_items:
            return
        if takeaway_items:
            for p in takeaway_paras:
                out.append("<p>" + md_inline(p) + "</p>")
            lis = "".join(f"<li>{md_inline(x)}</li>" for x in takeaway_items)
            out.append('<section class="takeaways" id="takeaway"><h2>Key Takeaways</h2>'
                       f"<ul>{lis}</ul></section>")
        else:
            out.append('<h2 id="takeaway">Key Takeaways</h2>')
            for p in takeaway_paras:
                out.append("<p>" + md_inline(p) + "</p>")
        takeaway_paras = []
        takeaway_items = []
    def flush():
        nonlocal buf
        if buf:
            out.append("<p>" + " ".join(md_inline(x.strip()) for x in buf if x.strip()) + "</p>")
            buf = []
    while i < len(lines):
        line = lines[i]
        # Skip the H1 line and image-markdown lines: the builder adds its own
        # H1 from frontmatter and inserts one figure per design section from
        # the frontmatter images list, in order. Keeping them would print a
        # stray "# ..." paragraph and a mangled image link.
        if line.startswith("# ") or line.startswith("!["):
            i += 1
            continue
        if line.startswith("## "):
            flush()
            flush_takeaway()
            in_takeaway = False
            title = line[3:].strip()
            if title.lower().startswith("frequently asked"):
                # FAQs are collected and rendered by build_article as a visible
                # accordion; nothing is printed here.
                in_faq = True
            elif title.lower().startswith(("takeaway", "key takeaways")):
                in_faq = False
                in_takeaway = True
                toc.append(("takeaway", "Key Takeaways"))
            else:
                in_faq = False
                item_idx += 1
                anchor = f"idea-{item_idx}"
                toc.append((anchor, title))
                if item_idx == 1:
                    out.append("<!--TOC-->")
                out.append(
                    f'<p class="item-num">{item_idx:02d} of {total_items}</p>'
                    f'<h2 id="{anchor}">{esc(title)}</h2>'
                )
                if img_idx < len(meta.get("images", [])):
                    im = meta["images"][img_idx]
                    img_idx += 1
                    fig_pin = pin_create_url(
                        f"{SITE_URL}/posts/{meta['slug']}/",
                        f"{SITE_URL}/images/{meta['slug']}/{im['file']}",
                        title,
                    )
                    out.append(
                        f'<figure><a class="pin-badge" href="{fig_pin}" target="_blank" rel="noopener" aria-label="Save this idea on Pinterest">P</a>'
                        f'<img src="/images/{esc(meta["slug"])}/{esc(im["file"])}" '
                        f'alt="{esc(im["alt"])}" width="1024" height="683" loading="lazy" decoding="async">'
                        f"<figcaption>{esc(im['alt'])}</figcaption></figure>"
                    )
                    if item_idx == 3:
                        out.append("<!--MORELIKE-->")
        elif line.startswith("### ") and in_faq:
            flush()
            q = line[4:].strip()
            ans_lines = []
            j = i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                if lines[j].strip():
                    ans_lines.append(lines[j].strip())
                j += 1
            ans = " ".join(ans_lines)
            faqs.append((q, ans))
            i = j - 1
        elif line.startswith("> TIP:"):
            # Tip box after an idea (see render_tip): flush the idea's
            # paragraphs first, then emit the callout box.
            flush()
            out.append(render_tip(line))
        elif in_takeaway and line.startswith("- "):
            flush()
            takeaway_items.append(line[2:].strip())
        elif in_takeaway and line.strip() == "":
            flush()
            if takeaway_para_buf:
                takeaway_paras.append(" ".join(x.strip() for x in takeaway_para_buf if x.strip()))
                takeaway_para_buf = []
        elif in_takeaway:
            takeaway_para_buf.append(line)
        elif line.strip() == "":
            flush()
        else:
            buf.append(line)
        i += 1
    flush()
    flush_takeaway()
    return "".join(out), faqs, toc


def announcement_html(articles):
    """Announcement bar content: the seasonal featured article (FEATURED_SLUG),
    falling back to the newest article — the same fallback build_home uses.
    Rendered as one link so the whole line is tappable. With no articles yet,
    a plain site line is shown instead so the bar is never empty."""
    if not articles:
        return esc(SITE_DESC)
    feat = next(
        (a for a in articles if a["meta"].get("slug") == FEATURED_SLUG),
        articles[0],
    )
    m = feat["meta"]
    return (
        f'<a href="/posts/{esc(m["slug"])}/">Trending Project. {esc(m["title"])}'
        f". Check it out!</a>"
    )



def add_img_titles(doc):
    """Copy alt text into title on every img that has alt and no title,
    so image checks never report a missing image title."""
    def fix(m):
        tag = m.group(0)
        if re.search(r'\btitle\s*=', tag, re.I):
            return tag
        alt = re.search(r'\balt\s*=\s*"([^"]*)"', tag, re.I) or re.search(r"\balt\s*=\s*'([^']*)'", tag, re.I)
        if not alt or not alt.group(1).strip():
            return tag
        title = alt.group(1).replace('"', "&quot;")
        return tag[:-1] + f' title="{title}">'
    return re.sub(r"<img\b[^>]*>", fix, doc, flags=re.I)

def page_shell(title, meta_desc, body_html, extra_head="", nav_cats=None, og_image=None, announce_html="", canonical=None, og_type="website", published=None, section=None, robots="max-image-preview:large, max-snippet:-1, max-video-preview:-1"):
    nav_links = '<a href="/">Home</a>'
    for name, slug in (nav_cats or []):
        nav_links += f'<a href="/categories/{slug}/">{esc(name)}</a>'
    canonical_tag = f'<link rel="canonical" href="{esc(canonical)}">\n' if canonical else ""
    og_url_tag = f'<meta property="og:url" content="{esc(canonical)}">\n' if canonical else ""
    article_tags = ""
    if og_type == "article" and published:
        article_tags += f'<meta property="article:published_time" content="{esc(published)}">\n'
        article_tags += f'<meta property="article:modified_time" content="{esc(published)}">\n'
    if og_type == "article" and section:
        article_tags += f'<meta property="article:section" content="{esc(section)}">\n'
    og_img = ""
    if og_image:
        og_img = (f'<meta property="og:image" content="{esc(og_image)}">\n'
                  f'<meta name="twitter:image" content="{esc(og_image)}">\n')
    cat_links = "".join(
        f'<a href="/categories/{slug}/">{esc(name)}</a>' for name, slug in (nav_cats or [])
    )
    browse_links = "".join(
        f'<a href="/categories/{slug}/">{esc(name)}</a>' for name, slug in (nav_cats or [])
    )
    year = date.today().year
    return add_img_titles(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{PINTEREST_VERIFY}
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<meta name="publisher" content="{esc(SITE_NAME)}">
<meta name="robots" content="{esc(robots)}">
{canonical_tag}<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
{og_url_tag}{article_tags}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(meta_desc)}">
{og_img}<meta name="theme-color" content="#fffaf7">
<link rel="stylesheet" href="/styles.css?v={CSS_VERSION}">
<link rel="icon" href="/favicon.ico">
{site_graph_json()}
<script type="text/javascript">(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window, document, "clarity", "script", "1026jy84b55");</script>
{extra_head}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<div class="announce-bar"><div class="announce-inner"><span class="announce-text">{announce_html}</span>
<a class="nav-follow announce-follow" href="{esc(PINTEREST_PROFILE_URL)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#fff"/><text x="12" y="16.5" text-anchor="middle" font-size="13" font-weight="bold" fill="#e60023" font-family="Georgia, serif">P</text></svg><span class="follow-text">Follow on Pinterest</span><span class="follow-short">Follow</span></a>
</div></div>
<header class="site-header"><div class="header-top">
<a class="brand-logo" href="/" aria-label="Nails and Knots home"><img src="{LOGO_URL}" alt="Nails and Knots logo" width="64" height="64"><span class="sr-only">Nails and Knots home</span></a>
<a class="brand" href="/"><span class="brand-name">{esc(SITE_NAME)}</span>
<span class="brand-tag">DIY PROJECT IDEAS</span></a>
</div><nav class="main-nav"><div class="nav-inner"><div class="nav-links">{nav_links}</div>
<button class="nav-search" type="button" id="search-open" aria-label="Search" aria-haspopup="dialog" title="Search"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg></button>
</div></nav></header>
<main id="main">
{body_html}
</main>
<footer class="site-footer">
{FOOTER_NEWSLETTER_HTML}
<div class="footer-cols">
<div class="footer-col"><div class="footer-wordmark">Nails and Knots</div>
<p class="footer-blurb">{esc(SITE_DESC)}</p></div>
<div class="footer-col"><h3>Topics</h3>{cat_links}</div>
<div class="footer-col"><h3>Shortcuts</h3><a href="/">Home</a><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy-policy/">Privacy Policy</a><a href="/cookie-policy/">Cookie Policy</a><a href="/editorial-policy/">Editorial Policy</a></div>
<div class="footer-col"><h3>Follow Along</h3><a class="footer-pin" href="{esc(PINTEREST_PROFILE_URL)}" target="_blank" rel="noopener"><span class="footer-pin-badge">P</span>Pinterest</a>
<button type="button" class="footer-search" id="search-open-footer" aria-label="Search"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg><span>Search ...</span></button></div>
</div>
<div class="footer-bottom"><span>Website designed by Adil Malik, <a href="https://www.linkedin.com/in/adil-malik-6a0b16a4/">LinkedIn</a></span><span>&copy; {year} {esc(SITE_NAME)}. DIY project ideas, one list at a time.</span></div></footer>
<div class="search-overlay" id="search-overlay" hidden>
<div class="search-panel" role="dialog" aria-modal="true" aria-label="Search Nails and Knots">
<div class="search-bar">
<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg>
<input id="search-input" type="search" placeholder="Search projects, materials, rooms…" aria-label="Search projects" autocomplete="off">
<button type="button" class="search-close" id="search-close" aria-label="Close search">&times;</button>
</div>
<p class="search-hint" id="search-hint">Search every project. Try “vase”, “mason jar” or “coasters”.</p>
<div class="search-results" id="search-results"></div>
</div>
</div>
<script src="/search.js?v={JS_VERSION}" defer></script>
</body>
</html>
""")


def load_articles():
    articles = []
    if not os.path.isdir(POSTS_DIR):
        return articles
    for fn in sorted(os.listdir(POSTS_DIR)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        path = os.path.join(POSTS_DIR, fn)
        with open(path, encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        if not meta.get("slug"):
            print(f"SKIP {fn}: no slug in frontmatter")
            continue
        body_html, faqs, toc = md_to_html(body, meta)
        articles.append({"meta": meta, "body_html": body_html, "faqs": faqs,
                         "toc": toc, "file": fn, "read_mins": read_minutes(body)})
    articles.sort(key=lambda a: a["meta"].get("date", ""), reverse=True)
    return articles


def load_pages():
    """Static trust pages (about, contact, policies) from content/pages/.
    Frontmatter carries title/slug/description; body has no images list."""
    pages = []
    if not os.path.isdir(PAGES_DIR):
        return pages
    for fn in sorted(os.listdir(PAGES_DIR)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        path = os.path.join(PAGES_DIR, fn)
        with open(path, encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        if not meta.get("slug"):
            print(f"SKIP page {fn}: no slug in frontmatter")
            continue
        pages.append({"meta": meta, "body": body, "file": fn})
    return pages


def md_simple_to_html(body):
    """Simple converter for static pages: ## headings, "- " lists,
    blank-line-separated paragraphs. Inline markup via md_inline().
    No TOC, no FAQs, no tip boxes, no images."""
    out = []
    lines = body.splitlines()
    i = 0
    buf = []
    def flush():
        nonlocal buf
        if buf:
            out.append("<p>" + " ".join(md_inline(x.strip()) for x in buf if x.strip()) + "</p>")
            buf = []
    while i < len(lines):
        line = lines[i]
        if line.startswith("### "):
            flush()
            out.append(f"<h3>{md_inline(line[4:].strip())}</h3>")
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{md_inline(line[3:].strip())}</h2>")
        elif line.startswith("- "):
            flush()
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{md_inline(lines[i][2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif line.strip() == "":
            flush()
        else:
            buf.append(line)
        i += 1
    flush()
    return "".join(out)


def extract_page_faqs(body):
    """Questions and answers under a Common questions heading on a static
    page, in page order, so FAQ schema can mirror the visible text."""
    faqs = []
    in_faq = False
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            in_faq = "question" in line[3:].strip().lower()
        elif in_faq and line.startswith("### "):
            q = line[4:].strip()
            ans_lines = []
            j = i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                if lines[j].strip():
                    ans_lines.append(lines[j].strip())
                j += 1
            if q and ans_lines:
                faqs.append((q, " ".join(ans_lines)))
            i = j - 1
        i += 1
    return faqs


AUTHOR_HTML = (
    f"<section class='author-box'><img src='{LOGO_URL}' alt='Nails and Knots logo' width='64' height='64' loading='lazy'>"
    f"<div><h3>About Nails and Knots</h3><p>Nails and Knots shares hands on DIY "
    f"projects, vases, candle holders, thrift flips, coasters and wall decor, "
    f"so you can make it yourself at home. "
    f"Every list is made to be saved and actually made. "
    f"Read more on the <a href='/about/'>about page</a>, and see "
    f"<a href='/editorial-policy/'>how each project list is put together</a> "
    f"before you start.</p></div></section>"
)

CONTACT_FORM_HTML = (
    f'<form class="contact-form" action="{CONTACT_ENDPOINT}" method="POST">'
    '<label for="cf-name">Your name</label>'
    '<input id="cf-name" type="text" name="name" required>'
    '<label for="cf-email">Your email</label>'
    '<input id="cf-email" type="email" name="_replyto" required>'
    '<label for="cf-message">Your message</label>'
    '<textarea id="cf-message" name="message" rows="6" required></textarea>'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Send message</button>'
    '</form>'
)
CONTACT_FORM_MARKER = "<!--CONTACT_FORM-->"

NEWSLETTER_COPY_HEADING = "Never miss a new project"
NEWSLETTER_COPY_SUB = "Join the Nails and Knots list and we'll email you when new DIY projects go live."

# Footer signup band (every page, above the link columns) and sidebar
# signup box (article pages, below "Latest Post"). Both post to the same
# Formspree endpoint with ONLY an email field + honeypot — the endpoint
# accepts whatever fields are submitted, so nothing else may be added.
FOOTER_NEWSLETTER_HTML = (
    '<div class="footer-newsletter">'
    f"<h3>{NEWSLETTER_COPY_HEADING}</h3>"
    f"<p>{NEWSLETTER_COPY_SUB}</p>"
    f'<form class="newsletter-form" action="{NEWSLETTER_ENDPOINT}" method="POST">'
    '<input type="email" name="email" placeholder="Your email address" required aria-label="Email address">'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Join</button>'
    "</form></div>"
)
SIDEBAR_NEWSLETTER_HTML = (
    '<div class="sidebar-newsletter">'
    f"<h3>{NEWSLETTER_COPY_HEADING}</h3>"
    f"<p>{NEWSLETTER_COPY_SUB}</p>"
    f'<form class="newsletter-form" action="{NEWSLETTER_ENDPOINT}" method="POST">'
    '<input type="email" name="email" placeholder="Your email address" required aria-label="Email address">'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Join</button>'
    "</form></div>"
)


def contact_body_html(body):
    """Contact page: the <!--CONTACT_FORM--> marker line in the markdown
    is replaced by the Formspree form, so the form sits between the
    intro and the topic list instead of at the bottom of the page."""
    if CONTACT_FORM_MARKER in body:
        before, after = body.split(CONTACT_FORM_MARKER, 1)
        return md_simple_to_html(before) + CONTACT_FORM_HTML + md_simple_to_html(after)
    return md_simple_to_html(body)


def build_pages(pages, nav_cats, announce_html=""):
    """Render each static page in the same article-card look as articles
    (article-layout / article-col / article-card, H1 from frontmatter title)
    and write it to ROOT/<slug>/index.html via page_shell() — so the
    Pinterest verification meta tag in <head> is present on every page."""
    slugs = []
    for p in pages:
        m = p["meta"]
        slug = m["slug"]
        body_html = contact_body_html(p["body"]) if slug == "contact" else md_simple_to_html(p["body"])
        page_url = f"{SITE_URL}/{slug}/"
        guide_slugs = {"how-to-remove-press-on-nails",
                       "remove-acrylic-nails-without-acetone",
                       "remove-nail-polish-without-remover"}
        if slug in guide_slugs:
            body_html += AUTHOR_HTML
        page_type = {"about": "AboutPage", "contact": "ContactPage"}.get(slug, "WebPage")
        schema = ld_json({
            "@context": "https://schema.org", "@type": page_type,
            "@id": page_url + "#webpage", "url": page_url,
            "name": m["title"], "description": m.get("description", ""),
            "inLanguage": "en", "isPartOf": {"@id": WEBSITE_ID},
            "about": {"@id": ORG_ID}, "publisher": publisher_org(),
        })
        schema += breadcrumb_json_ld([("Home", SITE_URL + "/"), (m["title"], page_url)])
        if slug in guide_slugs:
            schema += ld_json({
                "@context": "https://schema.org", "@type": "Article",
                "@id": page_url + "#article", "headline": m["title"],
                "description": m.get("description", ""), "url": page_url,
                "mainEntityOfPage": {"@id": page_url + "#webpage"},
                "inLanguage": "en",
                "author": {"@id": ORG_ID}, "publisher": publisher_org(),
                "isPartOf": {"@id": WEBSITE_ID},
            })
        schema += faq_json_ld(extract_page_faqs(p["body"]))
        body = (
            f'<div class="article-layout"><div class="article-col">'
            f'<p class="crumb"><a href="/">Home</a> / {esc(m["title"])}</p>'
            f'<article class="article-card static-card">'
            f"<h1>{esc(m['title'])}</h1>"
            f"{body_html}"
            f"</article></div></div>"
            f'<p><a class="back-link" href="/">&larr; Back to all ideas</a></p>'
        )
        out_dir = os.path.join(ROOT, slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(m["title"], m.get("description", ""), body,
                               extra_head=schema, nav_cats=nav_cats,
                               og_image=SITE_URL + LOGO_URL,
                               announce_html=announce_html, canonical=page_url,
                               og_type="article" if slug in guide_slugs else "website"))
        slugs.append(slug)
        print(f"built /{slug}/ (static page)")
    return slugs


def build_article(a, all_articles, announce_html=""):
    m = a["meta"]
    slug = m["slug"]
    n = len(m.get("images", []))
    page_url = f"{SITE_URL}/posts/{slug}/"
    faq_json = faq_json_ld(a["faqs"])
    article_obj = {
        "@context": "https://schema.org", "@type": "Article",
        "@id": page_url + "#article", "headline": m["title"],
        "description": m.get("description", ""), "url": page_url,
        "mainEntityOfPage": {"@id": page_url + "#webpage"},
        "datePublished": m.get("date", ""), "dateModified": m.get("date", ""),
        "inLanguage": "en", "articleSection": m.get("category", ""),
        "author": {"@id": ORG_ID}, "publisher": publisher_org(),
        "isPartOf": {"@id": WEBSITE_ID},
    }
    if m.get("images"):
        article_obj["image"] = [
            f"{SITE_URL}/images/{slug}/{im['file']}" for im in m["images"][:3]]
    article_json = ld_json(article_obj)
    crumb_json = breadcrumb_json_ld([
        ("Home", SITE_URL + "/"),
        (m.get("category", ""), f"{SITE_URL}/categories/{cat_slug(m.get('category', ''))}/"),
        (m["title"], page_url),
    ])
    # Similar Posts: same-category articles first, then the newest others —
    # the old code just took the 3 newest, whatever their topic.
    same_cat = [x for x in all_articles
                if x["meta"]["slug"] != slug and x["meta"].get("category") == m.get("category")]
    others = [x for x in all_articles
              if x["meta"]["slug"] != slug and x["meta"].get("category") != m.get("category")]
    related = (same_cat + others)[:3]
    rel_html = ""
    if related:
        cards = "".join(card_html(r) for r in related)
        rel_html = (
            f"<section class='related'><h2>More DIY project ideas to make at home</h2>"
            f"<div class='grid'>{cards}</div></section>"
        )
    faq_html = ""
    if a["faqs"]:
        items = "".join(
            f"<details><summary>{esc(q)}</summary><p>{md_inline(ans)}</p></details>"
            for q, ans in a["faqs"]
        )
        faq_html = (
            f"<section class='faq' id='faq'><h2>Frequently Asked Questions</h2>{items}</section>"
        )
    og_image = None
    if m.get("images"):
        og_image = f"{SITE_URL}/images/{slug}/{m['images'][0]['file']}"
    nav_cats = [(c, cat_slug(c)) for c in categories_of(all_articles)]
    # Pin-it button (Pinterest-native share) + author box
    pin_url = (
        "https://pinterest.com/pin/create/button/?"
        + urllib.parse.urlencode({
            "url": f"{SITE_URL}/posts/{slug}/",
            "media": og_image or "",
            "description": m["title"],
        })
    )
    # Once the article has its own published pin, the Save button (and hero
    # badge) link to that pin instead of the pin creator (Nov 24 rule).
    if m.get("pin_url"):
        pin_url = m["pin_url"]
    pin_html = (
        f'<p><a class="pin-btn" href="{pin_url}" target="_blank" rel="noopener">'
        f"Save this list on Pinterest</a></p>"
    )
    author_html = AUTHOR_HTML
    # Table of contents: all 30 ideas + FAQ, linked to the H2 anchors.
    toc_entries = list(a.get("toc", []))
    if a["faqs"]:
        toc_entries.append(("faq", "Frequently Asked Questions"))
    toc_html = ""
    if toc_entries:
        toc_items = "".join(
            f'<li><a href="#{esc(anchor)}">{esc(label)}</a></li>'
            for anchor, label in toc_entries
        )
        toc_html = (
            f'<details class="toc" open><summary>Table of Contents</summary>'
            f"<ul>{toc_items}</ul></details>"
        )
    body_html = a["body_html"].replace("<!--TOC-->", toc_html, 1)
    if "<!--MORELIKE-->" in body_html and related:
        r = related[0]
        rm = r["meta"]
        rthumb = thumb_for(rm["slug"], rm["images"][0]["file"]) if rm.get("images") else ""
        more_html = (
            f"<aside class='more-like'><p>More like this</p>"
            f"<a href='/posts/{esc(rm['slug'])}/'>"
            f"<img src='/images/{esc(rm['slug'])}/{esc(rthumb)}' alt='{esc(rm['title'])}' width='84' height='64' loading='lazy' decoding='async'>"
            f"<span>{esc(rm['title'])}</span></a></aside>"
        )
        body_html = body_html.replace("<!--MORELIKE-->", more_html, 1)
    else:
        body_html = body_html.replace("<!--MORELIKE-->", "", 1)
    # Hero first, then the white article card overlapping its bottom edge.
    hero_html = ""
    if m.get("images"):
        fim = m["images"][0]
        hero_html = (
            f'<div class="article-hero"><a class="pin-badge" href="{pin_url}" target="_blank" rel="noopener" aria-label="Save this idea on Pinterest">P</a>'
            f'<img src="/images/{esc(slug)}/{esc(fim["file"])}" srcset="/images/{esc(slug)}/thumb.jpg 360w, /images/{esc(slug)}/thumb-720.jpg 720w, /images/{esc(slug)}/{esc(fim["file"])} 1024w" sizes="(max-width: 639px) calc(100vw - 28px), (max-width: 1255px) calc(100vw - 36px), 1184px" alt="{esc(fim["alt"])}" width="1024" height="683" fetchpriority="high"></div>'
        )
    # Sidebar: latest posts (3 stacked items, thumb above title).
    latest = [x for x in all_articles if x["meta"]["slug"] != slug][:3]
    side_items = ""
    for r in latest:
        rm = r["meta"]
        sthumb = thumb_for(rm["slug"], rm["images"][0]["file"]) if rm.get("images") else ""
        simg = (f"<img src='/images/{esc(rm['slug'])}/{esc(sthumb)}' "
                f"alt='{esc(rm['title'])}' width='360' height='240' loading='lazy' decoding='async'>") if sthumb else ""
        side_items += (
            f"<a class='side-item' href='/posts/{esc(rm['slug'])}/'>{simg}"
            f"<span class='side-title'>{esc(rm['title'])}</span></a>"
        )
    sidebar_html = f"<aside class='sidebar'><h2>Latest DIY projects</h2>{side_items}{SIDEBAR_NEWSLETTER_HTML}</aside>"
    # Prev/next by publish order (articles are date-sorted, newest first):
    # "Previous" is the older article, "Next" the newer one — the same
    # navigation the big DIY sites all carry.
    idx = next(i for i, x in enumerate(all_articles) if x["meta"]["slug"] == slug)
    prev_a = all_articles[idx + 1] if idx + 1 < len(all_articles) else None
    next_a = all_articles[idx - 1] if idx > 0 else None
    prev_next_html = ""
    if prev_a or next_a:
        prev_html = (
            f"<a class='post-nav-prev' href='/posts/{esc(prev_a['meta']['slug'])}/'>"
            f"<span class='post-nav-label'>&larr; Previous</span>"
            f"<span class='post-nav-title'>{esc(prev_a['meta']['title'])}</span></a>"
        ) if prev_a else "<span></span>"
        next_html = (
            f"<a class='post-nav-next' href='/posts/{esc(next_a['meta']['slug'])}/'>"
            f"<span class='post-nav-label'>Next &rarr;</span>"
            f"<span class='post-nav-title'>{esc(next_a['meta']['title'])}</span></a>"
        ) if next_a else "<span></span>"
        prev_next_html = f"<nav class='post-nav'>{prev_html}{next_html}</nav>"
    body = (
        f'<div class="article-layout"><div class="article-col">'
        f'<p class="crumb"><a href="/">Home</a> / '
        f'<a href="/categories/{cat_slug(m.get("category", ""))}/">{esc(m.get("category", ""))}</a> / '
        f'<span class="crumb-current">{esc(m["title"])}</span></p>'
        f"{hero_html}"
        f'<article class="article-card">'
        f'<p class="cat-label">{esc(m.get("category", ""))}</p>'
        f"<h1>{esc(m['title'])}</h1>"
        f'<p class="meta-line">By <a href="/about/">Nails and Knots</a> &middot; {fmt_date(m.get("date", ""))} &middot; {a.get("read_mins", 1)} min read</p>'
        f"{pin_html}{body_html}{faq_html}{author_html}"
        f"</article></div>{sidebar_html}</div>"
        f"{prev_next_html}{rel_html}"
        f'<p><a class="back-link" href="/">&larr; Back to all ideas</a></p>'
    )
    out_dir = os.path.join(ROOT, "posts", slug)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(m["title"], m.get("description", ""), body,
                           faq_json + article_json + crumb_json, nav_cats=nav_cats, og_image=og_image,
                           announce_html=announce_html, canonical=page_url,
                           og_type="article", published=m.get("date", ""),
                           section=m.get("category", "")))
    return slug


def thumb_for(slug, first_file):
    """Card thumbnails for the homepage/category cards. Two sizes are
    generated from the article's first image on first build and reused
    afterwards: thumb.jpg (360px wide, q70) for slow connections and
    thumb-720.jpg (720px wide, q80) for retina screens, served via srcset
    in card_html(). Regenerate by deleting the thumb files before a build."""
    thumb_dir = os.path.join(ROOT, "images", slug)
    if not first_file:
        return ""
    try:
        from PIL import Image
        src = os.path.join(thumb_dir, first_file)
        im = Image.open(src).convert("RGB")
        w, h = im.size
        # Display crops are landscape, so thumbs are centre cropped to
        # 3/2 instead of shipping tall portrait pixels the browser hides.
        crop_h = min(h, round(w * 2 / 3))
        top = max(0, (h - crop_h) // 2)
        cropped = im.crop((0, top, w, top + crop_h))
        for name, nw, q in (("thumb.jpg", 360, 68), ("thumb-720.jpg", 720, 76)):
            path = os.path.join(thumb_dir, name)
            stale = False
            if os.path.exists(path):
                try:
                    with Image.open(path) as old_im:
                        stale = old_im.size[1] > old_im.size[0]
                except Exception:
                    stale = True
            if stale or not os.path.exists(path):
                nh = round(nw * 2 / 3)
                cropped.resize((nw, nh), Image.LANCZOS).save(path, "JPEG", quality=q, optimize=True, progressive=True)
                print(f"thumb {slug}/{name} ({nw}x{nh})")
    except Exception as e:
        print(f"thumb SKIP {slug}: {e}")
        return first_file
    return "thumb.jpg" if os.path.exists(os.path.join(thumb_dir, "thumb.jpg")) else first_file


def thumb_srcset(slug):
    """srcset + sizes attributes for a card thumbnail, or '' if no 720
    version exists yet. Cards are 1 column <640px, 2 columns <960px,
    3 columns above (max ~360px wide), so retina phones pick the 720w file."""
    small = os.path.join(ROOT, "images", slug, "thumb.jpg")
    large = os.path.join(ROOT, "images", slug, "thumb-720.jpg")
    if os.path.exists(small) and os.path.exists(large):
        return (f'srcset="/images/{esc(slug)}/thumb.jpg 360w, '
                f'/images/{esc(slug)}/thumb-720.jpg 720w" '
                f'sizes="(max-width: 639px) calc(100vw - 28px), (max-width: 959px) calc(50vw - 30px), 360px"')
    return ""


def trending_card_html(a):
    """Trending card: photo and title ONLY, like Shanty 2 Chic's homepage
    cards — no description, no date, no category on the card."""
    m = a["meta"]
    img = ""
    if m.get("images"):
        im = m["images"][0]
        thumb = thumb_for(m["slug"], im["file"])
        srcset = thumb_srcset(m["slug"])
        srcset_attr = f" {srcset}" if srcset else ""
        img = (f'<img src="/images/{esc(m["slug"])}/{esc(thumb)}"'
               f'{srcset_attr} '
               f'alt="{esc(im["alt"])}" width="1024" height="683" loading="lazy" decoding="async">')
    return (
        f'<article class="trend-card"><a href="/posts/{esc(m["slug"])}/">{img}'
        f"<h2>{esc(m['title'])}</h2></a></article>"
    )


def card_html(a):
    m = a["meta"]
    img = ""
    if m.get("images"):
        im = m["images"][0]
        thumb = thumb_for(m["slug"], im["file"])
        srcset = thumb_srcset(m["slug"])
        srcset_attr = f" {srcset}" if srcset else ""
        img = (f'<img src="/images/{esc(m["slug"])}/{esc(thumb)}"'
               f'{srcset_attr} '
               f'alt="{esc(im["alt"])}" width="1024" height="683" loading="lazy" decoding="async">')
    return (
        f'<article class="card"><a href="/posts/{esc(m["slug"])}/">{img}'
        f"<h2>{esc(m['title'])}</h2><p>{esc(m.get('description', ''))}</p>"
        f'<p class="meta-line">{fmt_date(m.get("date", ""))} &middot; {esc(m.get("category", ""))} &middot; {a.get("read_mins", 1)} min read</p>'
        f"</a></article>"
    )


def json_str(s):
    import json
    return json.dumps(s or "", ensure_ascii=False)


def build_home(articles, announce_html=""):
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    # No big hero block: the header already carries the logo + "Nails and Knots"
    # + "DIY PROJECT IDEAS" and the nav already lists all categories, so the
    # homepage opens straight onto the featured article (header, nav, then
    # content — like an article page).
    if articles:
        # Seasonal featured article (FEATURED_SLUG), not the newest one —
        # the homepage opens on the best article for the current season.
        featured = next(
            (a for a in articles if a["meta"].get("slug") == FEATURED_SLUG),
            articles[0],
        )
        fm = featured["meta"]
        fimg = ""
        feat_pin = ""
        if fm.get("images"):
            fim = fm["images"][0]
            # Eager load: this is the first thing on the page, so it must
            # appear immediately instead of leaving empty space while loading.
            thumb_for(fm["slug"], fim["file"])
            fimg = (f'<img src="/images/{esc(fm["slug"])}/{esc(fim["file"])}' + '" '
                    f'srcset="/images/{esc(fm["slug"])}/thumb.jpg 360w, /images/{esc(fm["slug"])}/thumb-720.jpg 720w, /images/{esc(fm["slug"])}/{esc(fim["file"])} 1024w" '
                    f'sizes="(max-width: 639px) calc(100vw - 28px), (max-width: 1255px) calc(100vw - 36px), 1184px" alt="{esc(fim["alt"])}" width="1024" height="683" fetchpriority="high">')
            feat_pin = pin_create_url(
                f"{SITE_URL}/posts/{fm['slug']}/",
                f"{SITE_URL}/images/{fm['slug']}/{fim['file']}",
                fm["title"],
            )
        # The badge is a SIBLING of the article link (never nested inside
        # it — nested links are invalid HTML and the click would follow the
        # article). .feature is position:relative, so the badge still sits
        # over the top-left of the feature image, exactly as before.
        badge = (f"<a class='pin-badge' href='{feat_pin}' target='_blank' rel='noopener' aria-label='Save this featured idea on Pinterest'>P</a>"
                 if feat_pin else "")
        hero = (
            f"<section class='feature'>{badge}<a href='/posts/{esc(fm['slug'])}/'>"
            f"<div class='feature-img'>{fimg}</div>"
            f"<div class='feature-text'><p class='feature-cat'>{esc(fm.get('category', ''))} &middot; Featured</p>"
            f"<h2>{esc(fm['title'])}</h2><p>{esc(fm.get('description', ''))}</p>"
            f"<span class='feature-link'>See the 30 ideas &rarr;</span></div></a></section>"
        )
        # One section per category: every article sits visibly in a section
        # on the homepage. Christmas Crafts first (seasonal, peak December),
        # then the rest by article count descending, alphabetical for ties.
        # The featured article also appears as a card in its own category section.
        cats = categories_of(articles)
        ordered = sorted(cats.items(),
                         key=lambda kv: (kv[0] != "Christmas Crafts", -len(kv[1]), kv[0]))
        sections = []
        for cat, items in ordered:
            cards = "".join(card_html(a) for a in items if a is not featured)
            n = len(items)
            sections.append(
                f"<h2 class='section-title'>{esc(cat)}</h2>"
                f"<p class='section-sub'>{n} idea list{'s' if n != 1 else ''}. "
                f"<a href='/categories/{cat_slug(cat)}/'>See all {n} {esc(cat)} ideas &rarr;</a></p>"
                f"<section class='grid'>{cards}</section>"
            )
        grid = "".join(sections)
        # Trending Projects, above the category groups: the featured article
        # first, then the newest others, at most 4 cards, photo and title
        # only. With one article live the section holds just that article.
        trending = [a for a in articles if a is not featured][:4]
        trend_cards = "".join(trending_card_html(a) for a in trending)
        trending_html = (
            "<section class='trending'><h2 class='section-title'>Trending Projects</h2>"
            f"<div class='trending-grid'>{trend_cards}</div></section>"
        )
    else:
        hero = ""
        trending_html = ""
        grid = "<section class='grid'><p>First articles coming soon. The first list is being written now.</p></section>"
    intro = (
        "<section class='home-intro'><h1>DIY project ideas you can make at home</h1>"
        "<p>Nails and Knots brings together project lists with real photos for "
        "vases, candle holders, coasters, wall decor and seasonal crafts. "
        "Each list shows the finished look first, then plain steps and tips, "
        "so you can pick a project and save it for making at home.</p></section>"
    )
    body = f"{intro}{hero}{trending_html}{grid}"
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(HOME_TITLE, HOME_DESC, body,
                           nav_cats=nav_cats, og_image=SITE_URL + LOGO_URL,
                           announce_html=announce_html, canonical=SITE_URL + "/"))


CAT_TITLES = {
    "Candle Holders": "DIY Candle Holder Ideas, Easy Projects to Make at Home",
    "Christmas Crafts": "DIY Christmas Craft Ideas, Easy Projects to Make at Home",
    "Coasters": "Easy DIY Coasters Ideas, Pretty Projects to Make at Home",
    "Frames": "DIY Photo Frame Ideas, Easy Projects to Make at Home",
    "Indoor Garden": "DIY Indoor Garden Ideas, Easy Projects to Grow at Home",
    "Jewelry Organizers": "DIY Jewelry Organizer Ideas, Tidy Projects for Home",
    "Lamps": "Easy DIY Lamp Ideas, Warm Projects to Make at Home",
    "New Year Crafts": "DIY New Year Craft Ideas, Party Projects to Make at Home",
    "Plant Stands": "DIY Plant Stand Ideas, Easy Projects to Build at Home",
    "Vases": "DIY Vase Ideas, Pretty Projects to Make for Every Room",
    "Wall Decor": "DIY Wall Decor Ideas, Easy Projects to Make at Home",
    "Winter Crafts": "DIY Winter Craft Ideas, Cosy Projects to Make at Home",
}

def build_categories(articles, announce_html=""):
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    for cat, items in categories_of(articles).items():
        slug = cat_slug(cat)
        cards = "".join(card_html(a) for a in items)
        cat_url = f"{SITE_URL}/categories/{slug}/"
        first = items[0]["meta"]
        body = (
            f"<section class='category-hero'><h1>{esc(cat)} DIY project ideas</h1>"
            f"<p>Browse {len(items)} {esc(cat)} project list{'s' if len(items) != 1 else ''} "
            f"with real photos, plain steps and tips for making each idea at home. "
            f"Start with <a href='/posts/{esc(first['slug'])}/'>{esc(first['title'])}</a>, "
            f"then explore the rest of the collection below.</p></section>"
            f"<section class='grid'>{cards}</section>"
        )
        schema = ld_json({
            "@context": "https://schema.org", "@type": "CollectionPage",
            "@id": cat_url + "#webpage", "url": cat_url,
            "name": f"{cat} DIY project ideas",
            "description": f"Browse {cat} DIY ideas from {SITE_NAME}, with real photos, plain steps and tips for making projects at home and saving favourites.",
            "inLanguage": "en", "isPartOf": {"@id": WEBSITE_ID}, "publisher": publisher_org(),
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                           "itemListElement": [
                               {"@type": "ListItem", "position": i + 1,
                                "name": a["meta"]["title"],
                                "url": f"{SITE_URL}/posts/{a['meta']['slug']}/"}
                               for i, a in enumerate(items)]},
        })
        schema += breadcrumb_json_ld([("Home", SITE_URL + "/"), (cat, cat_url)])
        out_dir = os.path.join(ROOT, "categories", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(CAT_TITLES.get(cat, f"{cat} DIY Project Ideas, {SITE_NAME}"),
                               f"Browse {cat} DIY ideas from {SITE_NAME}, with real photos, plain steps and tips for making projects at home and saving favourites.",
                               body, extra_head=schema, nav_cats=nav_cats,
                               og_image=SITE_URL + LOGO_URL,
                               announce_html=announce_html, canonical=cat_url))
    return [cat_slug(c) for c in categories_of(articles)]


def build_search_index(articles):
    """Lean client-side search index, rebuilt on every build so new
    articles become searchable automatically. One entry per article:
    title, url, category, and the 30 idea headings (from the TOC the
    builder already collects). No body text, no image URLs — keeps the
    file small for slow mobile connections."""
    entries = []
    for a in articles:
        m = a["meta"]
        ideas = [label for _, label in a.get("toc", [])]
        entries.append({
            "t": m["title"],
            "u": f"/posts/{m['slug']}/",
            "c": m.get("category", ""),
            "i": ideas,
        })
    with open(os.path.join(ROOT, "search-index.json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, separators=(",", ":"))
    print(f"search index: {len(entries)} article(s)")
    return entries


def build_sitemap(articles, cat_slugs=None, page_slugs=None):
    """Sitemap with honest lastmod values. Articles use their publish
    date, categories use their newest article date, static pages carry
    no lastmod because their source files hold no date."""
    entries = []
    newest = max((a["meta"].get("date", "") for a in articles), default="")
    entries.append((SITE_URL + "/", newest))
    cat_dates = {}
    for a in articles:
        c = cat_slug(a["meta"].get("category", ""))
        cat_dates[c] = max(cat_dates.get(c, ""), a["meta"].get("date", ""))
    for s in (cat_slugs or []):
        entries.append((f"{SITE_URL}/categories/{s}/", cat_dates.get(s, "")))
    for a in articles:
        entries.append((f"{SITE_URL}/posts/{a['meta']['slug']}/", a["meta"].get("date", "")))
    for s in (page_slugs or []):
        entries.append((f"{SITE_URL}/{s}/", ""))
    items = "".join(
        f"<url><loc>{esc(u)}</loc>" + (f"<lastmod>{esc(d)}</lastmod>" if d else "") + "</url>"
        for u, d in entries)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")


def build_legacy_redirects(nav_cats, announce_html=""):
    """Old category URLs from before the Dec 2026 relaunch still get
    Search Console impressions. Send them to the homepage with a
    canonical and meta refresh instead of a dead 404. Also write a
    helpful 404 page for any other old address."""
    redirects = {"category/hair-care": "/", "posts": "/", "categories": "/",
                 "blog": "/"}
    for slug, target in redirects.items():
        body = (f'<div class="article-layout"><div class="article-col">'
                f'<article class="article-card static-card"><h1>This page has moved</h1>'
                f'<p>Our ideas now live on the <a href="{target}">Nails and Knots homepage</a>. '
                f'You will be taken there in a moment.</p></article></div></div>')
        head = f'<meta http-equiv="refresh" content="2;url={target}">' 
        out_dir = os.path.join(ROOT, slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_shell("This page has moved", "This page has moved to the Nails and Knots homepage.",
                               body, extra_head=head, nav_cats=nav_cats, announce_html=announce_html,
                               canonical=SITE_URL + target, robots="noindex"))
        print(f"built /{slug}/ (legacy redirect)")
    body = ('<div class="article-layout"><div class="article-col">'
            '<article class="article-card static-card"><h1>Page not found</h1>'
            '<p>That page is no longer here, but plenty of ideas are. '
            'Start on the <a href="/">homepage</a> or try our '
            '<a href="/posts/diy-lamp-ideas-easy/">easy DIY lamp ideas</a> and '
            '<a href="/remove-acrylic-nails-without-acetone/">acrylic nail removal guide</a>.</p>'
            '</article></div></div>')
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(page_shell("Page not found", "That page is no longer here. Browse DIY ideas on Nails and Knots.",
                           body, nav_cats=nav_cats, announce_html=announce_html,
                           robots="noindex"))
    print("built /404.html")


def main():
    articles = load_articles()
    announce = announcement_html(articles)
    for a in articles:
        slug = build_article(a, articles, announce)
        n = len(a["meta"].get("images", []))
        print(f"built /posts/{slug}/ ({n} images, {len(a['faqs'])} FAQs)")
    build_home(articles, announce)
    cat_slugs = build_categories(articles, announce)
    pages = load_pages()
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    page_slugs = build_pages(pages, nav_cats, announce)
    build_legacy_redirects(nav_cats, announce)
    build_sitemap(articles, cat_slugs, page_slugs)
    build_search_index(articles)
    print(f"done: {len(articles)} article(s), {len(cat_slugs)} categor(ies), {len(pages)} static page(s), homepage + sitemap written.")


if __name__ == "__main__":
    main()
