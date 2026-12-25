#!/usr/bin/env python3
"""Regenerate the committed static pages. Python 3 only; no packages or build step needed to host."""
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT / "content" / name).read_text(encoding="utf-8"))
HOME, WORK, PHOTOS, VIDEOS = load("home.json"), load("work.json"), load("photographs.json"), load("videos.json")
DOMAIN = "https://justintan.work"

def e(value):
    return escape(str(value), quote=True)

def icon(name="arrow", size=20):
    paths = {
        "arrow": '<path d="M5 19 19 5M5 5h14v14"/>',
        "right": '<path d="M4 12h16m-6-6 6 6-6 6"/>',
        "left": '<path d="M20 12H4m6-6-6 6 6 6"/>',
        "down": '<path d="M12 4v16m-6-6 6 6 6-6"/>',
        "close": '<path d="m6 6 12 12M6 18 18 6"/>',
        "plus": '<path d="M12 4v16M4 12h16"/>',
        "play": '<path d="m8 5 11 7-11 7Z" fill="currentColor" stroke="none"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">{paths[name]}</svg>'

def photo_image(photo, base="", sizes="(max-width:600px) 46vw, (max-width:800px) 46vw, 30vw", eager=False):
    srcset = ", ".join(base + v["path"] + " " + str(v["width"]) + "w" for v in photo["variants"])
    source = photo["variants"][1]["path"] if len(photo["variants"]) > 1 else photo["variants"][0]["path"]
    priority = ' fetchpriority="high"' if eager else ""
    return (
        f'<picture><source type="image/webp" srcset="{e(srcset)}" sizes="{e(sizes)}">'
        f'<img src="{e(base + photo["original"])}" width="{photo["width"]}" height="{photo["height"]}" '
        f'alt="{e(photo["alt"])}" loading="{"eager" if eager else "lazy"}" decoding="async"{priority}></picture>'
    )

def ext(label, url, cls="link"):
    return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)} {icon("arrow", 13)}</a>'

def note(text, extra=""):
    return f'<p class="note {extra}">{e(text)}</p>' if text else ""

def nav(base, current):
    links = [("Work", base + "index.html#work", "work"), ("Film", base + "videography/", "video"), ("Photos", base + "photography/", "photo"), ("About", base + "index.html#about", "about")]
    items = "".join(f'<a href="{url}"{" aria-current=" + chr(34) + "page" + chr(34) if key == current else ""}>{name}</a>' for name, url, key in links)
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header wrap"><a class="brand" href="{base}index.html">Justin Tan</a><nav aria-label="Main navigation">{items}<a href="#contact">Contact</a></nav></header>'''

def footer():
    social = "".join(ext(s["title"], s["url"]) for s in HOME["socials"])
    return f'''<section id="contact" class="contact" aria-labelledby="contact-heading"><div class="wrap">
<h2 id="contact-heading">{e(HOME["contactTitle"])}</h2><p>{e(HOME["contactText"])}</p>
<a class="email" href="mailto:{e(HOME["email"])}">{e(HOME["email"])}</a><nav class="links" aria-label="Social profiles">{social}</nav></div></section>
<footer class="wrap site-footer"><span>© Justin Tan</span><a href="#top">Back to top</a></footer>'''

def video_dialog():
    return f'''<dialog class="viewer" id="video-viewer" aria-labelledby="video-title">
<div class="viewer-header"><h2 id="video-title">Video</h2><button class="viewer-close" data-close aria-label="Close video" autofocus><span>Close</span>{icon("close", 18)}</button></div>
<div class="viewer-stage video-stage"><p class="video-caption" id="video-description"></p></div>
<div class="viewer-footer"><span>Justin Tan</span><a id="video-external" href="https://www.youtube.com/" target="_blank" rel="noopener noreferrer">Watch on YouTube ↗</a></div>
</dialog>'''

def photo_dialog():
    return f'''<dialog class="viewer" id="photo-viewer" aria-labelledby="photo-title">
<div class="viewer-header"><h2 id="photo-title">Photograph</h2><button class="viewer-close" data-close aria-label="Close photograph" autofocus><span>Close</span>{icon("close", 18)}</button></div>
<div class="viewer-stage"><button class="viewer-arrow prev" data-prev aria-label="Previous photograph">{icon("left")}</button>
<img class="viewer-image" alt="" decoding="async">
<button class="viewer-arrow next" data-next aria-label="Next photograph">{icon("right")}</button></div>
<div class="viewer-footer"><span id="photo-position" role="status" aria-live="polite"></span><span class="viewer-help">← → to explore · Esc to close</span><a id="photo-original" href="#" target="_blank" rel="noopener noreferrer">Open original ↗</a></div>
</dialog>'''

