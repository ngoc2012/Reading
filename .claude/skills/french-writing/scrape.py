#!/usr/bin/env python3
"""Fetch press pages without loading raw HTML into the agent's context.

  scrape.py ARTICLE_URL OUT.txt      fetch + write paragraphs; skips URLs already read (use --force to refetch)
  scrape.py --links PAGE_URL REGEX   list links matching REGEX that are NOT already read
  scrape.py --check URL              exit 0 if URL already read, 1 if new (prints nothing)
  scrape.py --record URL STATUS WORDS   add URL to the read list manually

Read list: ~/Reading/french-lessons/read-links.txt  (TSV: url, date, status, words; '#' = comment)
Do not open that file for checks; use --check / --links, which read it inside this script.
"""
import datetime
import html
import pathlib
import re
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
PAYWALL = re.compile(r"accessible aux abonnés|réservé aux abonnés", re.I)
CSS_NOISE = re.compile(r"[{};]|:root|var\(|function\s*\(|@media|\.spip_|cookie", re.I)
SEEN = pathlib.Path.home() / "Reading/french-lessons/read-links.txt"


def read_set() -> set[str]:
    if not SEEN.exists():
        return set()
    return {ln.split("\t", 1)[0].strip() for ln in SEEN.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")}


def record(url: str, status: str, words_: int) -> None:
    SEEN.parent.mkdir(parents=True, exist_ok=True)
    if not SEEN.exists():
        SEEN.write_text("# url\tdate\tstatus\twords\n", encoding="utf-8")
    with SEEN.open("a", encoding="utf-8") as f:
        f.write(f"{url}\t{datetime.date.today().isoformat()}\t{status}\t{words_}\n")


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def paragraphs(doc: str) -> list[str]:
    doc = re.sub(r"(?is)<(script|style|figcaption|nav|header|footer)[^>]*>.*?</\1>", "", doc)
    out = []
    for raw in re.findall(r"(?is)<p[^>]*>(.*?)</p>", doc):
        t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
        t = re.sub(r"\[\d{1,2}\]", "", t)                              # [1] footnote markers
        t = re.sub(r"(?<=[A-Za-zÀ-ÿ»)])\d{1,2}(?=[\s.,;:)»]|$)", "", t)  # études1. -> études.
        t = re.sub(r"\s\d{1,2}\s(?=[,.;:])", "", t)                      # "brésiliens 1 ," -> "brésiliens,"
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) < 60 or CSS_NOISE.search(t) or t.startswith("Cet article est paru"):
            continue
        out.append(t)
    merged = []                                                        # lowercase start = page-break split
    for t in out:
        if merged and t[:1].islower():
            merged[-1] += " " + t
        else:
            merged.append(t)
    return merged


def words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def article(url: str, out_path: str, force: bool) -> None:
    if url in read_set() and not force:
        print(f"SKIP already read: {url} (use --force to refetch)")
        sys.exit(3)
    doc = get(url)
    paras = paragraphs(doc)
    text = "\n\n".join(paras)
    paywalled = bool(PAYWALL.search(doc)) and words(text) < 300
    pathlib.Path(out_path).write_text(text, encoding="utf-8")
    status = "paywall" if paywalled else "free"
    record(url, status, words(text))
    print(f"words={words(text)} paras={len(paras)} paywall={'YES' if paywalled else 'no'} -> {out_path}")


def links(page_url: str, pattern: str) -> None:
    doc = get(page_url)
    seen = read_set()
    new, skipped = [], 0
    for href in re.findall(r'href="([^"#]+)"', doc):
        absu = urllib.parse.urljoin(page_url, href)
        if re.search(pattern, absu) and absu not in new:
            if absu in seen:
                skipped += 1
            else:
                new.append(absu)
    print("\n".join(new))
    print(f"# new={len(new)} already_read_hidden={skipped}", file=sys.stderr)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--links"] and len(args) == 3:
        links(args[1], args[2])
    elif args[:1] == ["--check"] and len(args) == 2:
        sys.exit(0 if args[1] in read_set() else 1)
    elif args[:1] == ["--record"] and len(args) == 4:
        record(args[1], args[2], int(args[3]))
    elif len(args) in (2, 3) and not args[0].startswith("--"):
        article(args[0], args[1], "--force" in args)
    else:
        sys.exit(__doc__)
