#!/usr/bin/env python3
"""Render the static pages from data/books.json."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))

AUTHOR_LINE = (
    "Stan Porter writes science fiction in the long half of hurry-up-and-wait: "
    "airports, hotel rooms, and hops long and short."
)
COMING_NEXT_TITLE = "The Emperor's Swords of Damocles"
COMING_NEXT_BLURB = (
    "The Empire spans the stars and long ago stopped looking down. Hidden in its lodges, "
    "an order with no master plan finds the rare few willing to hang a blade over the throne. "
    "In Book 1, a newly made Sword comes to Low Harbor, a mining world that ran dry while the "
    "Empire looked away. A criminal cabal, a hard-handed corporation and the people caught "
    "between them all believe they're the good guys, and he has to learn whether the Empire "
    "is evil, neglectful, or simply too big to be anything else."
)

NAV = [
    ("/", "Home"),
    ("/books", "Books"),
    ("/newsletter", "Newsletter"),
    ("/arc", "ARC"),
    ("/about", "About"),
    ("/contact", "Contact"),
]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def series_label(series: dict, book: dict) -> str:
    if book.get("number"):
        return f"{series['name']} · Book {book['number']}"
    return series["name"]


def find_book(book_id: str) -> tuple[dict, dict]:
    for series in DATA["series"]:
        for book in series["books"]:
            if book["id"] == book_id:
                return series, book
    raise KeyError(book_id)


def nav_html(current: str) -> str:
    items = []
    for href, label in NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        items.append(f'<li><a href="{href}"{current_attr}>{esc(label)}</a></li>')
    return "\n          ".join(items)


def teaser_html(caption: str) -> str:
    return f"""
        <div class="teaser-block">
          <button class="teaser-play" type="button" data-teaser-play aria-label="Play Dust Hold teaser">Play teaser</button>
          <div class="teaser-frame" data-teaser-player>
            <video
              playsinline
              controls
              preload="metadata"
              poster="/media/dust-hold-teaser-a.jpg"
              width="1080"
              height="1920"
              data-variant="A"
              aria-label="Miller's Guy (Eli) Book 1, Dust Hold teaser"
            >
              <source src="/media/dust-hold-teaser-a.mp4" type="video/mp4">
            </video>
          </div>
          <p class="teaser-caption">{esc(caption)}</p>
        </div>"""


def cover_alt(series: dict, book: dict) -> str:
    if book.get("number"):
        return f"{book['title']} — {series['name']} Book {book['number']} cover"
    return f"{book['title']} — {series['name']} cover"


def cover_html(series: dict, book: dict, featured: bool = False) -> str:
    cover = book.get("cover")
    if not cover:
        number = f"Book {book['number']}" if book.get("number") else "Novella"
        return f"""
          <div class="cover" aria-hidden="true">
            <span class="cover-series">{esc(series["name"])}</span>
            <span class="cover-title">{esc(book["title"])}</span>
            <span class="cover-num">{esc(number)}</span>
          </div>"""
    featured_class = " cover-featured" if featured else ""
    loading = "eager" if featured else "lazy"
    return f"""
          <img class="cover-art{featured_class}" src="{esc(cover)}" width="600" height="960" alt="{esc(cover_alt(series, book))}" loading="{loading}" decoding="async">"""


def coming_next_card_html() -> str:
    return f"""
          <div class="cover" aria-hidden="true">
            <span class="cover-series">Coming next</span>
            <span class="cover-title">{esc(COMING_NEXT_TITLE)}</span>
            <span class="cover-num">Book 1</span>
          </div>"""


def coming_next_html(heading_id: str) -> str:
    return f"""
      <section class="section" aria-labelledby="{esc(heading_id)}">
        <p class="kicker">Coming next</p>
        <article class="book" id="emperors-swords">
          {coming_next_card_html()}
          <div class="book-body">
            <h2 id="{esc(heading_id)}">{esc(COMING_NEXT_TITLE)}</h2>
            <p class="desc">{esc(COMING_NEXT_BLURB)}</p>
            <div class="actions">
              <a class="button" href="/newsletter">Join the newsletter to hear when it's out</a>
            </div>
          </div>
        </article>
      </section>"""


def arc_cta_html() -> str:
    return """
      <section class="section" aria-labelledby="arc-cta-heading">
        <div class="cta-panel">
          <p class="kicker">Advance readers</p>
          <h2 id="arc-cta-heading">Join the ARC team</h2>
          <p>Advance reader copies go to a capped team of about 100 readers who post an honest review, any rating, on Amazon or Goodreads around release. Applicants join a waitlist and are invited as spots open.</p>
          <div class="actions">
            <a class="button" href="/arc">Join the ARC team</a>
          </div>
        </div>
      </section>"""


def buy_html(book: dict) -> str:
    if book.get("buyUrl"):
        return f'<p><a href="{esc(book["buyUrl"])}">Buy</a></p>'
    if book.get("readerMagnet"):
        return '<p><a href="/newsletter">Get it with the newsletter</a></p>'
    return '<p><span class="buy-placeholder">Buy link placeholder</span></p>'


def book_html(series: dict, book: dict, featured: bool = False) -> str:
    featured_class = " book-featured" if featured else ""
    teaser = teaser_html("Dust Hold teaser. Tap play for sound.") if featured else ""
    cover = cover_html(series, book, featured=featured)
    return f"""
        <article class="book{featured_class}" id="{esc(book["id"])}">
          {teaser}
          {cover}
          <div class="book-body">
            <p class="kicker">{esc(series_label(series, book))}</p>
            <h3>{esc(book["title"])}</h3>
            <p class="date">{esc(book["releaseLabel"])}</p>
            <p class="desc">{esc(book["description"])}</p>
            {buy_html(book)}
          </div>
        </article>"""


def catalog_html() -> str:
    blocks = []
    for series in DATA["series"]:
        books = []
        for book in series["books"]:
            books.append(book_html(series, book, featured=bool(book.get("teaser"))))
        blocks.append(
            f"""
      <section class="series-block" id="{esc(series["id"])}" aria-labelledby="{esc(series["id"])}-heading">
        <h2 id="{esc(series["id"])}-heading">{esc(series["name"])}</h2>
        <div class="book-list">
          {''.join(books)}
        </div>
      </section>"""
        )
    return "\n".join(blocks)


def series_overview_html() -> str:
    cards = []
    for series in DATA["series"]:
        count = len(series["books"])
        first = series["books"][0]
        if series["kind"] == "novellas":
            detail = f"{count} novellas. Includes the free reader magnet, {first['title']}."
        else:
            detail = f"{count} books, beginning with {series_label(series, first)}: {first['title']}."
        cards.append(
            f"""
          <article class="series-card">
            <h3><a href="/books#{esc(series["id"])}">{esc(series["name"])}</a></h3>
            <p class="muted">{esc(detail)}</p>
          </article>"""
        )
    return "\n".join(cards)


def layout(title: str, description: str, current: str, body: str, extra_head: str = "") -> str:
    full_title = title if title == "Stan Porter" else f"{title} · Stan Porter"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#1b1e22">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/css/site.css">
  <script src="/js/teaser.js"></script>
  <meta property="og:title" content="Stan Porter">
  <meta property="og:image" content="/og.jpg">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="/og.jpg">
  {extra_head}
</head>
<body>
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="wordmark" href="/"><img src="/stanporter-mark.svg" width="38" height="16" alt="">Stan Porter</a>
      <nav class="site-nav" aria-label="Primary">
        <ul>
          {nav_html(current)}
        </ul>
      </nav>
    </div>
  </header>
  <main id="content">
    {body}
  </main>
  <footer class="site-footer">
    <div class="wrap footer-inner">
      <p>Copyright 2027 Stan Porter</p>
      <p class="footer-line">{esc(AUTHOR_LINE)}</p>
      <p><a href="/privacy">Privacy</a> · <a href="/newsletter">Newsletter</a></p>
    </div>
  </footer>
</body>
</html>
"""


