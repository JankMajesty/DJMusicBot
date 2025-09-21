import os
import asyncio
import discord
from discord.ext import commands
from yt_dlp import YoutubeDL

# -------- Config --------
intents = discord.Intents.default()
intents.message_content = True  # needed for reading message commands
intents.voice_states = True  # needed for voice channel events

bot = commands.Bot(command_prefix="!", intents=intents)

YDL_OPTS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch",
    "extract_flat": False,
}
FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

ytdl = YoutubeDL(YDL_OPTS)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get("title")
        self.url = data.get("url")
        self.webpage_url = data.get("webpage_url")

    @classmethod
    async def create_source(cls, query, *, loop):
        def extract():
            return ytdl.extract_info(query, download=False)

        data = await loop.run_in_executor(None, extract)

        if "entries" in data:
            data = data["entries"][0]

        stream_url = data["url"]
        audio_source = discord.FFmpegPCMAudio(stream_url, **FFMPEG_OPTS)
        return cls(audio_source, data=data)

# -------- Helpers --------
async def ensure_voice(ctx):
    """Join the author's voice channel if not already connected."""
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        raise commands.CommandError("Join a voice channel first!")
    voice = ctx.voice_client
    if voice is None:
        await ctx.author.voice.channel.connect()
    elif voice.channel != ctx.author.voice.channel:
        await voice.move_to(ctx.author.voice.channel)

# -------- Commands --------
@bot.event
async def on_ready():
    print(f"🎵 Music Bot logged in as {bot.user} (id: {bot.user.id})")
    print(f"🎵 Use !help to see available commands")

@bot.command(name="join")
async def join(ctx):
    """Join your voice channel."""
    await ensure_voice(ctx)
    await ctx.send("🎵 Joined your voice channel ✅")

@bot.command(name="leave", aliases=["disconnect"])
async def leave(ctx):
    """Leave the voice channel."""
    if ctx.voice_client:
        await ctx.voice_client.disconnect(force=True)
        await ctx.send("👋 Disconnected from voice channel")
    else:
        await ctx.send("I'm not in a voice channel.")

@bot.command(name="play")
async def play(ctx, *, query: str):
    """Play from a YouTube URL or search term: !play lo-fi beats"""
    await ensure_voice(ctx)
    
    # Stop anything currently playing
    if ctx.voice_client.is_playing():
        ctx.voice_client.stop()

    msg = await ctx.send("🔍 Searching for audio...")
    
    try:
        source = await YTDLSource.create_source(query, loop=asyncio.get_event_loop())
        ctx.voice_client.play(source, after=lambda e: print(f"Player error: {e}") if e else None)
        await msg.edit(content=f"▶️ Now playing: **{source.title}**")
    except Exception as e:
        await msg.edit(content=f"❌ Couldn't play that: `{e}`")

@bot.command(name="pause")
async def pause(ctx):
    """Pause the current song."""
    v = ctx.voice_client
    if v and v.is_playing():
        v.pause()
        await ctx.send("⏸️ Paused.")
    else:
        await ctx.send("Nothing is playing.")

@bot.command(name="resume")
async def resume(ctx):
    """Resume the paused song."""
    v = ctx.voice_client
    if v and v.is_paused():
        v.resume()
        await ctx.send("▶️ Resumed.")
    else:
        await ctx.send("Nothing to resume.")

@bot.command(name="stop")
async def stop(ctx):
    """Stop playing."""
    v = ctx.voice_client
    if v and (v.is_playing() or v.is_paused()):
        v.stop()
        await ctx.send("⏹️ Stopped.")
    else:
        await ctx.send("Nothing to stop.")

@bot.command(name="ping")
async def ping(ctx):
    """Test if the bot is responding."""
    await ctx.send(f"🏓 Pong! Latency: {round(bot.latency * 1000)}ms")

# -------- Run --------
if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("Set DISCORD_TOKEN environment variable.")
    
    print("🎵 Starting DJ Music Bot...")
    print("🎵 Make sure to enable these intents in Discord Developer Portal:")
    print("   - Message Content Intent")
    print("   - Voice States Intent")
    print()
    
    bot.run(token)
