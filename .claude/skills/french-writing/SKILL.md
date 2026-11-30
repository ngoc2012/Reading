---
name: french-writing
description: Build a French C1-C2 reading and rewriting lesson (single HTML, JS inline) from free press articles on Le Monde diplomatique and similar outlets. Left = article text (target about 2000 words, several articles if needed); right = notes on complex structures and rich vocabulary, explained via richesse syntaxique, nuances lexicales and articulation du raisonnement; bottom = learner rewrite autosaved to a .txt beside the HTML, plus a copy-correction-prompt button. Use for French writing practice, C1/C2 French, or /french-writing.
---

# french-writing

Output: `~/Reading/french-lessons/<id>/index.html` (+ learner's `rewrite-<id>.txt` at runtime).
Explanations in Vietnamese; French examples in French. Read this file only; do not read
the other files unless editing them. Works the same in Claude Code and OpenCode (shell + web search tools).

## Tools (use these, do not read raw HTML)

Scripts live in the project: `/home/minh-ngu/Reading/.claude/skills/french-writing/` (below: `SKILL_DIR`).

- `scrape.py URL OUT.txt`: fetch an article, write clean paragraphs, print
  `words=… paywall=YES|no`. Use this instead of a web-fetch tool (often blocked, returns huge pages) or reading pages in context.
- `scrape.py --links PAGE REGEX`: list article links on a section/home page, hiding links already read.
- `scrape.py --check URL`: exit 0 if already read, 1 if new.
- Read list: `~/Reading/french-lessons/read-links.txt` (TSV: url, date, status, words). Every
  `scrape.py` fetch appends to it. **Never print or open it**: use `--check` / `--links`.
  `scrape.py` refuses already-read URLs (exit 3); `--force` overrides.
- `build.py lesson.json out/index.html`: validates quotes (matches NBSP/narrow spaces for you),
  warns under 2000 words, writes the page.
- `example/lesson.example.json`: schema reference. Copy its shape; do not re-derive it.

## Steps

1. **Find free articles.** Take `scrape.py --links https://www.monde-diplomatique.fr/ '/20\d\d/\d\d/[A-Z]+/\d+$'`
   (also `/archives`); it returns only unread links. Scrape candidates. Keep only `paywall=no` with a full ending: the last
   paragraph should be a note or bibliography, not `Aperçu` or `(…)`. Teasers of about 300 words
   are paywalled even when `paywall=no`. Skip `lemonde.fr`, `lefigaro.fr`, `nouvelobs.com`,
   `lepoint.fr` unless a free full text is confirmed (they are mostly paywalled or blocked).
2. **Reach about 2000 words.** Add articles until the total is at least 2000. Prefer one theme
   (the same country or debate) so the lesson hangs together. Never pad with paywalled text,
   and never invent or reconstruct article text.
3. **Write `lesson.json`** with `articles` (title, source, date, url, text) and `annotations`
   (see the example file). Text can be copied from the `OUT.txt` files; drop footnote lines and bylines.
4. **Explain every sentence** in `<dir>/explain.json` (same folder as `lesson.json`; schema in
   `example/explain.example.json`). Cover every sentence that has a hard word or a complex structure;
   aim for no gaps. One entry per sentence:
   - `match`: unique substring inside the sentence (build fails if it is not unique).
   - `fr`: the whole sentence rewritten in simpler French, same meaning. Not a summary, not a fragment.
   - `vi`: Vietnamese explanation, 2-4 sentences, starting with `Giải thích :`. Say what the sentence
     means, what the key structure does (concession, cleft, participe, subjonctif…), and the nuance.
     Never a one-line gloss.
   - `terms`: every hard word or figurative phrase in the sentence, each `{"term": "…", "vi": "…"}`.
     Hard = a B2 reader may not know it, or it is used in a literary, figurative, technical or
     register-marked sense. `term` = the exact form in the text. `vi` = the dictionary sense
     (lemma if inflected, e.g. `occulter` = infinitif de `occulte`… use the real lemma) plus the
     meaning in this sentence, in Vietnamese. Example: `occulter` → `che khuất, làm lu mờ (ở đây: không thể che giấu sự trỗi dậy…)`.
     Never leave a hard word untranslated.
   Build step reports `with_help` vs `missing`; re-check any sentence with hard words that is missing.
   The older `annotations` list (structure/vocab notes) is no longer the main output.
5. **Build**: `python3 SKILL_DIR/build.py <dir>/lesson.json <dir>/index.html`.
   Fix any reported quote, then rebuild.
6. **Report** the path. Tell the learner: open in Chrome or Edge, click « Choisir le dossier… »,
   and select the folder containing `index.html`. The rewrite autosaves to `rewrite-<id>.txt`.

## Rules

- Excerpts for study only; keep the source URL. Do not reproduce more than the lesson needs.
- Be accurate. If a nuance is uncertain, say so in the note.
- Install: project-local only. Source = `/home/minh-ngu/Reading/.claude/skills/french-writing/`.
  Claude Code and OpenCode both read project `.claude/skills/`. No global copy, no symlinks outside the project.
  Edit only the source folder.
