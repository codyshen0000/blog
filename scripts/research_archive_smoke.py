#!/usr/bin/env python3
"""Read-only, dependency-free smoke checks for the public research archive."""
import argparse
from html.parser import HTMLParser
from urllib.request import urlopen
from urllib.parse import urljoin, urlsplit

BASE = "https://codyshen0000.github.io/blog/"
FIXTURES = ("2026-12-11","2026-12-18","2026-12-21","2026-12-22","2026-12-23","2026-12-24")

class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []; self.dates = []; self.figures = 0; self.captions = 0
        self.tables = 0; self.h1 = 0; self.cards = 0; self.hero_chart = 0; self.measures = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); classes = a.get("class", "").split()
        if tag == "a" and "href" in a: self.links.append(a["href"])
        if tag == "time" and "datetime" in a: self.dates.append(a["datetime"])
        if tag == "figure" and ("research-figure" in classes or "research-chart" in classes): self.figures += 1
        if tag == "figcaption": self.captions += 1
        if tag == "table": self.tables += 1
        if tag == "h1": self.h1 += 1
        if "research-archive-card" in classes: self.cards += 1
        if "er-hero-chart" in classes: self.hero_chart += 1
        if "er-measure" in classes: self.measures += 1

def read(url):
    with urlopen(url, timeout=20) as response:
        assert response.status == 200, (url, response.status)
        page = Scan(); page.feed(response.read().decode("utf-8"))
        return page

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=BASE)
    args = parser.parse_args()
    base = args.base.rstrip("/") + "/"
    archive = read(urljoin(base,"research/"))
    dates = [v[:10] for v in archive.dates]
    assert archive.cards >= len(FIXTURES), archive.cards
    assert all(d in dates for d in FIXTURES), dates
    assert dates == sorted(dates, reverse=True), dates
    assert archive.figures >= 1 and archive.captions >= archive.figures
    assert archive.measures >= len(FIXTURES) * 2, archive.measures
    paths = []
    for href in archive.links:
        u = urljoin(base, href)
        if urlsplit(u).netloc == urlsplit(base).netloc and urlsplit(u).path.endswith("/generative-models-daily/"):
            paths.append(u)
    paths = list(dict.fromkeys(paths))
    assert len(paths) >= len(FIXTURES), paths
    for date in FIXTURES:
        assert any(date.replace("-", "/") in url for url in paths), date
    for url in paths:
        page = read(url)
        assert page.h1 == 1, (url, "heading")
        if any(d.replace('-', '/') in url for d in FIXTURES):
            minimum_tables = {'2026/12/11':4, '2026/12/18':2, '2026/12/21':1, '2026/12/22':2, '2026/12/23':2, '2026/12/24':2}
            required = next(n for d, n in minimum_tables.items() if d in url)
            assert page.tables >= required, (url, 'tables', page.tables, required)
        assert page.figures >= 1 and page.captions >= page.figures, (url, "figure/caption")
        assert page.hero_chart == 1 and page.measures >= 2, (url, "hero chart")
        assert any("arxiv.org/" in href for href in page.links), (url, "paper source link")
        print("PASS", url, f"figures={page.figures} tables={page.tables}")
    print(f"PASS archive: {archive.cards} cards, {len(paths)} issues, chronological order and sources")

if __name__ == "__main__":
    main()
