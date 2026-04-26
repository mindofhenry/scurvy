# MIN-49 Task Plan

## Goal
Wire `!download <magnet>` in bot.py to qBittorrent Web UI API, all blocking I/O in `asyncio.to_thread()`.

## Steps

- [x] Read CLAUDE.md and bot.py to understand existing structure
- [x] Check .env for required vars (QB_HOST, QB_USER, QB_PASS)
- [x] Check requirements.txt — qbittorrent-api already present
- [x] Create planning files
- [x] Create branch `min-49-download-command`
- [x] Update bot.py: add magnet validation, name/hash in reply, console logging
- [x] Commit changes to branch (f626131)
- [ ] Manual end-to-end test with Linux ISO magnet — Henry to run on Mini-PC
- [ ] Update findings.md and progress.md with test results
