# Configuration file for DJ Music Bot

# Bot Configuration
BOT_PREFIX = "!"  # Command prefix
DEFAULT_VOLUME = 0.5  # Default volume (0.0 to 1.0)
AUTO_DISCONNECT_DELAY = 60  # Seconds to wait before auto-disconnecting when alone

# YouTube Download Options
YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch",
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

# FFmpeg Options
FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

# Discord Intents
INTENTS = {
    "message_content": True,  # Needed for reading message commands
    "voice_states": True,     # Needed for voice channel events
}

