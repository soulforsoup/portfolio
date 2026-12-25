# Justin Tan: portfolio

Static site for [justintan.work](https://justintan.work/). Plain HTML, CSS and JavaScript, with no framework or build service. GitHub Pages serves the committed files.

## Preview locally

```sh
python3 -m http.server 8000
```

## Edit the site

| What to change | Where |
| --- | --- |
| Headline, experience, education, about, contact | `content/home.json` |
| Case studies | `content/work.json` |
| Films | `content/videos.json` |
| Photos | `content/photographs.json` |
| Look and layout | `assets/site.css` |
| Filters, video player, photo viewer | `assets/site.js` |
| The 3D container yard | `src/yard.js`, then run `sh scripts/build-yard.sh` |
| Page templates and metadata | `scripts/build.py` |

Then rebuild, check, and commit the generated pages too:

```sh
python3 scripts/build.py
python3 scripts/check.py
```

## Design idea

The homepage opens on a 3D container yard: each project is a container, and picking one makes the crane lift it. Yellow opens and closes the site, and each project owns one solid colour (set in `content/work.json`). Every project has one thing to play with. Keep it to one.

## Notes

- `CNAME` keeps the custom domain. Don't remove it.
- All original files under `wp-content` are unchanged, so old image links still work.
- The example sentence in the AI case study is invented and labelled as such.
- `assets/yard.js` bundles three.js (MIT). If 3D isn’t available, the homepage shows the projects as a plain list.
- The window views in `assets/work/floor-*.webp` are captured from Berlayar Rise Explorer.
- Schibsted Grotesk is self-hosted under the SIL Open Font License (`assets/fonts/OFL.txt`).
- Photographs and writing belong to their owners. This repository grants no reuse licence for them.
