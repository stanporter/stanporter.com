# Stan Porter

Static author site for Stan Porter. Plain HTML, CSS, and a small script. No framework.

The files are meant to be served from the domain root. `CNAME` contains `stanporter.com` for GitHub Pages. `.nojekyll` keeps Pages from running Jekyll. The workflow in `.github/workflows/pages.yml` publishes the static files from `main`.

## Pages

- `/` Home
- `/books` Catalog
- `/newsletter` Sign-up and free novella
- `/arc` ARC waitlist
- `/about` Author biography
- `/privacy` Privacy policy
- `/contact` Contact email

## Update the catalog

The catalog is grouped by world, then by series. Edit `data/books.json`, then run:

```sh
python3 scripts/build.py
```

That rewrites the HTML pages. Buy links go in each book's `buyUrl`. Leave `null` to show the coming date.

## Dust Hold teaser test

Variant A is the main cut. Variant B is the clean cut.

On a first visit the site assigns A or B at random, 50/50, and stores that letter in `localStorage` under `stanporter-teaser-variant`. Later visits reuse it. There are no cookies and no analytics.

Force a cut for testing:

- `/?teaser=a`
- `/?teaser=b`

The teaser cut stays in `localStorage`. It is not passed into the MailerLite forms.

## Local preview

```sh
python3 scripts/serve.py --port 4173
```

Then open `http://127.0.0.1:4173/` and `http://127.0.0.1:4173/privacy`.

## Brand

Accent color is `#C9A24A`. The header uses the transparent SP bar beside the wordmark. Favicon files are `favicon.ico` and `favicon-32.png`. The Apple touch icon is `apple-touch-icon.png`.

## Still to add

- Buy links

Newsletter and ARC use MailerLite's official embeds. The ARC form should keep adding people to the MailerLite group ARC waitlist.
