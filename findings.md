# MIN-49 Findings

## 2026-04-26

- bot.py already imports `qbittorrentapi` and uses `asyncio.to_thread()` — partial implementation was already in place.
- `qbittorrent-api==2025.11.1` already in requirements.txt and installed.
- `QB_HOST`, `QB_USER`, `QB_PASS` already in .env with real values (`QB_HOST=http://10.0.0.80:8080`, not localhost — bot appears to connect to qBittorrent over LAN).
- .gitignore already has `.env` — secrets are safe.
- Three gaps vs spec: (1) no magnet:? validation, (2) confirmation reply is generic "Download added to queue" without name/hash, (3) exceptions only sent to Discord, not logged to console.
