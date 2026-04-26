# MIN-53 Task Plan

## Goal
Implement public-facing `!search <query>` command in bot.py. Queries Prowlarr, posts top 5 results in a Discord embed, lets user pick via 1️⃣–5️⃣ reactions, sends pick to qBittorrent through the same plumbing as `!download`.

## Steps

- [x] Read CLAUDE.md, bot.py, existing !download implementation
- [x] Confirm PROWLARR_URL and PROWLARR_API_KEY in .env
- [x] Confirm aiohttp present in requirements.txt (already 3.13.5)
- [x] Look up Linear issue number → MIN-53
- [x] Branch min-53-search-command off min-49-download-command (main has only README)
- [x] Restore Prowlarr/FlareSolverr CLAUDE.md additions onto new branch
- [x] Reset planning files for MIN-53
- [x] Extract qBittorrent submit logic into shared helper `_qb_add()` used by both `!download` and `!search`
- [x] Add Prowlarr query helper using aiohttp (async, no blocking)
- [x] Add size formatter (bytes → "1.42 GB")
- [x] Implement `!search` command: validate, query Prowlarr, sort by seeders, top 5, embed + emoji reactions, wait_for reaction (60s timeout), submit to qBittorrent, confirm in chat
- [x] Syntax-check bot.py with venv Python
- [x] Commit to min-53 branch (37505e3)
- [ ] Hand off to Henry for live end-to-end test on Mini-PC (`!search ubuntu` → pick 1️⃣ → confirm qBittorrent shows it bound to wgpia0)
- [ ] Update findings.md/progress.md with test results

## Notes
- !download stays as internal/test command (per CLAUDE.md)
- magnetUrl preferred over downloadUrl from Prowlarr response
- Do not commit .env. Do not push to main without confirmation.
