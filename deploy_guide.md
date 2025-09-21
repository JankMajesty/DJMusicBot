# 🚀 Cloud Deployment Guide

## Quick Deploy to Railway (Recommended)

### 1. Prepare Your Repository
```bash
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### 2. Deploy to Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your DJMusicBot repository
5. Add environment variable: `DISCORD_TOKEN` = your_bot_token

### 3. Configure Build Settings
Railway should auto-detect Python and use:
- Build Command: `pip install -r requirements.txt`
- Start Command: `python bot.py`

## Deploy to Render

### 1. Create render.yaml
```yaml
services:
  - type: worker
    name: djmusicbot
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python bot.py
    envVars:
      - key: DISCORD_TOKEN
        sync: false
```

### 2. Deploy Steps
1. Go to [render.com](https://render.com)
2. Connect GitHub repository
3. Create new "Background Worker"
4. Set environment variable: `DISCORD_TOKEN`

## Deploy to Heroku

### 1. Install Heroku CLI
```bash
brew install heroku/brew/heroku  # macOS
```

### 2. Deploy Commands
```bash
heroku create your-bot-name
heroku config:set DISCORD_TOKEN=your_token_here
git push heroku main
heroku ps:scale worker=1
```

## Security Checklist

### Before Deploying:
- [ ] Bot token is in environment variables, not code
- [ ] .env files are in .gitignore
- [ ] Repository is private or tokens are secure
- [ ] Bot has minimal required permissions
- [ ] Error handling is implemented

### After Deploying:
- [ ] Monitor logs for errors
- [ ] Test all commands work
- [ ] Set up monitoring/alerts
- [ ] Document deployment process

## Monitoring Commands

### Railway
```bash
# View logs
railway logs

# Connect to service
railway shell
```

### Heroku
```bash
# View logs
heroku logs --tail

# Scale worker
heroku ps:scale worker=1
```

## Cost Estimates

| Platform | Free Tier | Paid Tier |
|----------|-----------|-----------|
| Railway | 500 hours/month | $5+/month |
| Render | 750 hours/month | $7+/month |
| Heroku | Limited | $7+/month |
| DigitalOcean | None | $5+/month |

## Troubleshooting

### Common Issues:
1. **Bot offline**: Check environment variables
2. **Audio not working**: Ensure FFmpeg is installed on platform
3. **Permissions error**: Verify Discord bot permissions
4. **Memory issues**: Upgrade to paid tier

### Debug Commands:
```bash
# Check if FFmpeg is available
ffmpeg -version

# Test bot locally
python bot.py

# Check environment variables
echo $DISCORD_TOKEN
```
