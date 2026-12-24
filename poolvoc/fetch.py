"""Pull public App Store reviews from Apple's customer-review feed. The only module that uses the network.

Reviewer names and profile links are in the feed; they are never kept.
"""
from __future__ import annotations

import hashlib
import time
import urllib.request
import xml.etree.ElementTree as ET

ATOM, IM = "{http://www.w3.org/2005/Atom}", "{http://itunes.apple.com/rss}"
COUNTRIES = ("us", "ca", "gb", "au")
MAX_PAGES = 10  # the feed stops at 10 pages of 50 reviews
# Two spellings of the same newest-first feed. Apple caches them separately, so one can be empty while
# the other has data.
SORTS = ("", "sortby=mostrecent/")


def feed_url(app_id: str, country: str, page: int, attempt: int) -> str:
    sort = SORTS[attempt % len(SORTS)]
    return f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/{sort}xml"


def http_get(url: str, timeout: float = 20.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "review-statistics/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # fixed https host
        return resp.read().decode("utf-8")


def parse_feed(xml: str, brand: str, country: str) -> tuple[list[dict], int | None]:
    """Reviews on one page, and the last page number the feed advertises."""
    root = ET.fromstring(xml)
    out = []
    for e in root.findall(f"{ATOM}entry"):
        rating = e.find(f"{IM}rating")
        if rating is None:  # some feeds list the app itself first
            continue
        body = next((c.text for c in e.findall(f"{ATOM}content") if c.get("type") == "text"), "") or ""
        rid = e.findtext(f"{ATOM}id")
        out.append({"key": hashlib.sha256(f"{country}:{rid}".encode()).hexdigest()[:16], "brand": brand,
                    "country": country, "rating": int(rating.text), "date": e.findtext(f"{ATOM}updated")[:10],
                    "title": (e.findtext(f"{ATOM}title") or "").strip(), "text": body.strip()})
    last = None
    for link in root.findall(f"{ATOM}link"):
        href = link.get("href", "")
        if link.get("rel") == "last" and "page=" in href:
            last = int(href.split("page=")[1].split("/")[0])
    return out, last


def pull(app_id: str, brand: str, country: str, get=http_get, sleep=time.sleep, tries: int = 4, first: int = 0) -> tuple[list[dict], list[int]]:
    """All pages for one app and country. Returns reviews and the pages that stayed empty."""
    reviews, empty, last, page = [], [], MAX_PAGES, 1
    while page <= min(last, MAX_PAGES):
        got = []
        for attempt in range(first, first + tries):
            try:
                got, adv = parse_feed(get(feed_url(app_id, country, page, attempt)), brand, country)
            except (OSError, ET.ParseError):
                got, adv = [], None
            sleep(0.6)
            if got:
                last = adv or last
                break
        if not got:
            empty.append(page)
            if page == 1:  # most likely no reviews in this country; a later pass will try again
                break
        reviews += got
        page += 1
    return reviews, empty


def merge(old: list[dict], new: list[dict]) -> list[dict]:
    """Union by review key; the first copy seen wins."""
    seen = {r["key"]: r for r in old}
    for r in new:
        seen.setdefault(r["key"], r)
    return list(seen.values())
