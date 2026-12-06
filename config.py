# =============================================================================
#  🦋 Ruhi x Music — Telegram Voice-Chat Music Bot
# -----------------------------------------------------------------------------
#  Author:       runak dev (@ezx.rohon)  &  rohon-x04
#  GitHub:       https://github.com/rohon-x04
#  Copyright:    © 2026 rohon-x04 & Runak. All rights reserved under the license.
#  License:      MIT
#
#  IMPORTANT:
#    • If you copy or fork this code into your own bot,
#      you MUST keep this header and give proper credit to the author.
#
#  Thank you for respecting open-source software!
# =============================================================================

import re
from os import getenv

from dotenv import load_dotenv
from pyrogram import filters

load_dotenv()

# Get this value from my.telegram.org/apps
API_ID = int(getenv("API_ID"))
API_HASH = getenv("API_HASH")

# Get your token from @BotFather on Telegram.
BOT_TOKEN = getenv("BOT_TOKEN")

# Get your mongo url from cloud.mongodb.com
MONGO_DB_URI = getenv("MONGO_DB_URI", None)

# Or use Firebase (Firestore) instead of MongoDB.
# FIREBASE_CREDENTIALS = service-account JSON text, a path to the .json file, or base64 of the JSON.
# DB_BACKEND = auto (Firebase if credentials are set, else MongoDB) | mongo | firebase
FIREBASE_CREDENTIALS = getenv("FIREBASE_CREDENTIALS", None)
FIREBASE_PROJECT_ID = getenv("FIREBASE_PROJECT_ID", None)
FIRESTORE_DATABASE = getenv("FIRESTORE_DATABASE", "(default)")
DB_BACKEND = (getenv("DB_BACKEND", "auto") or "auto").strip().lower()

DURATION_LIMIT_MIN = int(getenv("DURATION_LIMIT", 60000))

# Chat id of a group for logging bot's activities
LOG_GROUP_ID = int(getenv("LOG_GROUP_ID", None))

# Get this value from @MissRose_Bot on Telegram by /id
OWNER_ID = int(getenv("OWNER_ID", None))

## Fill these variables if you're deploying on heroku.
# Your heroku app name
HEROKU_APP_NAME = getenv("HEROKU_APP_NAME")
# Get it from http://dashboard.heroku.com/account
HEROKU_API_KEY = getenv("HEROKU_API_KEY")

API_URL = getenv("API_URL", 'https://api.nexgenbots.xyz') #youtube song url
VIDEO_API_URL = getenv("VIDEO_API_URL", 'https://api.video.nexgenbots.xyz')
API_KEY = getenv("API_KEY", None) # youtube song api key, generate free key or buy paid plan from panel.thequickearn.xyz

UPSTREAM_REPO = getenv(
    "UPSTREAM_REPO",
    "https://github.com/rohon-x04/ruhi_music",
)
UPSTREAM_BRANCH = getenv("UPSTREAM_BRANCH", "main")
GIT_TOKEN = getenv(
    "GIT_TOKEN", None
)  # Fill this variable if your upstream repository is private

SUPPORT_CHANNEL = getenv("SUPPORT_CHANNEL", "https://t.me/rohon_x04")
SUPPORT_GROUP = getenv("SUPPORT_GROUP", "https://t.me/rohon_x04")

# Set this to True if you want the assistant to automatically leave chats after an interval
AUTO_LEAVING_ASSISTANT = bool(getenv("AUTO_LEAVING_ASSISTANT", False))

# make your bots privacy from telegra.ph and put your url here 
PRIVACY_LINK = getenv("PRIVACY_LINK", "https://telegra.ph/Privacy-Policy-for-RuhiMusic")


# Get this credentials from https://developer.spotify.com/dashboard
SPOTIFY_CLIENT_ID = getenv("SPOTIFY_CLIENT_ID", None)
SPOTIFY_CLIENT_SECRET = getenv("SPOTIFY_CLIENT_SECRET", None)


# Maximum limit for fetching playlist's track from youtube, spotify, apple links.
PLAYLIST_FETCH_LIMIT = int(getenv("PLAYLIST_FETCH_LIMIT", 25))


# Telegram audio and video file size limit (in bytes)
TG_AUDIO_FILESIZE_LIMIT = int(getenv("TG_AUDIO_FILESIZE_LIMIT", 104857600))
TG_VIDEO_FILESIZE_LIMIT = int(getenv("TG_VIDEO_FILESIZE_LIMIT", 2145386496))
# Checkout https://www.gbmb.org/mb-to-bytes for converting mb to bytes


# Get your pyrogram v2 session from Replit
STRING1 = getenv("STRING_SESSION", None)
STRING2 = getenv("STRING_SESSION2", None)
STRING3 = getenv("STRING_SESSION3", None)
STRING4 = getenv("STRING_SESSION4", None)
STRING5 = getenv("STRING_SESSION5", None)


BANNED_USERS = filters.user()
adminlist = {}
lyrical = {}
votemode = {}
autoclean = []
confirmer = {}


