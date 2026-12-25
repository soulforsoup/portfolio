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
| Page templates and metadata | `scripts/build.py` |

Then rebuild, check, and commit the generated pages too:

```sh
python3 scripts/build.py
python3 scripts/check.py
```

## Design idea

The site reads like an edited proof. Copy is black on white; notes in blue add a source, a detail or a joke. Keep the jokes in the notes.

## Notes

- `CNAME` keeps the custom domain. Don't remove it.
- All original files under `wp-content` are unchanged, so old image links still work.
- The before-and-after proof in the AI case study is invented and labelled as such.
- Schibsted Grotesk is self-hosted under the SIL Open Font License (`assets/fonts/OFL.txt`).
- Photographs and writing belong to their owners. This repository grants no reuse licence for them.
