#!/usr/bin/env python3
"""Verify the published research archive, current feed and full reading paths."""
import argparse
import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

BASE = "https://codyshen0000.github.io/blog/"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = []
        self.card = None
        self.in_card_title = False
        self.original_figures = 0
        self.original_images = 0
        self.in_original = False
        self.tables = 0
        self.h1 = 0
        self.links = []
        self.classic = False
        self.classic_toc = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cl = a.get("class", "").split()
        if tag == "body" and "rr-page" in cl:
            self.classic = True
        if a.get("id") == "rr-mobile-toc":
            self.classic_toc = True
        if tag == "article" and "research-archive-card" in cl:
            self.card = {"date": a.get("data-date", ""), "url": None}
            self.cards.append(self.card)
        if self.card is not None:
            if tag == "time" and "datetime" in a:
                self.card["date"] = a["datetime"][:10]
            if tag == "h2":
                self.in_card_title = True
            if tag == "a" and self.in_card_title and not self.card["url"]:
                self.card["url"] = a.get("href")
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "figure" and "paper-figure" in cl:
            self.original_figures += 1
            self.in_original = True
        if tag == "img" and self.in_original and a.get("src"):
            self.original_images += 1
        if tag == "table":
            self.tables += 1
        if tag == "h1":
            self.h1 += 1

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_card_title = False
        elif tag == "article":
            self.card = None
        elif tag == "figure":
            self.in_original = False

def parse(html):
    p = Scan()
    p.feed(html)
    return p

def download(url):
    with urlopen(url, timeout=30) as r:
        assert r.status == 200, (url, r.status)
        return r.read().decode("utf-8")

def same_blog(base, href):
    u = urljoin(base, href)
    b, p = urlsplit(base), urlsplit(u)
    assert p.scheme == b.scheme and p.netloc == b.netloc and p.path.startswith(b.path), u
    return u

def validate_archive(archive, base, expected_latest=None, expected_url=None):
    assert archive.cards, "no research cards"
    dates = [c["date"] for c in archive.cards]
    assert all(DATE.fullmatch(x) for x in dates), dates
    assert dates == sorted(set(dates), reverse=True), dates
    assert all(c["url"] for c in archive.cards), "missing full reading URL"
    paths = [same_blog(base, c["url"]) for c in archive.cards]
    if expected_latest:
        assert dates[0] == expected_latest, ("stale/missing expected issue", dates[0], expected_latest)
    if expected_url:
        assert paths[0] == same_blog(base, expected_url), (paths[0], expected_url)
    return dates, paths

def validate_feed(feed, dates, paths, base):
    issues = feed["issues"]
    assert len(issues) == min(3, len(dates)), "feed count mismatch"
    assert [i["date"] for i in issues] == dates[:3], "feed stale"
    assert [same_blog(base, i["url"]) for i in issues] == paths[:3], "feed reader link mismatch"
    assert all(i.get("title") for i in issues), "feed title missing"

def self_test():
    archive = parse('<article class="research-archive-card"><time datetime="2026-12-26"></time><h2><a href="/blog/research/2026-12-26/">Latest</a></h2></article>')
    dates, paths = validate_archive(archive, BASE, "2026-12-26")
    validate_feed({"issues":[{"date":"2026-12-26","url":"/blog/research/2026-12-26/","title":"Latest"}]}, dates, paths, BASE)
    try:
        validate_archive(archive, BASE, "2026-12-27")
    except AssertionError:
        print("PASS missing-latest negative fixture")
    else:
        raise AssertionError("missing latest falsely passed")
    try:
        validate_feed({"issues":[]}, dates, paths, BASE)
    except AssertionError:
        print("PASS missing-feed negative fixture")
    else:
        raise AssertionError("missing feed falsely passed")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default=BASE)
    p.add_argument("--expected-latest", help="Expected latest publication YYYY-MM-DD")
    p.add_argument("--expected-url", help="Expected latest full reading URL")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    self_test()
    if args.self_test:
        return
    base = args.base.rstrip("/") + "/"
    archive = parse(download(urljoin(base, "research/")))
    dates, paths = validate_archive(archive, base, args.expected_latest, args.expected_url)
    validate_feed(json.loads(download(urljoin(base, "research-feed.json"))), dates, paths, base)
    for date, url in zip(dates, paths):
        article = parse(download(url))
        assert article.h1 == 1 and article.tables >= 1, (url, "reader/tables")
        assert article.original_figures >= 1 and article.original_images >= 1, (url, "original figures")
        if article.classic:
            assert article.classic_toc, (url, "mobile TOC absent")
        print("PASS", date, url, f"original_images={article.original_images} tables={article.tables}")
    print("PASS archive & feed:", len(dates), "issues; latest", dates[0])

if __name__ == "__main__":
    main()
