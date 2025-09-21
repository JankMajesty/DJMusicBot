# 🎵 DJ Music Bot

A feature-rich Discord music bot that can play audio from YouTube videos with queue management, volume control, and more!

## ✨ Features

- 🎵 Play music from YouTube URLs or search terms
- 📋 Queue management system
- 🔊 Volume control (0-100%)
- ⏸️ Pause/Resume functionality
- ⏭️ Skip songs
- 🔁 Loop mode for single songs
- 🎶 Now playing information
- 🗑️ Clear queue
- 🤖 Auto-disconnect when alone in voice channel

## 🚀 Setup Instructions

### Prerequisites

1. **Python 3.8+** installed on your system
2. **FFmpeg** installed and accessible in your PATH
3. **Discord Bot Token** from the Discord Developer Portal

### Installation

1. **Clone or download this repository**
   ```bash
   cd DJMusicBot
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install FFmpeg**
   - **macOS**: `brew install ffmpeg`
   - **Ubuntu/Debian**: `sudo apt install ffmpeg`
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

5. **Set up your Discord Bot**
   - Go to [Discord Developer Portal](https://discord.com/developers/applications)
   - Create a new application
   - Go to the "Bot" section
   - Create a bot and copy the token
   - Enable the following intents:
     - Message Content Intent
     - Voice States Intent

6. **Set environment variable**
   ```bash
   export DISCORD_TOKEN="your_bot_token_here"
   ```
   
   Or create a `.env` file:
   ```
   DISCORD_TOKEN=your_bot_token_here
   ```

7. **Invite bot to your server**
   - Use this URL (replace YOUR_BOT_ID):
   ```
   https://discord.com/api/oauth2/authorize?client_id=YOUR_BOT_ID&permissions=3148800&scope=bot
   ```

### Running the Bot

```bash
python bot.py
```

## 🎮 Commands

| Command | Description | Example |
|---------|-------------|---------|
| `!join` | Join your voice channel | `!join` |
| `!leave` | Leave the voice channel | `!leave` |
| `!play <query>` | Play music from YouTube | `!play lo-fi beats` |
| `!pause` | Pause current song | `!pause` |
| `!resume` | Resume paused song | `!resume` |
| `!stop` | Stop and clear queue | `!stop` |
| `!skip` | Skip current song | `!skip` |
| `!queue` | Show music queue | `!queue` |
| `!clear` | Clear the queue | `!clear` |
| `!volume <0-100>` | Set volume | `!volume 75` |
| `!loop` | Toggle loop mode | `!loop` |
| `!nowplaying` | Show current song | `!nowplaying` |

## 🔧 Configuration

The bot uses several configuration options:

- **Command Prefix**: `!` (can be changed in `bot.py`)
- **Default Volume**: 50%
- **Auto-disconnect**: 60 seconds after being alone
- **Audio Format**: MP3 (best quality available)

## 🐛 Troubleshooting

### Common Issues

1. **"FFmpeg not found"**
   - Ensure FFmpeg is installed and in your PATH
   - Test with: `ffmpeg -version`

2. **"Cannot connect to voice channel"**
   - Check bot permissions in Discord
   - Ensure bot has "Connect" and "Speak" permissions

3. **"Audio not playing"**
   - Check if the YouTube video is available
   - Verify bot has proper permissions
   - Check console for error messages

4. **"Bot not responding to commands"**
   - Verify bot is online
   - Check command prefix (default: `!`)
   - Ensure bot has "Send Messages" permission

### Debug Mode

To see more detailed error messages, you can modify the bot code to enable debug logging.

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the bot!

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section above
2. Review the console output for error messages
3. Ensure all dependencies are properly installed
4. Verify your Discord bot token and permissions

---

**Happy listening! 🎧**

