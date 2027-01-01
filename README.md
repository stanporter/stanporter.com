# Stan Porter

Static author site for Stan Porter. Plain HTML, CSS, and a small script. No framework.

The files are meant to be served from the domain root. `CNAME` contains `stanporter.com` for GitHub Pages. `.nojekyll` keeps Pages from running Jekyll. The workflow in `.github/workflows/pages.yml` publishes the static files from `main`.

## Pages

- `/` Home
- `/books` Catalog
- `/newsletter` Sign-up placeholder and free novella
- `/arc` ARC waitlist placeholder
- `/about` Biography placeholder
- `/privacy` Privacy policy
- `/contact` Contact placeholder

## Update the catalog

Edit `data/books.json`, then run:

```sh
python3 scripts/build.py
```

That rewrites the HTML pages. Buy links go in each book's `buyUrl`. Leave `null` to keep the placeholder.

## Dust Hold teaser test

Variant A is the main cut. Variant B is the clean cut.

On a first visit the site assigns A or B at random, 50/50, and stores that letter in `localStorage` under `stanporter-teaser-variant`. Later visits reuse it. There are no cookies and no analytics.

Force a cut for testing:

- `/?teaser=a`
- `/?teaser=b`

The same letter is written to the newsletter placeholder as `data-teaser-variant` and as a hidden input named `teaser_variant`.

## Local preview

```sh
python3 scripts/serve.py --port 4173
```

Then open `http://127.0.0.1:4173/` and `http://127.0.0.1:4173/privacy`.

## Brand

Accent color is `#C9A24A`. The header uses the transparent SP bar beside the wordmark. Favicon files are `favicon.ico` and `favicon-32.png`. The Apple touch icon is `apple-touch-icon.png`.

## Placeholders still open

- Buy links
- About biography
- Contact email
- Privacy contact email
- MailerLite newsletter embed
- MailerLite ARC waitlist embed, group ARC waitlist