def home_page() -> str:
    series, book = find_book(DATA["nextReleaseId"])
    magnet_series, magnet = find_book(DATA["readerMagnetId"])
    body = f"""
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Science fiction</p>
        <h1>Stan Porter</h1>
        <hr class="rule">
        <p class="tagline">{esc(AUTHOR_LINE)}</p>
      </section>

      <section class="section" aria-labelledby="next-release-heading">
        <p class="kicker">Next release</p>
        <div class="release-layout">
          {teaser_html("Miller's Guy (Eli) Book 1 teaser. Tap play for sound.")}
          <div class="release-copy">
            {cover_html(series, book, featured=True)}
            <h2 id="next-release-heading">{esc(book["title"])}</h2>
            <p class="kicker">{esc(series_label(series, book))}</p>
            <p class="date">{esc(book["releaseLabel"])}</p>
            <p class="desc">{esc(book["description"])}</p>
            <div class="actions">
              <a class="button" href="/books#{esc(book["id"])}">Book details</a>
              <a class="button button-ghost" href="/newsletter">Get a free novella</a>
            </div>
          </div>
        </div>
      </section>

      <section class="section" aria-labelledby="magnet-heading">
        <div class="cta-panel">
          <p class="kicker">Reader magnet</p>
          <h2 id="magnet-heading">Get a free novella</h2>
          <p>{esc(magnet["title"])} is free for newsletter subscribers.</p>
          <p class="muted">{esc(series_label(magnet_series, magnet))}</p>
          <div class="actions">
            <a class="button" href="/newsletter">Get a free novella</a>
          </div>
        </div>
      </section>

      <section class="section" aria-labelledby="series-heading">
        <p class="kicker">Catalog</p>
        <h2 id="series-heading">Series overview</h2>
        <div class="series-grid">
          {series_overview_html()}
        </div>
      </section>

      {coming_next_html("coming-next-home")}

      {arc_cta_html()}
    </div>
    """
    return layout(
        "Stan Porter",
        AUTHOR_LINE,
        "/",
        body,
    )