def filter_bar(grid_id, categories, items, noun):
    counts = {c: sum(1 for i in items if i["category"] == c) for c in categories}
    buttons = f'<button class="filter" data-filter="all" aria-pressed="true">All <sup>{len(items)}</sup></button>'
    buttons += "".join(f'<button class="filter" data-filter="{e(c)}" aria-pressed="false">{e(c.title() if c.islower() else c)} <sup>{counts[c]}</sup></button>' for c in categories)
    return f'''<div class="filter-bar" data-filters="{grid_id}" data-count="{grid_id}-count" data-noun="{noun}" hidden><div class="filters" role="group" aria-label="Filter {noun}">{buttons}</div><p class="result-count" id="{grid_id}-count" aria-live="polite" role="status">{len(items):02d} {noun}</p></div>'''

def shell(title, description, body, page="home", path="", dialogs="", image="wp-content/uploads/2022/07/20220716221551_JTN06180-scaled.jpg", image_alt="Portrait of Justin Tan"):
    base = "../" * path.count("/")
    canonical = DOMAIN + "/" + path
    person = {"@context": "https://schema.org", "@type": "Person", "name": HOME["name"], "url": DOMAIN + "/", "jobTitle": HOME["role"],
              "worksFor": {"@type": "Organization", "name": "PSA International"}, "sameAs": [s["url"] for s in HOME["socials"]]}
    return f'''<!doctype html>
<html lang="en-GB" id="top">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<meta name="theme-color" content="#ffffff"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Justin Tan">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{DOMAIN}/{image}"><meta property="og:image:alt" content="{e(image_alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="{base}assets/favicon.svg">
<link rel="preload" href="{base}assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/site.css">
<script src="{base}assets/site.js" defer></script>
<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>
</head>
<body class="{page}-page">{nav(base, page)}
<main id="main">{body}</main>{footer()}{dialogs}
</body></html>
'''

def video_card(video, base="", compact=False):
    title = e(video["title"])
    attrs = f'data-video="{e(video["id"])}" data-title="{title}" data-description="{e(video["description"])}"'
    url = "https://www.youtube.com/watch?v=" + video["id"]
    full = "" if compact else f'<p>{e(video["description"])}</p>'
    return f'''<article class="film" data-category="{e(video["category"])}" id="film-{video["index"]:02d}">
<a class="project-cover" href="{url}" {attrs} aria-label="Play {title}"><img src="{e(base + video["thumbnail"])}" width="1280" height="720" alt="" loading="lazy" decoding="async"><span class="play">{icon("play", 20)}</span></a>
<p class="meta">{e(video["label"])}</p><h3>{title}</h3>{full}</article>'''

def explorer_image(base, name, alt, sizes):
    return f'<img src="{base}assets/work/{name}-1440.webp" srcset="{base}assets/work/{name}-720.webp 720w, {base}assets/work/{name}-1440.webp 1440w" sizes="{sizes}" width="1440" height="900" alt="{e(alt)}" loading="lazy" decoding="async">'

def proof():
    # Invented copy, labelled as such: it shows the kind of check, not a real PSA draft.
    return '''<figure class="proof"><div class="proof-sheet">
<p class="proof-label">Before</p>
<p class="proof-copy">The terminal handled its <mark>highest volume ever<sup>1</sup></mark> <mark>last year<sup>2</sup></mark>, making it the region’s <mark>leading green port<sup>3</sup></mark>.</p>
<ol class="proof-notes"><li>How much? Add the figure and its source.</li><li>Give the year. Someone will read this in two.</li><li>We can’t support this. Say what was done.</li></ol>
<p class="proof-label">After</p>
<p class="proof-copy">The terminal handled 2.1 million containers in 2025, its highest annual total. All of its yard cranes now run on electricity.</p>
</div><figcaption>An invented example of the checks. Not a real terminal or a PSA draft.</figcaption></figure>'''

