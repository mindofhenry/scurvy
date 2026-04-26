import asyncio
import os
from urllib.parse import parse_qs, urlparse
import discord
import qbittorrentapi
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

AUTHORIZED_USERS = {
    255972836001316865,  # replace with your Discord user ID
}

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


def is_authorized(ctx):
    return ctx.author.id in AUTHORIZED_USERS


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

    def _add_torrent():
        qbt = qbittorrentapi.Client(
            host=os.getenv("QB_HOST"),
            username=os.getenv("QB_USER"),
            password=os.getenv("QB_PASS"),
        )
        qbt.auth_log_in()
        qbt.torrents_add(urls=magnet_link)
        qbt.auth_log_out()

    try:
        await asyncio.to_thread(_add_torrent)
        await ctx.send(f"✅ Torrent added: **{label}**")
    except Exception as e:
        print(f"[download] qBittorrent error: {e!r}")
        await ctx.send(f"❌ Failed to add torrent: {e}")


bot.run(os.getenv("DISCORD_TOKEN"))
