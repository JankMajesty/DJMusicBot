import os
import asyncio
import discord
from discord.ext import commands
from yt_dlp import YoutubeDL
from collections import deque
import time

# -------- Config --------
intents = discord.Intents.default()
intents.message_content = True  # needed for reading message commands
intents.voice_states = True  # needed for voice channel events
# Note: These intents may need to be enabled in Discord Developer Portal
bot = commands.Bot(command_prefix="!", intents=intents)

YDL_OPTS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch",  # allows searching when a URL isn't provided
    "extract_flat": False,
    "no_warnings": True,
    "extractaudio": True,
    "audioformat": "mp3",
    "outtmpl": "%(extractor)s-%(id)s-%(title)s.%(ext)s",
    "restrictfilenames": True,
    "nocheckcertificate": True,
    "ignoreerrors": False,
    "logtostderr": False,
    "geo_bypass": True,
}
FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

ytdl = YoutubeDL(YDL_OPTS)

# Global queue for each guild
music_queues = {}

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get("title")
        self.url = data.get("url")
        self.webpage_url = data.get("webpage_url")
        self.duration = data.get("duration", 0)
        self.thumbnail = data.get("thumbnail")

    @classmethod
    async def create_source(cls, query, *, loop):
        def extract():
            # yt-dlp is blocking; run in executor
            return ytdl.extract_info(query, download=False)

        data = await loop.run_in_executor(None, extract)

        # If search results (ytsearchN), pick the first entry
        if "entries" in data:
            data = data["entries"][0]

        # Direct streamable URL for FFmpeg
        stream_url = data["url"]

        audio_source = discord.FFmpegPCMAudio(stream_url, **FFMPEG_OPTS)
        return cls(audio_source, data=data)

class MusicPlayer:
    def __init__(self, ctx):
        self.ctx = ctx
        self.queue = deque()
        self.current_song = None
        self.volume = 0.5
        self.loop = False
        
    def add_to_queue(self, song):
        self.queue.append(song)
        
    def get_next_song(self):
        if self.loop and self.current_song:
            return self.current_song
        if self.queue:
            self.current_song = self.queue.popleft()
            return self.current_song
        return None
        
    def clear_queue(self):
        self.queue.clear()
        self.current_song = None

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

def get_player(ctx):
    """Get or create a music player for the guild."""
    guild_id = ctx.guild.id
    if guild_id not in music_queues:
        music_queues[guild_id] = MusicPlayer(ctx)
    return music_queues[guild_id]

async def play_next(ctx):
    """Play the next song in the queue."""
    player = get_player(ctx)
    voice_client = ctx.voice_client
    
    if not voice_client or voice_client.is_playing():
        return
        
    next_song = player.get_next_song()
    if next_song:
        try:
            source = await YTDLSource.create_source(next_song, loop=asyncio.get_event_loop())
            source.volume = player.volume
            voice_client.play(source, after=lambda e: asyncio.run_coroutine_threadsafe(play_next(ctx), bot.loop) if e is None else print(f"Player error: {e}"))
            await ctx.send(f"▶️ Now playing: **{source.title}**")
        except Exception as e:
            await ctx.send(f"Error playing song: {e}")
            await play_next(ctx)  # Try next song
    else:
        await ctx.send("🎵 Queue finished!")

def format_time(seconds):
    """Format seconds into MM:SS format."""
    if seconds is None:
        return "Unknown"
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes:02d}:{seconds:02d}"

# -------- Commands --------
@bot.event
async def on_ready():
    print(f"🎵 Music Bot logged in as {bot.user} (id: {bot.user.id})")
    print(f"🎵 Use !help to see available commands")

@bot.event
async def on_voice_state_update(member, before, after):
    """Handle voice channel events."""
    if member.bot:
        return
        
    # If bot is alone in voice channel, disconnect after 60 seconds
    if before.channel and before.channel.guild.voice_client:
        voice_client = before.channel.guild.voice_client
        if voice_client.channel == before.channel:
            members = [m for m in before.channel.members if not m.bot]
            if len(members) == 0:
                await asyncio.sleep(60)
                if voice_client.channel and len([m for m in voice_client.channel.members if not m.bot]) == 0:
                    await voice_client.disconnect()
                    guild_id = before.channel.guild.id
                    if guild_id in music_queues:
                        del music_queues[guild_id]