def visual(slug, base, large=False):
    if slug == "globalpsa":
        return photo_image(PHOTOS[3], base, sizes="(max-width:760px) 100vw, 1200px")
    if slug == "ai-editorial":
        return proof()
    return explorer_image(base, "explorer-estate", "The explorer’s 3D view of Berlayar Rise, with six tall blocks, roads, trees and a panel for choosing a flat", "(max-width:760px) 100vw, 1200px" if large else "(max-width:760px) 100vw, 600px")

def home_page():
    works = "".join(
        f'''<article class="work work-{w["slug"]}">{'<div class="work-visual">' + visual(w["slug"], "") + "</div>"}
<div class="work-copy"><h3><a href="work/{w["slug"]}/">{e(w["title"])}</a></h3><p>{e(w["summary"])}</p></div></article>''' for w in WORK)
    films = "".join(video_card(next(v for v in VIDEOS if v["id"] == i), compact=True) for i in HOME["film"]["featured"])
    jobs = "".join(
        f'''<article class="job"><p class="dates">{e(j["dates"])}</p><div><h3>{e(j["title"])}</h3><p class="job-role">{e(j["role"])}</p><p>{e(j["text"])}</p></div>{note(j["note"])}</article>''' for j in HOME["experience"])
    study = "".join(f'<li><strong>{e(s["title"])}</strong><br>{e(s["place"])}</li>' for s in HOME["education"])
    strip = "".join(f'<a href="photography/#{PHOTOS[n-1]["id"]}">{photo_image(PHOTOS[n-1], sizes="(max-width:760px) 50vw, 25vw")}</a>' for n in (30, 47, 25, 23))
    first, second = HOME["headline"].split(". ", 1)
    body = f'''<section class="wrap hero" aria-labelledby="hero-heading"><div>
<h1 id="hero-heading">{e(first)}. <span class="swipe">{e(second)}</span></h1>
<p class="lede">{e(HOME["intro"])}</p>
<p class="links"><a class="button" href="#work">See the work</a>{ext("LinkedIn", HOME["socials"][0]["url"])}</p></div>
<div class="hero-side"><picture><source type="image/webp" srcset="assets/images/justin-portrait-480.webp 480w, assets/images/justin-portrait-960.webp 960w" sizes="(max-width:760px) 60vw, 28vw"><img src="wp-content/uploads/2022/07/20220716221551_JTN06180-scaled.jpg" width="1707" height="2560" alt="Justin Tan, smiling, in a dark shirt" fetchpriority="high"></picture>{note(HOME["heroNote"])}</div></section>
<section class="wrap section" id="work" aria-labelledby="work-title"><h2 id="work-title">Selected work</h2><div class="works">{works}</div></section>
<section class="tint" aria-labelledby="film-title"><div class="wrap section"><div class="split"><div><h2 id="film-title">{e(HOME["film"]["title"])}</h2><p class="lede">{e(HOME["film"]["text"])}</p></div>{note(HOME["film"]["note"])}</div>
<div class="films">{films}</div><p class="links"><a class="link" href="videography/">See all {len(VIDEOS)} films</a></p></div></section>
<section class="wrap section" id="experience" aria-labelledby="exp-title"><h2 id="exp-title">Experience</h2>{jobs}</section>
<section class="wrap section" id="about" aria-labelledby="about-title"><div class="split"><div><h2 id="about-title">About me</h2>{"".join(f'<p class="lede">{e(p)}</p>' for p in HOME["about"])}<ul class="study">{study}</ul>
<details><summary>{e(HOME["easterEgg"]["title"])}</summary><p>{e(HOME["easterEgg"]["text"])}</p></details></div>{note(HOME["aboutNote"])}</div>
<div class="strip">{strip}</div><p class="links"><a class="link" href="photography/">See {len(PHOTOS)} photographs</a></p></section>'''
    return shell("Justin Tan: corporate communications, digital and AI", HOME["description"], body, dialogs=video_dialog())

