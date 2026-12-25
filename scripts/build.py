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
<meta name="theme-color" content="#ffc917"><link rel="canonical" href="{canonical}">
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
    bits = [("record volumes", "2.1 million containers, its highest total,", "How many? Give the figure."),
            ("last year", "in 2025", "Which year? This will still be online in two."),
            ("the region’s leading green port", "running all its yard cranes on electricity", "Can we prove that? Say what was done instead.")]
    b = [f'<span class="claim" role="button" tabindex="0" data-fix="{e(f)}" data-why="{e(y)}">{e(t)}</span>' for t, f, y in bits]
    return f'''<div class="demo proof" data-proof><p class="demo-task">Three claims here wouldn’t pass. Tap each one.</p>
<p class="proof-copy">The terminal handled {b[0]} {b[1]} and is now {b[2]}.</p>
<p class="proof-why" aria-live="polite">Nothing checked yet.</p>
<div class="demo-foot"><span class="proof-score">0 of 3 fixed</span><button class="demo-button" data-reset hidden>Start again</button></div>
<p class="demo-small">An invented example, not a real terminal or a PSA draft.</p></div>'''

def teu_demo():
    ring = 2 * 3.14159265 * 150
    return f'''<div class="demo teu" data-teu><svg viewBox="0 0 360 360" role="img" aria-label="A ring around the Earth, filled by the line of containers">
<circle cx="180" cy="180" r="128" class="globe"/><path class="globe-lines" d="M52 180h256M180 52v256M180 52c-86 60-86 196 0 256M180 52c86 60 86 196 0 256M72 112c60 34 156 34 216 0M72 248c60-34 156-34 216 0"/>
<circle cx="180" cy="180" r="150" class="ring-bg"/><circle cx="180" cy="180" r="150" class="ring" stroke-dasharray="{ring:.1f}" stroke-dashoffset="{ring * (1 - .4535):.1f}" transform="rotate(-90 180 180)"/></svg>
<div><p class="demo-task">PSA Mumbai handled a record 3 million TEUs in 2026. How far is that, end to end?</p>
<p class="big"><output data-km>18,174</output> km</p><p><output data-pct>45</output>% of the way round the Earth</p>
<label for="teu-range"><output data-n>3,000,000</output> TEUs</label><input id="teu-range" type="range" min="0" max="3000000" step="10000" value="3000000">
<p class="demo-small">1 TEU is a 20-foot container, 6.058 m long. <a href="https://www.globalpsa.com/psa-mumbai-celebrates-record-3-million-teus/" target="_blank" rel="noopener noreferrer">Read the article</a></p></div></div>'''

FLOORS = sorted(int(p.stem[-2:]) for p in (ROOT / "assets/work").glob("floor-*.webp"))
def floor_demo(base=""):
    imgs = "".join(f'<img src="{base}assets/work/floor-{n:02d}.webp" width="920" height="590" alt="{"The modelled view from a south-facing living room window on storey " + str(n) if n == 5 else ""}" loading="lazy" decoding="async"{" class=" + chr(34) + "on" + chr(34) if n == 5 else ""} data-floor="{n}">' for n in FLOORS)
    return f'''<div class="demo floors" data-floors><div class="window">{imgs}<p class="storey" aria-hidden="true"><b data-storey>5</b> storey</p></div>
<label for="floor-range">Take the lift. Same flat, higher floor.</label><input id="floor-range" type="range" min="0" max="{len(FLOORS) - 1}" value="0" aria-valuetext="Storey 5"></div>'''

def demo(slug, base=""):
    return {"globalpsa": teu_demo, "ai-editorial": proof, "berlayar-explorer": lambda: floor_demo(base)}[slug]()

