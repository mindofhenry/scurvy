# [CLAUDE.md](http://CLAUDE.md) — Scurvy Discord Bot

This file is the project context for Claude Code working in `C:\Dev\scurvy`. Read it fully before doing anything else in any session.

---

## Project Summary
Scurvy is a Discord bot that lets users search for and download Linux ISOs (and similar legally-distributed torrents) via qBittorrent on a home Mini-PC, routed through PIA VPN. The bot lives on the Mini-PC, not the Linode.

- **Repo:** <https://github.com/mindofhenry/scurvy>
- **Main file:** `bot.py`
- **Deploy target:** Mini-PC (Windows, hostname `PLEX-MINI-PC`, user `Henry`)
- **Linear project:** <https://linear.app/mindofhenry/project/homelab-download-bot-d87b1909640f>

---

## Tech Stack

- **Language:** Python 3 (venv at `C:\Dev\scurvy\venv`)
- **Discord library:** [discord.py](http://discord.py) (async)
- **Torrent client:** qBittorrent Web UI on `localhost:8080`, listening port `55011` bound to `wgpia0`
- **Search source:** Prowlarr (native Windows install, web UI at `http://10.0.0.80:9696`, API at `/api/v1/search`)
- **Cloudflare bypass:** FlareSolverr running in Docker on Mini-PC at `http://localhost:8191`, wired into Prowlarr as an Indexer Proxy (tag: `cloudflare`). Used for indexers behind Cloudflare anti-bot (1337x, etc.).
- **VPN:** PIA WireGuard, adapter `wgpia0`, kill switch Always, port forwarding ON
- **Container runtime:** Docker is installed on the Mini-PC (and on the Linode). Either machine can host containers — choose based on what the service needs (e.g. FlareSolverr lives on Mini-PC because Prowlarr is local).
- **Secrets:** `.env` file (gitignored)

---

## User-Facing Command Surface

- `!search <query>` — public-facing search command
- `!download <magnet>` — internal/test only, never the user-facing path
- Never expose magnet links in user-facing flows

---

## Environment Variables (.env)

Current and planned keys:

- `DISCORD_TOKEN` — bot token
- `QB_HOST` — qBittorrent host (typically `http://localhost:8080`)
- `QB_USER` — qBittorrent Web UI username (TBD, ask Henry)
- `QB_PASS` — qBittorrent Web UI password (TBD, ask Henry)
- `PROWLARR_URL` — Prowlarr base URL (typically `http://10.0.0.80:9696`)
- `PROWLARR_API_KEY` — Prowlarr API key (Settings → General → Security)
- `STAGING_DIR` — path on external drive for completed downloads (TBD, ask Henry)
- `COMCAST_IP_PREFIX` — for MIN-52 VPN pre-flight check (proposed)
- `EXPECTED_VPN_COUNTRY` — alternate proposal for MIN-52 (proposed)

If a needed env var is missing, stop and ask Henry rather than guessing.

---

## Architectural Decisions (Locked)

These were debated and settled. Don't relitigate without explicit user request.

1. **Bot runs on Mini-PC, not Linode.** Linode Nanode is too small.
2. **VPN leak prevention is two layers, not three:** qBittorrent interface binding to `wgpia0` + PIA kill switch Always. A Windows Firewall outbound layer was tried and removed — it broke HTTPS trackers (`WSAEACCES 10013`).
3. **PIA: never use US Streaming Optimized servers.** They don't support port forwarding. Vancouver (Auto CA Vancouver) is the known-working server.
4. **All blocking I/O in async handlers must be wrapped in** `asyncio.to_thread()` to avoid blocking the Discord event loop. This is the core of MIN-49.

---

## Planning With Files

For any multi-step task (2+ distinct tasks), Claude Code must maintain three files at the repo root:

- `findings.md` — observations, surprising discoveries, things that changed your understanding mid-task
- `progress.md` — running log of what's been done, in order
- `task_plan.md` — the plan itself, with checkboxes; updated as steps complete or get reordered

**These files must be updated at the end of every step, not just at the end of the session.** If a step changes the plan, update `task_plan.md` immediately. If a discovery invalidates an assumption, write it in `findings.md` before moving on.

If these files don't exist at the start of a multi-step task, create them. If they exist from a previous session, read them first and continue from where they left off.

---

## Division of Labor

- **This file / Claude Code:** multi-step coding work, file edits, refactors, test runs.
- **Henry's chat with Claude (web/app):** specs, architecture decisions, single commands, troubleshooting diagnosis.

If you find yourself needing an architectural decision mid-task, stop and ask rather than improvising.

---

## House Rules

- **Brutal honesty, no echo-chambering, no overengineering.** Simplest fix that works. If a proposed solution is over-built, say so.
- **Always specify Mini-PC vs main PC vs Linode** in any instruction or commit message — never assume.
- **PowerShell over GUI** on Windows. `nano` on Linux. No screenshots-as-instructions.
- **Web-search current pricing** before recommending any paid hardware, software, or service.
- **Don't commit secrets.** `.env` is gitignored; keep it that way. If you add a new env var, document it in this file under Environment Variables.
- **Don't push to** `main` **without confirmation.** Branch, commit, and let Henry review before merging.

---

## Active Backlog (Linear)

- **MIN-49** — Wire `!download` command to qBittorrent API with `asyncio.to_thread()` wrap. Test end-to-end with a Linux ISO magnet. *In Progress.*
- **MIN-52** — Pre-flight VPN check before processing `!download`. Hits `https://api.ipify.org`, compares against expected VPN identity, refuses + reports if VPN is off. Open question: IP prefix (`COMCAST_IP_PREFIX`) vs country-based (`EXPECTED_VPN_COUNTRY`) — ask Henry before implementing.

---

## Open Questions (ask Henry before assuming)

- Staging folder path on Mini-PC external drive (for MIN-49 and future file-mover work).
- qBittorrent Web UI username/password (for `.env`).
- MIN-52 check style: IP prefix or country.
