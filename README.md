# Reading

French C1–C2 reading and rewriting lessons (Le Monde diplomatique articles, with annotations and a rewrite box).

## Layout

- `french-lessons/index.html` — main page listing all lessons. Add new lessons to the `LESSONS` array in this file.
- `french-lessons/<lesson-id>/index.html` — one lesson page (article, notes, rewrite box).
- `french-lessons/<lesson-id>/lesson.json` — lesson data.
- `Makefile` — deploy commands.

## Rewrites are saved in the browser

The rewrite box autosaves to `localStorage` under `draft:<lesson-id>`. Nothing is written to disk. The "Télécharger .txt" button downloads a copy.

- Drafts are per browser and per origin. A draft saved on `file://`, `localhost`, or `*.pages.dev` does not appear on the others.
- Clearing site data deletes drafts.

## Hosting on Cloudflare Pages

The site is static. Hosting uses Cloudflare Pages, project `french-lessons`, production branch `main`, served from `https://french-lessons.pages.dev`.

### One-time setup

```bash
npm install -g --prefix "$HOME/.local" wrangler   # no root needed; Makefile adds ~/.local/bin to PATH
make login      # opens browser, approve Cloudflare account
make create     # creates the Pages project
```

If global npm works without `--prefix` (e.g. via nvm), plain `npm install -g wrangler` is fine too.

### Deploy

```bash
make            # same as make deploy: uploads french-lessons/ to production
make check      # verify wrangler and french-lessons/index.html exist
make help       # list targets
```

Override the project or branch per call: `make deploy PROJECT=other-name BRANCH=main`.

The URL `https://<hash>.french-lessons.pages.dev` printed after each deploy is a per-deploy preview link. Use `https://french-lessons.pages.dev` for the live site.

### Notes

- **Everything in `french-lessons/` is public**, including `lesson.json` and `read-links.txt`. Lesson pages contain full Le Monde diplomatique text. Before publishing new material, check the copyright terms. To restrict access, use Cloudflare Access on the project.
- Deploys upload the working tree, not a git commit. Wrangler warns about uncommitted changes; that warning is harmless.
- To take the site down: `wrangler pages project delete french-lessons`.