def home_page():
    tabs = "".join(f'<button data-box="{e(w["box"])}" data-color="{w["color"]}" style="--c:{w["color"]}" aria-pressed="{"true" if i == 0 else "false"}">{e(w["short"])}</button>' for i, w in enumerate(WORK))
    cards = "".join(f'<div class="card" data-card><p>{e(w["summary"])}</p><a href="work/{w["slug"]}/">Read the case study {icon("right", 18)}</a></div>' for w in WORK)
    projects = "".join(f'''<section class="project" style="--c:{w["color"]}" aria-labelledby="p-{w["slug"]}"><div class="wrap project-in"><div class="project-copy"><h2 id="p-{w["slug"]}">{e(w["title"])}</h2><p>{e(w["lede"])}</p><a class="more" href="work/{w["slug"]}/">Read the case study {icon("right", 18)}</a></div>{demo(w["slug"])}</div></section>''' for w in WORK)
    films = "".join(video_card(next(v for v in VIDEOS if v["id"] == i), compact=True) for i in HOME["film"]["featured"])
    jobs = "".join(f'''<article class="job"><p class="dates">{e(j["dates"])}</p><div><h3>{e(j["title"])}</h3><p class="job-role">{e(j["role"])}</p></div><p>{e(j["text"])}</p></article>''' for j in HOME["experience"])
    study = "".join(f'<li><strong>{e(s["title"])}</strong><br>{e(s["place"])}</li>' for s in HOME["education"])
    body = f'''<section class="yard" aria-labelledby="hero-heading"><canvas aria-hidden="true"></canvas><div class="wrap yard-in">
<div class="yard-head"><h1 id="hero-heading">{e(HOME["headline"])}</h1><p class="lede">{e(HOME["intro"])}</p></div>
<div class="yard-pick"><div class="tabs" role="group" aria-label="Pick a container to see the project">{tabs}</div>{cards}</div></div></section>
<div id="work">{projects}</div>
<section class="dark" aria-labelledby="film-title"><div class="wrap section"><h2 id="film-title">{e(HOME["film"]["title"])}</h2><p class="lede">{e(HOME["film"]["text"])}</p>
<div class="films">{films}</div><a class="more" href="videography/">See all {len(VIDEOS)} films {icon("right", 18)}</a></div></section>
<section class="wrap section" id="experience" aria-labelledby="exp-title"><h2 id="exp-title">Experience</h2>{jobs}</section>
<section class="about" id="about" aria-labelledby="about-title"><div class="wrap section about-in"><picture><source type="image/webp" srcset="assets/images/justin-portrait-480.webp 480w, assets/images/justin-portrait-960.webp 960w" sizes="(max-width:760px) 90vw, 40vw"><img src="wp-content/uploads/2022/07/20220716221551_JTN06180-scaled.jpg" width="1707" height="2560" alt="Justin Tan, smiling, in a dark shirt" loading="lazy"></picture>
<div><h2 id="about-title">About me</h2>{"".join(f'<p class="lede">{e(p)}</p>' for p in HOME["about"])}<ul class="study">{study}</ul>
<a class="more" href="photography/">See my photographs {icon("right", 18)}</a>
<details><summary>{e(HOME["easterEgg"]["title"])}</summary><p>{e(HOME["easterEgg"]["text"])}</p></details></div></div></section>
<script type="module" src="assets/yard.js"></script>'''
    return shell("Justin Tan: corporate communications, digital and AI", HOME["description"], body, dialogs=video_dialog(), image="assets/work/yard.jpg", image_alt="A stack of shipping containers labelled with Justin Tan’s projects")

def work_page(index):
    w, base = WORK[index], "../../"
    following = WORK[(index + 1) % len(WORK)]
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in w["facts"])
    parts = []
    for s in w["sections"]:
        copy = "".join(f"<p>{e(p)}</p>" for p in s.get("text", []))
        if "list" in s:
            copy += '<ul class="articles">' + "".join(f'<li>{ext(a["title"], a["url"], "article-link")}</li>' for a in s["list"]) + "</ul>"
        parts.append(f'<section class="case-part"><h2>{e(s["heading"])}</h2><div>{copy}</div></section>')
    big = "(max-width:760px) 100vw, 1200px"
    if w["slug"] == "globalpsa":
        picture = f'<div class="wrap case-visual">{photo_image(PHOTOS[3], base, sizes=big)}</div>'
    elif w["slug"] == "berlayar-explorer":
        picture = f'<div class="wrap case-visual">{explorer_image(base, "explorer-estate", "The explorer’s 3D view of Berlayar Rise, with tall blocks, roads, trees and a panel for choosing a flat", big)}</div>'
    else:
        picture = ""
    links = f'<p class="links">{"".join(ext(a, b, "more") for a, b in w["links"])}</p>' if w["links"] else ""
    body = f'''<article><header class="project case-top" style="--c:{w["color"]}"><div class="wrap project-in"><div class="project-copy"><h1>{e(w["title"])}</h1><p>{e(w["lede"])}</p>{links}</div>{demo(w["slug"], base)}</div></header>
<div class="wrap"><dl class="facts">{facts}</dl>{"".join(parts)}</div>{picture}
<a class="next" style="--c:{following["color"]}" href="../{following["slug"]}/"><span class="wrap">Next: {e(following["title"])} {icon("right", 30)}</span></a></article>'''
    return shell(w["title"] + " | Justin Tan", w["summary"], body, "work", f'work/{w["slug"]}/', image="assets/work/yard.jpg", image_alt="A stack of shipping containers labelled with Justin Tan’s projects")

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
