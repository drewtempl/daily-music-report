#!/home/pi/spotify-playlist-bot/venv/bin/python3
import pylast
import os
from datetime import datetime
import requests
from pathlib import Path

# Load .env
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value.strip('"').strip("'")

# Config
API_KEY = os.getenv("LASTFM_API_KEY")
USERNAME = os.getenv("LASTFM_USERNAME")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Get yesterday's scrobbles
network = pylast.LastFMNetwork(api_key=API_KEY)
user = network.get_user(USERNAME)

# Get recent tracks (last 24 hours)
tracks = user.get_recent_tracks(limit=200)
yesterday_tracks = []

for track in tracks:
    if track.timestamp:
        track_date = datetime.fromtimestamp(int(track.timestamp))
        if (datetime.now() - track_date).days == 0:  # Today
            yesterday_tracks.append(track.track)

# Count plays
from collections import Counter
track_counts = Counter([f"{t.artist} - {t.title}" for t in yesterday_tracks])
total = len(yesterday_tracks)
top_5 = track_counts.most_common(5)

# Format message
message = f"""
*🎵 Music Report - {datetime.now().strftime('%b %d')}*

Total tracks: {total}

*Top 5:*
"""

for i, (track, count) in enumerate(top_5, 1):
    message += f"{i}. {track} ({count}x)\n"

# Send to Telegram
url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
requests.post(url, json={'chat_id': TELEGRAM_CHAT_ID, 'text': message, 'parse_mode': 'Markdown'})
print("✓ Sent")