def books_page() -> str:
    body = f"""
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Catalog</p>
        <h1>Books</h1>
        <hr class="rule">
        <p class="tagline">Every title is listed with its series name.</p>
      </section>
      {catalog_html()}
      {coming_next_html("coming-next-books")}
      {arc_cta_html()}
    </div>
    """
    return layout(
        "Books",
        "Books by Stan Porter, grouped by series, including Miller's Guy (Eli), Romeo Delta, novellas, The Legend, and Tradewind.",
        "/books",
        body,
    )


def newsletter_page() -> str:
    _, magnet = find_book(DATA["readerMagnetId"])
    body = f"""
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Newsletter</p>
        <h1>Get a free novella</h1>
        <hr class="rule">
        <p class="tagline">{esc(magnet["title"])} is the reader magnet. Subscribe, and the novella is free.</p>
      </section>
      <section class="section prose">
        <p>The newsletter is for release news.</p>
        <div class="mailerlite-slot" data-mailerlite-form data-teaser-variant="A">
          <p class="kicker">MailerLite form placeholder</p>
          <p>TODO: Paste the MailerLite embedded form here. This box is the marked place for that embed.</p>
          <p class="muted">Until the form is embedded, this page does not collect email addresses.</p>
          <input type="hidden" name="teaser_variant" value="A">
          <p class="muted">Hidden field hook: <code>teaser_variant</code> will be A or B, matching the Dust Hold teaser this visitor was shown.</p>
        </div>
        <p>See the <a href="/privacy">privacy policy</a> for how sign-up data will be handled.</p>
      </section>
    </div>
    """
    return layout(
        "Newsletter",
        "Join the Stan Porter newsletter and get the free novella Mara Chen - Read Everything First.",
        "/newsletter",
        body,
    )


def about_page() -> str:
    body = f"""
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">About</p>
        <h1>Stan Porter</h1>
        <hr class="rule">
        <p class="tagline">{esc(AUTHOR_LINE)}</p>
      </section>
      <section class="section prose">
        <p>Stan Porter writes in the long half of hurry-up-and-wait: airport gates, hotel rooms, meeting rooms where the meeting never quite starts, and the hops, long and short, in between. His first world began as a single note on a phone and grew, one delay at a time, into a mind map that looked like a spider's web, and then into twenty-four books. The next one is an empire. He writes the people who keep enormous systems running, and the ones who have to decide whether those systems deserve to.</p>
      </section>
    </div>
    """
    return layout(
        "About",
        AUTHOR_LINE,
        "/about",
        body,
    )


def privacy_page() -> str:
    body = """
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Privacy</p>
        <h1>Privacy policy</h1>
        <hr class="rule">
        <p class="tagline">Last updated: January 1, 2027</p>
      </section>
      <section class="section prose">
        <div class="policy-note">
          <p class="todo-mark">Template for the author to review</p>
          <p>This page is a plain-English template for an author newsletter site. It is not legal advice. Review it and update it before relying on it.</p>
        </div>

        <h2>Who this covers</h2>
        <p>This policy describes the Stan Porter author site and the newsletter connected to it. The site is run under the pen name Stan Porter.</p>

        <h2>What this site collects</h2>
        <p>The pages themselves do not ask for an account. The newsletter sign-up, once the MailerLite form is embedded, will ask for an email address and any other fields that form shows. The ARC waitlist form on the <a href="/arc">ARC page</a>, once embedded, will ask for an email address, a first name, and an optional note on where you review. Until those forms are embedded, this site does not collect email addresses.</p>
        <p>If you write to the contact address, the email and whatever you include in it are received so the message can be answered.</p>

        <h2>Newsletter sign-ups</h2>
        <p>Email sign-ups are processed by MailerLite. MailerLite stores the address and sends the newsletter. The free novella offered to subscribers is Mara Chen - Read Everything First.</p>
        <p>The Dust Hold teaser test stores only the letter A or B in this browser, so the same cut is shown again. That value can be passed into the sign-up form as <code>teaser_variant</code> so sign-ups can be compared by teaser cut. It is not used to identify you.</p>

        <h2>ARC waitlist</h2>
        <p>The <a href="/arc">ARC page</a> is the waitlist for advance reader copies. Those sign-ups are processed by MailerLite, the same service that processes the newsletter. MailerLite stores the email address, first name, and any optional review location you give, and places the sign-up in the ARC waitlist group. Applicants are invited as spots open. The waitlist is not the ARC team group.</p>

        <h2>Book deliveries and advance copies</h2>
        <p>Book deliveries, and ARC or beta downloads, are handled through BookFunnel. BookFunnel receives the details needed to deliver the file you asked for.</p>

        <h2>Email</h2>
        <p>Email sent to the author address is handled by Proton Mail.</p>

        <h2>No sale of data</h2>
        <p>Reader data is not sold. It is used to send the newsletter, deliver books or advance copies you requested, and answer messages.</p>

        <h2>Unsubscribe</h2>
        <p>Every newsletter includes a one-click unsubscribe link. After you unsubscribe, MailerLite stops sending that newsletter to the address.</p>

        <h2>Access and deletion</h2>
        <p>You can ask to see the personal data held about you, or ask for it to be deleted. Send that request to the contact email below. The request will be handled for the newsletter list, delivery records the author controls, and mailbox copies, as far as those services allow.</p>

        <h2>Cookies, local storage, and analytics</h2>
        <p>This site does not use tracking cookies and does not run analytics. It does not load third-party analytics scripts.</p>
        <p>It stores one preference in the browser's local storage: which Dust Hold teaser cut to show. That preference stays on the device. It is not a cookie.</p>
        <p>When the MailerLite form is embedded, MailerLite may set cookies needed to run that form. If that happens, this policy should be updated to say so.</p>

        <h2>Contact</h2>
        <p><a href="mailto:stan@stanporter.com">stan@stanporter.com</a></p>
      </section>
    </div>
    """
    return layout(
        "Privacy",
        "Privacy policy for the Stan Porter author newsletter site. Last updated January 1, 2027.",
        "/privacy",
        body,
    )


