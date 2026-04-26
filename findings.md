# MIN-53 Findings

## 2026-04-26

- `main` branch has only README.md (commit f142a9a) — bot.py, requirements.txt, CLAUDE.md all live on the in-flight `min-49-download-command` branch. Branched MIN-53 off `min-49-download-command` since `!search` reuses qBittorrent plumbing from `!download`. When MIN-49 merges to main, MIN-53 will rebase/merge after.
- `aiohttp==3.13.5` already in requirements.txt (presumably from prior project) — no install needed.
- `.env` already has `PROWLARR_URL=http://10.0.0.80:9696` and `PROWLARR_API_KEY` — no missing vars.
- CLAUDE.md update in working tree (Prowlarr base URL, FlareSolverr context, Docker note, env var docs) was uncommitted on min-49; carried onto min-53 since it documents the Prowlarr stack this command depends on.
- Existing !download in bot.py already uses `qbittorrentapi.Client` with `asyncio.to_thread()` — extract into shared helper `_qb_add(url_or_magnet)` rather than duplicate.

## Prior MIN-49 findings (preserved for context)

- bot.py already imports `qbittorrentapi` and uses `asyncio.to_thread()` — partial implementation was already in place.
- `qbittorrent-api==2025.11.1` already in requirements.txt and installed.
- `QB_HOST`, `QB_USER`, `QB_PASS` already in .env with real values (`QB_HOST=http://10.0.0.80:8080`, not localhost — bot connects to qBittorrent over LAN).
- .gitignore already has `.env` — secrets are safe.