@bot.command(name="join")
async def join(ctx):
    """Join your voice channel."""
    await ensure_voice(ctx)
    await ctx.send("🎵 Joined your voice channel ✅")

@bot.command(name="leave", aliases=["disconnect"])
async def leave(ctx):
    """Leave the voice channel."""
    if ctx.voice_client:
        # Clear queue for this guild
        guild_id = ctx.guild.id
        if guild_id in music_queues:
            del music_queues[guild_id]
        
        await ctx.voice_client.disconnect(force=True)
        await ctx.send("👋 Disconnected from voice channel")
    else:
        await ctx.send("I'm not in a voice channel.")

@bot.command(name="play")
async def play(ctx, *, query: str):
    """Play from a YouTube URL or search term: !play lo-fi beats"""
    await ensure_voice(ctx)
    player = get_player(ctx)
    
    msg = await ctx.send("🔍 Searching for audio...")
    
    try:
        source = await YTDLSource.create_source(query, loop=asyncio.get_event_loop())
        source.volume = player.volume
        
        # If something is already playing, add to queue
        if ctx.voice_client.is_playing():
            player.add_to_queue(query)
            await msg.edit(content=f"📝 Added to queue: **{source.title}**")
        else:
            # Play immediately
            ctx.voice_client.play(source, after=lambda e: asyncio.run_coroutine_threadsafe(play_next(ctx), bot.loop) if e is None else print(f"Player error: {e}"))
            player.current_song = query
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
    """Stop playing and clear the queue."""
    v = ctx.voice_client
    if v and (v.is_playing() or v.is_paused()):
        v.stop()
        # Clear queue
        player = get_player(ctx)
        player.clear_queue()
        await ctx.send("⏹️ Stopped and cleared queue.")
    else:
        await ctx.send("Nothing to stop.")

@bot.command(name="skip")
async def skip(ctx):
    """Skip the current song."""
    v = ctx.voice_client
    if v and v.is_playing():
        v.stop()
        await ctx.send("⏭️ Skipped current song.")
    else:
        await ctx.send("Nothing is playing.")

@bot.command(name="queue")
async def queue(ctx):
    """Show the current music queue."""
    player = get_player(ctx)
    
    if not player.current_song and len(player.queue) == 0:
        await ctx.send("🎵 Queue is empty!")
        return
    
    embed = discord.Embed(title="🎵 Music Queue", color=0x00ff00)
    
    if player.current_song:
        embed.add_field(name="🎶 Now Playing", value=player.current_song, inline=False)
    
    if len(player.queue) > 0:
        queue_text = ""
        for i, song in enumerate(player.queue, 1):
            queue_text += f"{i}. {song}\n"
        embed.add_field(name="📋 Up Next", value=queue_text, inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name="clear")
async def clear(ctx):
    """Clear the music queue."""
    player = get_player(ctx)
    player.clear_queue()
    await ctx.send("🗑️ Queue cleared!")

@bot.command(name="volume", aliases=["vol"])
async def volume(ctx, volume: int):
    """Set the volume (0-100)."""
    if not 0 <= volume <= 100:
        await ctx.send("Volume must be between 0 and 100!")
        return
    
    player = get_player(ctx)
    player.volume = volume / 100.0
    
    if ctx.voice_client and ctx.voice_client.source:
        ctx.voice_client.source.volume = player.volume
    
    await ctx.send(f"🔊 Volume set to {volume}%")

@bot.command(name="loop")
async def loop_toggle(ctx):
    """Toggle loop mode for the current song."""
    player = get_player(ctx)
    player.loop = not player.loop
    
    status = "enabled" if player.loop else "disabled"
    await ctx.send(f"🔁 Loop mode {status}")

@bot.command(name="nowplaying", aliases=["np"])
async def now_playing(ctx):
    """Show information about the currently playing song."""
    if not ctx.voice_client or not ctx.voice_client.is_playing():
        await ctx.send("Nothing is currently playing!")
        return
    
    player = get_player(ctx)
    if player.current_song:
        await ctx.send(f"🎵 Currently playing: **{player.current_song}**")

# -------- Export bot for main.py --------
# Bot is now started from main.py