def arc_page() -> str:
    body = """
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Advance readers</p>
        <h1>Join the ARC team</h1>
        <hr class="rule">
        <p class="tagline">Advance reader copies go to a capped team of about 100 readers.</p>
      </section>
      <section class="section prose">
        <p>Readers on the team post an honest review, any rating, on Amazon or Goodreads around release. Applicants join a waitlist and are invited as spots open. Non-reviewers are rotated out after each book.</p>
        <p>The form asks for an email address and a first name. Where you review is optional: Amazon, Goodreads, BookBub, or a blog or other place.</p>
        <div class="mailerlite-slot" data-mailerlite-form data-mailerlite-group="ARC waitlist">
          <p class="kicker">MailerLite form placeholder</p>
          <p>TODO: Paste the MailerLite embedded form here. This form must add people to the MailerLite group <strong>ARC waitlist</strong>. Do not use the group ARC team.</p>
          <p class="muted">Fields for that embed: email, first name, and optional “Where do you review?” with Amazon, Goodreads, BookBub, and blog/other.</p>
          <p class="muted">Until the form is embedded, this page does not collect email addresses.</p>
        </div>
        <p>See the <a href="/privacy">privacy policy</a> for how sign-up data will be handled.</p>
      </section>
    </div>
    """
    return layout(
        "Join the ARC team",
        "Join the Stan Porter ARC waitlist. Advance reader copies go to a capped team of about 100 readers.",
        "/arc",
        body,
    )


def contact_page() -> str:
    body = """
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Contact</p>
        <h1>Contact</h1>
        <hr class="rule">
        <p class="tagline">Email is the contact method for this site.</p>
      </section>
      <section class="section prose">
        <p><a href="mailto:stan@stanporter.com">stan@stanporter.com</a></p>
        <p>Newsletter sign-up is on the <a href="/newsletter">newsletter page</a>. Privacy requests are described in the <a href="/privacy">privacy policy</a>.</p>
      </section>
    </div>
    """
    return layout(
        "Contact",
        "Contact Stan Porter at stan@stanporter.com.",
        "/contact",
        body,
    )


def not_found_page() -> str:
    body = """
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Missing page</p>
        <h1>Page not found</h1>
        <hr class="rule">
        <p class="tagline">That address is not on this site.</p>
        <div class="actions">
          <a class="button" href="/">Back to home</a>
        </div>
      </section>
    </div>
    """
    return layout("Page not found", "That page is not on the Stan Porter site.", "", body)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    pages = {
        "index.html": home_page(),
        "books.html": books_page(),
        "newsletter.html": newsletter_page(),
        "arc.html": arc_page(),
        "about.html": about_page(),
        "privacy.html": privacy_page(),
        "contact.html": contact_page(),
        "404.html": not_found_page(),
    }
    for name, content in pages.items():
        write(ROOT / name, content)
        if name != "index.html" and name != "404.html":
            folder = name.removesuffix(".html")
            write(ROOT / folder / "index.html", content)
    print("Wrote", ", ".join(pages))


if __name__ == "__main__":
    main()
