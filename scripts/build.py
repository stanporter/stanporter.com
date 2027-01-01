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
MAGNET_URL = "https://dl.bookfunnel.com/j8ykr7ugfv"
MAGNET_GIFT = (
    "Free for subscribers: Mara Chen - Read Everything First is a standalone novella "
    "and prequel companion to Miller's Guy (Eli). Read it first, or anytime."
)
MAILERLITE_SCRIPT = (
    "<script>(function(w,d,e,u,f,l,n){w[f]=w[f]||function(){(w[f].q=w[f].q||[]).push(arguments);},"
    "l=d.createElement(e),l.async=1,l.src=u,n=d.getElementsByTagName(e)[0],n.parentNode.insertBefore(l,n);"
    "})(window,document,'script','https://assets.mailerlite.com/js/universal.js','ml');"
    "ml('account','2897062');</script>"
)
COMING_NEXT_BLURB = (
    "The Empire spans the stars and long ago stopped looking down. Hidden in its lodges, "
    "an order with no master plan finds the rare few willing to hang a blade over the throne. "
    "In Book 1, a newly made Sword comes to Low Harbor. Low Harbor is a mining world that ran dry while the "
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


def find_series(series_id: str) -> dict:
    for series in DATA["series"]:
        if series["id"] == series_id:
            return series
    raise KeyError(series_id)


def world_for_series(series_id: str) -> dict:
    for world in DATA["worlds"]:
        if series_id in world.get("seriesIds", []):
            return world
    raise KeyError(series_id)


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


def coming_next_card_article(heading_id: str, heading_tag: str = "h2") -> str:
    return f"""
        <article class="book" id="emperors-swords">
          {coming_next_card_html()}
          <div class="book-body">
            <p class="kicker">Coming next</p>
            <{heading_tag} id="{esc(heading_id)}">{esc(COMING_NEXT_TITLE)}</{heading_tag}>
            <p class="desc">{esc(COMING_NEXT_BLURB)}</p>
            <div class="actions">
              <a class="button" href="/newsletter">Join the newsletter to hear when it's out</a>
            </div>
          </div>
        </article>"""


def coming_next_html(heading_id: str, world_name: str) -> str:
    return f"""
      <section class="section" aria-labelledby="{esc(heading_id)}">
        <p class="kicker">{esc(world_name)}</p>
        <h2 id="{esc(heading_id)}-heading">Coming next</h2>
        {coming_next_card_article(heading_id)}
      </section>"""


def arc_cta_html() -> str:
    return """
      <section class="section" aria-labelledby="arc-cta-heading">
        <div class="cta-panel">
          <p class="kicker">Advance readers</p>
          <h2 id="arc-cta-heading">Join the ARC team</h2>
          <p>Advance reader copies go to a capped team of about 100 readers who post an honest review of any rating on Amazon or Goodreads around release. Applicants join a waitlist and are invited as spots open.</p>
          <div class="actions">
            <a class="button" href="/arc">Join the ARC team</a>
          </div>
        </div>
      </section>"""


def buy_html(book: dict) -> str:
    if book.get("buyUrl"):
        return f'<p><a class="button" href="{esc(book["buyUrl"])}">Buy</a></p>'
    if book.get("readerMagnet"):
        return f'<p><a class="button" href="{esc(MAGNET_URL)}">Get the free novella</a></p>'
    return f'<p class="coming-release">Coming {esc(book["releaseLabel"])}</p>'


def book_html(series: dict, book: dict, featured: bool = False) -> str:
    featured_class = " book-featured" if featured else ""
    world = world_for_series(series["id"])
    teaser = (
        teaser_html(f"{world['name']} · Dust Hold teaser. Tap play for sound.")
        if featured
        else ""
    )
    cover = cover_html(series, book, featured=featured)
    return f"""
        <article class="book{featured_class}" id="{esc(book["id"])}">
          {teaser}
          {cover}
          <div class="book-body">
            <p class="kicker">{esc(series_label(series, book))}</p>
            <h4>{esc(book["title"])}</h4>
            <p class="date">{esc(book["releaseLabel"])}</p>
            {magnet_note_html(book)}
            <p class="desc">{esc(book["description"])}</p>
            {buy_html(book)}
          </div>
        </article>"""


def magnet_note_html(book: dict) -> str:
    if not book.get("readerMagnet"):
        return ""
    return f'<p class="magnet-note">{esc(MAGNET_GIFT)}</p>'


def series_block_html(series: dict) -> str:
    books = [
        book_html(series, book, featured=bool(book.get("teaser")))
        for book in series["books"]
    ]
    return f"""
      <section class="series-block" id="{esc(series["id"])}" aria-labelledby="{esc(series["id"])}-heading">
        <h3 id="{esc(series["id"])}-heading">{esc(series["name"])}</h3>
        <div class="book-list">
          {''.join(books)}
        </div>
      </section>"""


def catalog_html() -> str:
    blocks = []
    for world in DATA["worlds"]:
        intro = f'<p class="world-intro">{esc(world["intro"])}</p>' if world.get("intro") else ""
        if world.get("comingNext"):
            inner = coming_next_card_article("coming-next-books", heading_tag="h3")
        else:
            inner = "\n".join(series_block_html(find_series(series_id)) for series_id in world["seriesIds"])
        blocks.append(
            f"""
      <section class="world-block" id="{esc(world["id"])}" aria-labelledby="{esc(world["id"])}-heading">
        <p class="kicker">World</p>
        <h2 id="{esc(world["id"])}-heading">{esc(world["name"])}</h2>
        {intro}
        {inner}
      </section>"""
        )
    return "\n".join(blocks)


def series_cards_html(series_ids: list[str]) -> str:
    cards = []
    for series_id in series_ids:
        series = find_series(series_id)
        count = len(series["books"])
        first = series["books"][0]
        if series["kind"] == "novellas":
            detail = (
                f"{count} novellas. Includes the free reader magnet {first['title']}. "
                "It is a standalone novella and prequel companion to Miller's Guy (Eli)."
            )
        else:
            detail = f"{count} books. The first is {series_label(series, first)}: {first['title']}."
        cards.append(
            f"""
          <article class="series-card">
            <h4><a href="/books#{esc(series["id"])}">{esc(series["name"])}</a></h4>
            <p class="muted">{esc(detail)}</p>
          </article>"""
        )
    return "\n".join(cards)


def series_overview_html() -> str:
    groups = []
    for world in DATA["worlds"]:
        intro = f'<p class="world-intro">{esc(world["intro"])}</p>' if world.get("intro") else ""
        if world.get("comingNext"):
            body = f"""
        <p><a href="/books#{esc(world["id"])}">Coming next: {esc(COMING_NEXT_TITLE)}</a></p>"""
        else:
            body = f"""
        <div class="series-grid">
          {series_cards_html(world["seriesIds"])}
        </div>"""
        groups.append(
            f"""
        <section class="world-group" id="home-{esc(world["id"])}" aria-labelledby="home-{esc(world["id"])}-heading">
          <h3 id="home-{esc(world["id"])}-heading"><a href="/books#{esc(world["id"])}">{esc(world["name"])}</a></h3>
          {intro}
          {body}
        </section>"""
        )
    return "\n".join(groups)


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
  <script src="/js/header.js" defer></script>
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
    world = world_for_series(series["id"])
    _, magnet = find_book(DATA["readerMagnetId"])
    coming_world = next(item for item in DATA["worlds"] if item.get("comingNext"))
    body = f"""
    <div class="wrap">
      <section class="hero">
        <p class="eyebrow">Science fiction</p>
        <h1>Stan Porter</h1>
        <hr class="rule">
        <p class="tagline">{esc(AUTHOR_LINE)}</p>
      </section>

      <section class="section" aria-labelledby="next-release-heading">
        <p class="kicker">Next release · {esc(world["name"])}</p>
        <div class="release-layout">
          {teaser_html(f"{world['name']} · Miller's Guy (Eli) Book 1 teaser. Tap play for sound.")}
          <div class="release-copy">
            {cover_html(series, book, featured=True)}
            <h2 id="next-release-heading">{esc(book["title"])}</h2>
            <p class="kicker">{esc(world["name"])} · {esc(series_label(series, book))}</p>
            <p class="date">{esc(book["releaseLabel"])}</p>
            <p class="desc">{esc(book["description"])}</p>
            <div class="actions">
              <a class="button" href="/books#{esc(book["id"])}">Book details</a>
              <a class="button" href="{esc(MAGNET_URL)}">Get the free novella</a>
            </div>
          </div>
        </div>
      </section>

      <section class="section" aria-labelledby="magnet-heading">
        <div class="cta-panel">
          <p class="kicker">Reader magnet · {esc(world["name"])}</p>
          <h2 id="magnet-heading">Get a free novella</h2>
          <p>{esc(MAGNET_GIFT)}</p>
          <p class="desc">{esc(magnet["description"])}</p>
          <div class="actions">
            <a class="button" href="{esc(MAGNET_URL)}">Get the free novella</a>
          </div>
        </div>
      </section>

      <section class="section" aria-labelledby="series-heading">
        <p class="kicker">Catalog</p>
        <h2 id="series-heading">Worlds and series</h2>
        {series_overview_html()}
      </section>

      {coming_next_html("coming-next-home", coming_world["name"])}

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
        <p class="tagline">Titles are grouped by world, then by series.</p>
      </section>
      {catalog_html()}
      {arc_cta_html()}
    </div>
    """
    return layout(
        "Books",
        "Books by Stan Porter grouped by world: The Miller's Guy World and The Emperor's Swords of Damocles.",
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
        <p class="tagline">{esc(MAGNET_GIFT)}</p>
      </section>
      <section class="section prose">
        <p>{esc(magnet["description"])}</p>
        <div class="actions">
          <a class="button" href="{esc(MAGNET_URL)}">Get the free novella</a>
        </div>
        <p>The form below is for readers who only want the newsletter.</p>
        <div class="ml-embedded" data-form="AAg98r"></div>
        <noscript><p>Sign-up needs JavaScript. Or email stan@stanporter.com.</p></noscript>
        <p class="form-fallback">Or email <a href="mailto:stan@stanporter.com">stan@stanporter.com</a>.</p>
        <p>See the <a href="/privacy">privacy policy</a> for how sign-up data will be handled.</p>
      </section>
    </div>
    """
    return layout(
        "Newsletter",
        MAGNET_GIFT,
        "/newsletter",
        body,
        extra_head=MAILERLITE_SCRIPT,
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
        <p>Stan Porter writes in the long half of hurry-up-and-wait: airport gates, hotel rooms, meeting rooms where the meeting never quite starts, and the long and short hops in between. His first world began as a single note on a phone. One delay at a time it grew into a mind map that looked like a spider's web, and then into twenty-four books. The next one is an empire. He writes the people who keep enormous systems running and the ones who have to decide whether those systems deserve to.</p>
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
        <!-- Template for the author to review. This page is a plain-English template for an author newsletter site. It is not legal advice. Review it and update it before relying on it. -->

        <h2>Who this covers</h2>
        <p>This policy describes the Stan Porter author site and the newsletter connected to it. The site is run under the pen name Stan Porter.</p>

        <h2>What this site collects</h2>
        <p>The pages themselves do not ask for an account. The newsletter sign-up asks for an email address and any other fields that form shows. The ARC waitlist form on the <a href="/arc">ARC page</a> asks for an email address, a first name, and an optional note on where you review.</p>
        <p>If you write to the contact address, the email and whatever you include in it are received so the message can be answered.</p>

        <h2>Newsletter sign-ups</h2>
        <p>Email sign-ups are processed by MailerLite. MailerLite stores the address and sends the newsletter. The free novella is Mara Chen - Read Everything First. It is a standalone novella and a prequel companion to Miller's Guy (Eli).</p>
        <p>The Dust Hold teaser test stores only the letter A or B in this browser, so the same cut is shown again. That preference stays on the device. It is not sent with the sign-up form, and it is not used to identify you.</p>

        <h2>ARC waitlist</h2>
        <p>The <a href="/arc">ARC page</a> is the waitlist for advance reader copies. Those sign-ups are processed by MailerLite, the same service that processes the newsletter. MailerLite stores the email address, first name, and any optional review location you give, and places the sign-up in the ARC waitlist group. Applicants are invited as spots open. The waitlist is not the ARC team group.</p>

        <h2>Book deliveries and advance copies</h2>
        <p>The free novella download is handled through BookFunnel. Readers enter an email address on that page to receive the file and join the newsletter. Book deliveries and ARC or beta downloads are also handled through BookFunnel. BookFunnel receives the details needed to deliver the file you asked for.</p>

        <h2>Email</h2>
        <p>Email sent to the author address is handled by Proton Mail.</p>

        <h2>No sale of data</h2>
        <p>Reader data is not sold. It is used to send the newsletter, deliver books or advance copies you requested, and answer messages.</p>

        <h2>Unsubscribe</h2>
        <p>Every newsletter includes a one-click unsubscribe link. After you unsubscribe, MailerLite stops sending that newsletter to the address.</p>

        <h2>Access and deletion</h2>
        <p>You can ask to see the personal data held about you, or ask for it to be deleted. Send that request to the contact email below. The request will be handled for the newsletter list, delivery records the author controls, and mailbox copies, as far as those services allow.</p>

        <h2>Cookies, local storage, and analytics</h2>
        <p>The <a href="/newsletter">newsletter</a> and <a href="/arc">ARC</a> pages, and only those pages, load MailerLite's form script. That script may set cookies. Those forms use Google reCAPTCHA to block spam. reCAPTCHA is subject to <a href="https://policies.google.com/privacy">Google's privacy policy</a> and <a href="https://policies.google.com/terms">Google's terms</a>.</p>
        <p>The rest of the site sets no cookies and has no analytics. It does not load third-party analytics scripts.</p>
        <p>It stores one preference in the browser's local storage: which Dust Hold teaser cut to show. That preference stays on the device. It is not a cookie.</p>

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
        <p>Readers on the team post an honest review of any rating on Amazon or Goodreads around release. Applicants join a waitlist and are invited as spots open. Non-reviewers are rotated out after each book.</p>
        <p>The form asks for an email address and a first name. Where you review is optional: Amazon, Goodreads, BookBub, or a blog or other place.</p>
        <!-- MailerLite ARC form NaZicw. The form must add people to the MailerLite group "ARC waitlist". Do not use the group "ARC team". -->
        <div class="ml-embedded" data-form="NaZicw"></div>
        <noscript><p>Sign-up needs JavaScript. Or email stan@stanporter.com.</p></noscript>
        <p class="form-fallback">Or email <a href="mailto:stan@stanporter.com?subject=ARC">stan@stanporter.com</a> with the subject ARC.</p>
        <p>See the <a href="/privacy">privacy policy</a> for how sign-up data will be handled.</p>
      </section>
    </div>
    """
    return layout(
        "Join the ARC team",
        "Join the Stan Porter ARC waitlist. Advance reader copies go to a capped team of about 100 readers.",
        "/arc",
        body,
        extra_head=MAILERLITE_SCRIPT,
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
