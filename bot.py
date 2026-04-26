import asyncio
import os
from urllib.parse import parse_qs, urlencode, urlparse

import aiohttp
import discord
import qbittorrentapi
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

AUTHORIZED_USERS = {
    255972836001316865,  # replace with your Discord user ID
}

NUMBER_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


def is_authorized(ctx):
    return ctx.author.id in AUTHORIZED_USERS


def _format_size(num_bytes):
    if num_bytes is None:
        return "?"
    try:
        size = float(num_bytes)
    except (TypeError, ValueError):
        return "?"
    if size < 0:
        return "?"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def _qb_add(url_or_magnet):
    qbt = qbittorrentapi.Client(
        host=os.getenv("QB_HOST"),
        username=os.getenv("QB_USER"),
        password=os.getenv("QB_PASS"),
    )
    qbt.auth_log_in()
    qbt.torrents_add(urls=url_or_magnet)
    qbt.auth_log_out()


@bot.event
async def on_ready():
    print(f"Scurvy is online as {bot.user}")


@bot.command()
async def ping(ctx):
    if not is_authorized(ctx):
        await ctx.send("You're not authorized to use this bot.")
        return
    await ctx.send("Pong!")


@bot.command()
async def download(ctx, magnet_link: str):
    if not is_authorized(ctx):
        await ctx.send("You're not authorized to use this bot.")
        return

    if not magnet_link.startswith("magnet:?"):
        await ctx.send("❌ Invalid link — must start with `magnet:?`.")
        return

    params = parse_qs(urlparse(magnet_link).query)
    display_name = params.get("dn", [None])[0]
    xt = params.get("xt", [""])[0]
    info_hash = xt[len("urn:btih:"):] if xt.lower().startswith("urn:btih:") else None
    label = display_name or info_hash or "(unknown)"

    try:
        await asyncio.to_thread(_qb_add, magnet_link)
        await ctx.send(f"✅ Torrent added: **{label}**")
    except Exception as e:
        print(f"[download] qBittorrent error: {e!r}")
        await ctx.send(f"❌ Failed to add torrent: {e}")


@bot.command()
async def search(ctx, *, query: str = ""):
    if not is_authorized(ctx):
        await ctx.send("You're not authorized to use this bot.")
        return

    query = query.strip()
    if not query:
        await ctx.send("Usage: `!search <query>` — e.g. `!search ubuntu 24.04`.")
        return

    prowlarr_url = os.getenv("PROWLARR_URL")
    prowlarr_api_key = os.getenv("PROWLARR_API_KEY")
    api_url = (
        f"{prowlarr_url.rstrip('/')}/api/v1/search?"
        + urlencode({"query": query, "apikey": prowlarr_api_key})
    )

    try:
        timeout = aiohttp.ClientTimeout(total=30)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(api_url) as resp:
                resp.raise_for_status()
                results = await resp.json()
    except Exception as e:
        print(f"[search] Prowlarr error: {e!r}")
        await ctx.send(f"❌ Search failed: {e}")
        return

    if not results:
        await ctx.send(f"No results found for `{query}`.")
        return

    results.sort(key=lambda r: r.get("seeders") or 0, reverse=True)
    top = results[:5]
    emojis = NUMBER_EMOJIS[:len(top)]

    embed = discord.Embed(title=f'Search results for "{query}"')
    for i, r in enumerate(top):
        title = r.get("title") or "(no title)"
        size = _format_size(r.get("size"))
        seeders = r.get("seeders", 0) or 0
        indexer = r.get("indexer") or "?"
        embed.add_field(
            name=f"{emojis[i]} {title}"[:256],
            value=f"{size} • {seeders} seeders • {indexer}"[:1024],
            inline=False,
        )
    embed.set_footer(text="React with a number to download. Expires in 60s.")
    msg = await ctx.send(embed=embed)

    for emoji in emojis:
        await msg.add_reaction(emoji)

    valid_emojis = set(emojis)

    def check(reaction, user):
        return (
            user.id == ctx.author.id
            and reaction.message.id == msg.id
            and str(reaction.emoji) in valid_emojis
        )

    try:
        reaction, _ = await bot.wait_for("reaction_add", timeout=60.0, check=check)
    except asyncio.TimeoutError:
        embed.set_footer(text="⏱️ Selection expired.")
        try:
            await msg.edit(embed=embed)
        except Exception as e:
            print(f"[search] failed to edit expired embed: {e!r}")
        return

    pick_index = emojis.index(str(reaction.emoji))
    chosen = top[pick_index]
    chosen_title = chosen.get("title") or "(no title)"
    download_target = chosen.get("magnetUrl") or chosen.get("downloadUrl")
    if not download_target:
        await ctx.send("❌ Selected result has no magnet or download URL.")
        return

    try:
        await asyncio.to_thread(_qb_add, download_target)
        await ctx.send(f"✅ Downloading: **{chosen_title}**")
    except Exception as e:
        print(f"[search] qBittorrent error: {e!r}")
        await ctx.send(f"❌ Failed to add torrent: {e}")


bot.run(os.getenv("DISCORD_TOKEN"))
