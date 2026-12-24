#!/usr/bin/env python3
"""Read-only smoke test for the public figure-first research archive."""
from html.parser import HTMLParser
from urllib.request import urlopen
from urllib.parse import urljoin, urlsplit
import argparse

BASE="https://codyshen0000.github.io/blog/"
FIXTURES=("2026-12-11","2026-12-18","2026-12-21","2026-12-22","2026-12-23","2026-12-24")
class Scan(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.dates=[]; self.cards=0; self.figures=0; self.tables=0
        self.original=0; self.figurelinks=0; self.h1=0; self.sources=0; self.captions=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); cl=a.get("class","").split()
        if tag=="a" and "href" in a: self.links.append(a["href"])
        if tag=="time" and "datetime" in a: self.dates.append(a["datetime"][:10])
        if "research-archive-card" in cl: self.cards+=1
        if tag=="figure" and ("research-figure" in cl or "paper-figure" in cl): self.figures+=1
        if "paper-figure" in cl: self.original+=1
        if "paper-figure-link" in cl: self.figurelinks+=1
        if "paper-source-links" in cl: self.sources+=1
        if tag=="figcaption": self.captions+=1
        if tag=="table": self.tables+=1
        if tag=="h1": self.h1+=1
def read(url):
    with urlopen(url,timeout=20) as r:
        assert r.status==200,(url,r.status)
        p=Scan();p.feed(r.read().decode("utf-8"));return p
def main():
    a=argparse.ArgumentParser();a.add_argument("--base",default=BASE);base=a.parse_args().base.rstrip("/")+"/"
    archive=read(urljoin(base,"research/"))
    assert archive.cards>=len(FIXTURES) and archive.figures>=1
    assert archive.dates==sorted(archive.dates,reverse=True)
    paths=list(dict.fromkeys(urljoin(base,h) for h in archive.links if urlsplit(urljoin(base,h)).netloc==urlsplit(base).netloc and urlsplit(urljoin(base,h)).path.endswith("/generative-models-daily/")))
    for d in FIXTURES:assert any(d.replace("-","/") in u for u in paths),d
    for u in paths:
        p=read(u)
        assert p.h1==1 and p.tables>=1 and p.sources>=1,(u,"article evidence",p.tables,p.sources)
        assert p.original>=1,(u,"directly displayed original paper figures")
        assert p.captions>=p.figures,(u,"caption")
        assert any("arxiv.org/" in h for h in p.links),u
        print("PASS",u,f"original_figures={p.original} original_links={p.figurelinks} tables={p.tables}")
    print("PASS archive",archive.cards,"issues")
if __name__=="__main__":main()