def work_page(index):
    w, base = WORK[index], "../../"
    following = WORK[(index + 1) % len(WORK)]
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in w["facts"])
    parts = []
    for s in w["sections"]:
        copy = "".join(f"<p>{e(p)}</p>" for p in s.get("text", []))
        if "list" in s:
            copy += '<ul class="articles">' + "".join(f'<li>{ext(a["title"], a["url"], "article-link")}</li>' for a in s["list"]) + "</ul>"
        parts.append(f'<section class="case-part split"><div><h2>{e(s["heading"])}</h2>{copy}</div>{note(s["note"])}</section>')
    if w["slug"] == "berlayar-explorer":
        parts.insert(1, '<div class="case-visual">' + explorer_image(base, "explorer-flat", "Inside a 30th-storey flat in the explorer, looking out of the living room window, with a floor plan and a storey slider", "(max-width:760px) 100vw, 1200px") + "</div>")
    links = f'<p class="links">{"".join(ext(a, b) for a, b in w["links"])}</p>' if w["links"] else ""
    body = f'''<article class="wrap case"><header><h1>{e(w["title"])}</h1><p class="lede">{e(w["lede"])}</p>{links}</header>
<div class="case-visual">{visual(w["slug"], base, True)}</div><dl class="facts">{facts}</dl>{"".join(parts)}
<p class="next">Next: <a href="../{following["slug"]}/">{e(following["title"])}</a></p></article>'''
    img = {"globalpsa": (PHOTOS[3]["original"], PHOTOS[3]["alt"]), "berlayar-explorer": ("assets/work/explorer-estate-1440.webp", "Berlayar Rise Explorer")}.get(w["slug"])
    extra = {"image": img[0], "image_alt": img[1]} if img else {}
    return shell(w["title"] + " | Justin Tan", w["summary"], body, "work", f'work/{w["slug"]}/', **extra)

def video_page():
    body = f'''<section class="wrap page-top"><h1>Film</h1><p class="lede">Brand films, event teasers, documentaries and a camper van trip through Australia.</p></section>
<section class="wrap" aria-label="Films">{filter_bar("video-grid", ["Brand & social", "People & stories", "Personal films"], VIDEOS, "films")}
<div class="films films-all" id="video-grid">{"".join(video_card(v, "../") for v in VIDEOS)}</div></section>'''
    return shell("Film | Justin Tan", f"{len(VIDEOS)} films by Justin Tan, from brand campaigns and event teasers to documentaries and travel.", body, "video", "videography/", video_dialog())

def photo_page():
    cards = "".join(
        f'<figure class="photo-card" id="{p["id"]}" data-category="{p["category"]}"><a class="photo-link" href="../{e(p["original"])}" data-photo aria-label="View photograph {p["index"]}: {e(p["alt"])}">'
        + photo_image(p, "../", eager=(p["index"] == 1)) + "</a></figure>" for p in PHOTOS)
    body = f'''<section class="wrap page-top"><h1>Photos</h1><p class="lede">People, places and food. No passport photos.</p></section>
<section class="wrap" aria-label="Photographs">{filter_bar("photo-grid", ["people", "places", "food"], PHOTOS, "photographs")}
<div class="photo-grid" id="photo-grid">{cards}</div></section>'''
    return shell("Photos | Justin Tan", f"{len(PHOTOS)} photographs of people, places and food by Justin Tan.", body, "photo", "photography/", photo_dialog())

def build():
    pages = {"index.html": home_page(), "videography/index.html": video_page(), "photography/index.html": photo_page()}
    pages.update({f'work/{w["slug"]}/index.html': work_page(i) for i, w in enumerate(WORK)})
    for name, markup in pages.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(markup, encoding="utf-8")
        print(f"Wrote {name} ({len(markup):,} characters)")
    notfound = f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Justin Tan</title><style>body{{margin:0;background:#fff;color:#15191f;font:18px/1.6 system-ui,sans-serif}}main{{padding:15vh 6vw;max-width:700px}}h1{{font-size:clamp(40px,7vw,80px);line-height:1.05;margin:0 0 24px}}a{{color:#1846c9}}.n{{color:#1846c9;font-style:italic}}</style></head><body><main><h1>This page isn’t here.</h1><p class="n">Checked twice.</p><p><a id="home-link" href="{DOMAIN}/">Go to the homepage</a></p></main><script>if(location.hostname.endsWith('.github.io')){{document.getElementById('home-link').href=location.pathname.startsWith('/portfolio/')?'/portfolio/':'/';}}</script></body></html>'''
    (ROOT / "404.html").write_text(notfound, encoding="utf-8")
    (ROOT / ".nojekyll").touch()
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    paths = [n[:-len("index.html")] for n in pages]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{DOMAIN}/{p}</loc></url>' for p in paths) + "</urlset>\n", encoding="utf-8")

if __name__ == "__main__":
    build()
