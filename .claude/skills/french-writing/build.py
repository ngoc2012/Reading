#!/usr/bin/env python3
"""Build a French writing lesson page.

  build.py lesson.json out/index.html

lesson.json: "article" (one string) or "articles" (list of {title, source, date, url, text}).
explain.json (optional, same folder as lesson.json): per-sentence help shown in a popup.
  [{"match": "unique substring inside the sentence", "fr": "simpler French paraphrase",
    "vi": "short Vietnamese explanation"}, ...]
Sentences are split by the same rule as the page (SPLIT below); sentences without help show
"no explanation yet" and are counted in the build report.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PLACEHOLDER = re.compile(r'(<script id="lesson-data" type="application/json">)(.*?)(</script>)', re.S)
MIN_WORDS = 2000
# Sentence end = . ! ? … (optionally followed by ») then whitespace; "M. X" / "Mme." are not ends.
# Must stay identical to SENT_SRC in template.html.
SPLIT = re.compile(r"(?<=[.!?…])(?<![MDJ]\.)\s+|(?<=[.!?…]»)\s+")


def compose(data: dict) -> dict:
    if "articles" in data:
        parts, sources = [], []
        for a in data["articles"]:
            parts.append(f"{a['title']} — {a.get('source', '')}, {a.get('date', '')}".strip(" ,—"))
            parts.append(a["text"].strip())
            sources.append({"name": a.get("source", ""), "url": a.get("url", ""), "date": a.get("date", "")})
        data["article"] = "\n\n".join(parts)
        names = list(dict.fromkeys(s["name"] for s in sources if s["name"]))  # unique, in order
        data["source"] = {"name": "; ".join(names),
                          "section": data.get("source", {}).get("section", ""),
                          "date": data.get("source", {}).get("date", ""),
                          "url": sources[0]["url"] if sources else ""}
    return data


def normalise(article: str) -> tuple[str, list[str]]:
    """Paragraphs as the page sees them: split on blank lines, drop empty ones, join with \\n\\n."""
    paras = [p for p in re.split(r"\n\s*\n", article) if p.strip()]
    return "\n\n".join(paras), paras


def sentence_spans(paras: list[str]) -> list[tuple[int, int]]:
    """(start, end) offsets in the joined article, one per sentence, same rule as the page."""
    spans, off = [], 0
    for p in paras:
        start = off
        for m in SPLIT.finditer(p):
            end = off + m.start()
            if end > start:
                spans.append((start, end))
            start = off + m.end()
        if off + len(p) > start:
            spans.append((start, off + len(p)))
        off += len(p) + 2
    return spans


def pattern(quote: str) -> str:
    return "".join("[ \xa0 ]" if c == " " else re.escape(c) for c in quote)


def find(quote: str, article: str):
    return re.search(pattern(quote), article)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    data = compose(json.loads(src.read_text(encoding="utf-8")))
    article, paras = normalise(data.get("article", ""))

    errors = []
    if not re.fullmatch(r"[a-z0-9-]+", str(data.get("id", ""))):
        errors.append("id must match [a-z0-9-]+")
    if not article.strip():
        errors.append("article is empty")
    seen = set()
    for a in data.get("annotations", []):
        aid = a.get("id")
        if aid in seen:
            errors.append(f"duplicate annotation id {aid}")
        seen.add(aid)
        if a.get("type") not in ("structure", "vocab"):
            errors.append(f"annotation {aid}: type must be structure or vocab")
        m = find(a.get("quote", ""), article) if a.get("quote") else None
        if not m:
            errors.append(f"annotation {aid}: quote not in article: {a.get('quote', '')[:60]!r}")
        else:
            a["quote"] = m.group(0)

    # per-sentence help
    spans = sentence_spans(paras)
    help_map: dict[str, dict] = {}
    help_file = src.parent / "explain.json"
    if help_file.exists():
        for h in json.loads(help_file.read_text(encoding="utf-8")):
            m = find(h["match"], article)
            if not m:
                errors.append(f"explain: match not in article: {h['match'][:60]!r}")
                continue
            if len(re.findall(pattern(h["match"]), article)) > 1:
                errors.append(f"explain: match occurs more than once, make it longer: {h['match'][:60]!r}")
                continue
            hits = [i for i, (s, e) in enumerate(spans) if s <= m.start() < e]
            if not hits:
                errors.append(f"explain: no sentence for {h['match'][:60]!r}")
                continue
            sid = str(hits[0])
            if sid in help_map:
                errors.append(f"explain: two entries for sentence {sid} ({h['match'][:40]!r})")
                continue
            help_map[sid] = {"fr": h["fr"], "vi": h["vi"]}
            if h.get("terms"):  # optional glossary of key phrases: [{"term", "vi"}]
                help_map[sid]["terms"] = h["terms"]
    if errors:
        sys.exit("build failed:\n  " + "\n  ".join(errors))

    data["article"] = article
    data["help"] = help_map
    data.pop("articles", None)

    words = len(article.split())
    print(f"sentences={len(spans)} with_help={len(help_map)} missing={len(spans) - len(help_map)}")
    if words < MIN_WORDS:
        print(f"WARNING: article has {words} words, target {MIN_WORDS}. Add another free article.")

    # Escape "</" so the JSON can never close the <script> tag early.
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    template = (HERE / "template.html").read_text(encoding="utf-8")
    html_out, n = PLACEHOLDER.subn(lambda m: m.group(1) + blob + m.group(3), template)
    if n != 1:
        sys.exit('template placeholder <script id="lesson-data"> not found exactly once')

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")
    print(f"{out} ({words} words, {len(data.get('annotations', []))} notes)")


if __name__ == "__main__":
    main()