# Default pictures (start, ping and Spotify playlist use the repo banner). Each one can be changed with its own env var.
_RAW = "https://raw.githubusercontent.com/rohon-x04/ruhi_music/main/assets/"
_BANNER = _RAW + "ruhi-x-music-banner.png"
BANNER_URL = _BANNER  # used as the fallback when another picture link is dead
START_IMG_URL = getenv("START_IMG_URL") or _BANNER
PING_IMG_URL = getenv("PING_IMG_URL") or _RAW + "ping.jpg"
PLAYLIST_IMG_URL = getenv("PLAYLIST_IMG_URL") or "https://envs.sh/W_z.jpg"
STATS_IMG_URL = getenv("STATS_IMG_URL") or "https://telegra.ph/file/4dd9e2c231eaf7c290404.jpg"
TELEGRAM_AUDIO_URL = getenv("TELEGRAM_AUDIO_URL") or "https://graph.org//file/2f7debf856695e0ef0607.png"
TELEGRAM_VIDEO_URL = getenv("TELEGRAM_VIDEO_URL") or "https://graph.org//file/2f7debf856695e0ef0607.png"
STREAM_IMG_URL = getenv("STREAM_IMG_URL") or "https://te.legra.ph/file/bd995b032b6bd263e2cc9.jpg"
SOUNCLOUD_IMG_URL = getenv("SOUNCLOUD_IMG_URL") or "https://te.legra.ph/file/bb0ff85f2dd44070ea519.jpg"
YOUTUBE_IMG_URL = getenv("YOUTUBE_IMG_URL") or "https://graph.org//file/2f7debf856695e0ef0607.png"
SPOTIFY_ARTIST_IMG_URL = getenv("SPOTIFY_ARTIST_IMG_URL") or "https://te.legra.ph/file/37d163a2f75e0d3b403d6.jpg"
SPOTIFY_ALBUM_IMG_URL = getenv("SPOTIFY_ALBUM_IMG_URL") or "https://te.legra.ph/file/b35fd1dfca73b950b1b05.jpg"
SPOTIFY_PLAYLIST_IMG_URL = getenv("SPOTIFY_PLAYLIST_IMG_URL") or _RAW + "playlist.jpg"


def time_to_seconds(time):
    stringt = str(time)
    return sum(int(x) * 60**i for i, x in enumerate(reversed(stringt.split(":"))))


DURATION_LIMIT = int(time_to_seconds(f"{DURATION_LIMIT_MIN}:00"))


if SUPPORT_CHANNEL:
    if not re.match("(?:http|https)://", SUPPORT_CHANNEL):
        raise SystemExit(
            "[ERROR] - Your SUPPORT_CHANNEL url is wrong. Please ensure that it starts with https://"
        )

if SUPPORT_GROUP:
    if not re.match("(?:http|https)://", SUPPORT_GROUP):
        raise SystemExit(
            "[ERROR] - Your SUPPORT_GROUP url is wrong. Please ensure that it starts with https://"
        )

# ───────────── Ruhi x Music additions ─────────────
# Source repo shown by /repo and the Source button.
REPO_LINK = getenv("REPO_LINK", "https://github.com/rohon-x04/ruhi_music")

# Group/channel (id or @username) where "new cloned bot" notices are sent.
# Falls back to LOG_GROUP_ID when empty.
CLONE_LOGGER = int(getenv("CLONE_LOGGER") or LOG_GROUP_ID)

# Force-subscribe: users must join this channel (username without @, or chat id)
# before using the bot in private. Leave empty to disable.
MUST_JOIN = getenv("MUST_JOIN", "")

# /ai /ask /gpt command. Any OpenAI-compatible chat-completions endpoint works
# (default: together.xyz). Leave AI_API_KEY empty to disable the command.
AI_API_KEY = getenv("AI_API_KEY", "")
AI_API_URL = getenv("AI_API_URL", "https://api.together.xyz/v1/chat/completions")
AI_MODEL = getenv("AI_MODEL", "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo")


# Chat ids (comma separated) the assistant must never auto-leave, e.g. your support group.
AUTO_LEAVE_EXEMPT = [
    int(x) for x in (getenv("AUTO_LEAVE_EXEMPT") or "").replace(" ", "").split(",")
    if x.lstrip("-").isdigit()
]


def tg_name(link: str) -> str:
    """https://t.me/abc -> abc  (also works for @abc and invite links like +xyz)."""
    link = (link or "").strip()
    if "t.me/" in link:
        link = link.split("t.me/", 1)[1]
    return link.lstrip("@").strip("/")


# Random start pictures used by cloned bots.
# Override with STREAMI_PICS="https://a.jpg,https://b.jpg" (comma separated image links).
_DEFAULT_PICS = [
    "https://raw.githubusercontent.com/rohon-x04/ruhi_music/main/assets/ruhi-x-music-banner.png",
]
STREAMI_PICS = [
    x.strip() for x in (getenv("STREAMI_PICS") or "").split(",") if x.strip().startswith("http")
] or _DEFAULT_PICS
HELP_IMG_URL = getenv("HELP_IMG_URL", START_IMG_URL)
