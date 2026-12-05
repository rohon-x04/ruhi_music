<p align="center">
  <img src="assets/ruhi-x-music-banner.png" alt="Ruhi x Music" width="100%">
</p>

<h1 align="center">🦋 Ruhi x Music</h1>

<p align="center">
  A fast, feature-rich <b>Telegram voice-chat music bot</b> built with Pyrogram and PyTgCalls,<br>
  with <b>cloneable bots</b>, autoplay, multiple download sources and full group admin tools.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11-ff69b4?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Pyrogram" src="https://img.shields.io/badge/pyrogram-kurigram-ff69b4?style=for-the-badge">
  <img alt="Database" src="https://img.shields.io/badge/database-MongoDB%20%7C%20Firebase-ff69b4?style=for-the-badge&logo=mongodb&logoColor=white">
  <img alt="Deploy" src="https://img.shields.io/badge/deploy-Docker%20%7C%20Heroku%20%7C%20Railway%20%7C%20Render-ff69b4?style=for-the-badge">
</p>

<p align="center">
  Copyright © 2026 <a href="https://github.com/rohon-x04"><b>rohon-x04</b></a> &amp; <b>Runak</b> (@ezx.rohon)
</p>

<p align="center">
  <a href="#-highlights">Features</a> •
  <a href="#-quick-start">Quick start</a> •
  <a href="#️-database">Database</a> •
  <a href="#-download-sources">Sources</a> •
  <a href="#-clone-system">Clones</a> •
  <a href="#-commands">Commands</a> •
  <a href="#️-configuration">Config</a> •
  <a href="#-troubleshooting">Help</a>
</p>

---

## ✨ Highlights

| | |
|---|---|
| 🎵 **Playback** | Audio and video streaming in voice chats, live streams, channel play, force-play, seek, speed, loop, shuffle, skip, pause, resume |
| 🤖 **Clone system** | Anyone can run **their own bot** from yours with `/clone <bot token>` (own start, help, play, queue, settings, stats, broadcast) |
| 🔁 **Autoplay & queue** | `/autoplay`, `/queue` with a player panel, auto-end and auto-leave of idle voice chats |
| 📥 **5 download sources** | Cache → [api.riteshyt.in](https://api.riteshyt.in) → optional API → YouTube **Innertube** → `yt-dlp` → [RUNAK Music API](https://runakmusic.vercel.app/runakapi), in an order you control; works with zero keys |
| 🗄️ **Two databases** | **MongoDB** or **Firebase (Firestore)**, picked automatically from your env |
| 🛡️ **Admin tools** | Authorised users, block/blacklist chats and users, global ban, maintenance mode, join-request handling, VC logger |
| 📣 **Broadcast** | `/broadcast` for the main bot and `/broadcastclones` to reach every chat served by every cloned bot |
| 🔐 **Force-join** | Optional `MUST_JOIN` channel gate for private chats |
| 🧠 **AI** | `/ai` works with any OpenAI-compatible endpoint (off until you set a key) |
| 🌍 **Languages** | English, Hindi, Arabic, Punjabi (`/lang`) |
| 👥 **Multi-assistant** | Up to 5 assistant accounts (`STRING_SESSION` … `STRING_SESSION5`) |

---

## 🚀 Quick start

> **Push this code to your own repo first.** On every start the bot runs `git pull` from `UPSTREAM_REPO`
> (default `https://github.com/rohon-x04/ruhi_music`). Point it at your fork if you have one.

**1. Get the required values**

| Variable | Where to get it |
|---|---|
| `API_ID`, `API_HASH` | <https://my.telegram.org> |
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) |
| `STRING_SESSION` | a Pyrogram v2 session string of an **assistant account** |
| `MONGO_DB_URI` **or** `FIREBASE_CREDENTIALS` | a free MongoDB Atlas cluster, **or** a Firebase service account (see [Database](#-database)) |
| `LOG_GROUP_ID` | a private group (id starts with `-100`); add the bot there as admin |
| `OWNER_ID` | your Telegram user id |

**2. Configure.** Copy `sample.env` to `.env` and fill it in.

**3. Run** with any of these (the bot checks its log group and assistant on start; see [Troubleshooting](#-troubleshooting) if it exits):

```bash
# VPS / local
sudo apt install ffmpeg git
pip install -r requirements.txt
bash start
```

```bash
# Docker
docker build -t ruhi-x-music .
docker run --env-file .env ruhi-x-music
```

Heroku (`heroku.yml`, `app.json`), Railway (`railway.json`) and Render (`render.yaml`) files are included.
On hosts that require an open port (Render *Web Service*, Koyeb) the bot automatically serves a small health page on `$PORT`; a Render *Background Worker* needs nothing extra.
Python **3.11** is recommended (`runtime.txt`).

---

## 🗄️ Database

Pick **one**:

| Backend | Set |
|---|---|
| MongoDB | `MONGO_DB_URI` |
| Firebase (Firestore) | `FIREBASE_CREDENTIALS` (+ optional `FIREBASE_PROJECT_ID`, `FIRESTORE_DATABASE`) |

`DB_BACKEND=auto` (default) uses Firebase when `FIREBASE_CREDENTIALS` is set, otherwise MongoDB; force one with `mongo` or `firebase`.

**Firebase setup:** Firebase console → create a project → *Build → Firestore Database* → create it (production mode) → *Project settings → Service accounts → Generate new private key*.
Paste the JSON as `FIREBASE_CREDENTIALS` (single line), give a file path, or use base64 of the file (`base64 -w0 key.json`).

> Firestore is slower than MongoDB for large broadcasts and has free-tier daily read/write quotas. Data is not migrated between backends.

---

## 📥 Download sources

```mermaid
flowchart LR
    A[Play request] --> B{Cache channel}
    B -- hit --> Z[Stream]
    B -- miss --> C[ritesh]
    C -- fail --> D[shruti]
    D -- fail --> E[innertube]
    E -- fail --> F[yt-dlp]
    F -- fail --> G[runak]
    C & D & E & F & G -- ok --> Z
```

After checking the cache channel, the bot tries each source listed in `DOWNLOAD_SOURCES`
(default `ritesh,shruti,innertube,ytdlp,runak`) until one works. A source without a key is skipped,
and `yt-dlp` needs no key, so the bot works out of the box.

| Source | Key | What it does |
|---|---|---|
| `ritesh` | `RITESH_API_KEY` | [api.riteshyt.in](https://api.riteshyt.in): exact YouTube **audio and video** by video id |
| `shruti` | `SHRUTI_API_KEY` | optional third-party API (no key is bundled) |
| `innertube` | none | YouTube's own Innertube (`youtubei`) API: asks YouTube directly for a stream URL (best audio, or 720p/360p progressive video). No key. Skipped automatically for age-restricted or sign-in-only videos |
| `ytdlp` | none | built-in fallback. Put a `cookies/*.txt` file in `cookies/` if YouTube asks for sign-in |
| `runak` | `RUNAK_API_KEY` | [RUNAK Music API](https://runakmusic.vercel.app/runakapi): **audio only**. Searches Audius and Jamendo using the YouTube title and only accepts a **full-length track with a close title match** (never a 30-second preview). Songs not on those catalogues fall through |

Example: `DOWNLOAD_SOURCES=ritesh,ytdlp` uses only those two.

---

## 🤖 Clone system

1. A user sends `/clone <bot token>` (token from [@BotFather](https://t.me/BotFather)) to your bot.
2. The bot starts that token as a full music bot and restarts it automatically after every reboot.
3. The clone owner manages it with `/setchannel`, `/setsupport`, `/botinfo`, `/logger` and their own `/broadcast`.
4. `/mybot` lists your clones, `/rmbot` removes one, `/cloned` (sudo) shows totals.

New clones are announced in `CLONE_LOGGER` (defaults to `LOG_GROUP_ID`).
> Cloned bots' tokens are stored in your database. Keep the database private.

---

## 📜 Commands

<details>
<summary><b>🎶 Play</b></summary>

| Command | Use |
|---|---|
| `/play`, `/vplay` | play audio / video in the voice chat |
| `/cplay`, `/cvplay` | play in a linked channel |
| `/playforce`, `/vplayforce` (+ `c` variants) | play now, skipping the current track |
| `/channelplay` | link a channel for channel play |
| `/playmode`, `/mode` | change play mode |
| `/autoplay`, `/setcache` | autoplay and cache-channel settings |
| `/queue`, `/player` (+ `c` variants) | show the queue / player panel |
</details>

<details>
<summary><b>⏯️ Controls (admins and authorised users)</b></summary>

| Command | Use |
|---|---|
| `/pause`, `/resume` | pause / resume |
| `/skip`, `/next` | next track |
| `/stop`, `/end` | stop and leave |
| `/loop`, `/shuffle` | repeat / shuffle the queue |
| `/seek`, `/seekback` | jump forward / back |
| `/speed`, `/slow` | playback speed |
| `/auth`, `/unauth`, `/authlist` | manage authorised users |
</details>

<details>
<summary><b>🛠️ Tools</b></summary>

| Command | Use |
|---|---|
| `/start`, `/help`, `/settings` | menus |
| `/ping`, `/stats`, `/activevc` | status and statistics |
| `/lang` | change language |
| `/id` | chat / user / message ids |
| `/ai`, `/ask`, `/gpt` | ask AI (needs `AI_API_KEY`) |
| `/repo`, `/credits` | source link, credits |
| `/privacy` | privacy policy |
| `/joinreq` | handle group join requests |
| `/vclogger` | log voice-chat activity |
| `/clone`, `/mybot`, `/rmbot` | clone system |
</details>

<details>
<summary><b>👑 Sudo / owner</b></summary>

| Command | Use |
|---|---|
| `/broadcast`, `/broadcastclones` | broadcast to chats / to all clone bots |
| `/addsudo`, `/delsudo`, `/sudolist` | manage sudo users |
| `/block`, `/unblock`, `/blocked` | block users |
| `/blacklistchat`, `/whitelistchat`, `/blchats` | blacklist chats |
| `/gban`, `/ungban`, `/gbanlist` | global ban |
| `/autoend`, `/autoleave` | idle voice-chat handling |
| `/maintenance` | maintenance mode |
| `/logger`, `/cookies`, `/getlog` | logging and cookies |
| `/eval`, `/sh` (owner) | dev tools |
| `/update`, `/restart` | update from `UPSTREAM_REPO` / restart |
| `/speedtest`, `/cloned` | server speed / clone totals |
</details>

---

## ⚙️ Configuration

Everything is set through environment variables (see [`sample.env`](sample.env)).

**Optional settings**

| Variable | Purpose |
|---|---|
| `STRING_SESSION2` … `5` | extra assistant accounts |
| `DB_BACKEND`, `FIREBASE_PROJECT_ID`, `FIRESTORE_DATABASE` | database selection / Firebase options |
| `CACHE_CHANNEL` | private channel id for the audio cache (empty = off) |
| `DOWNLOAD_SOURCES` | order of download sources |
| `RITESH_API_KEY`, `RITESH_API_URL` | api.riteshyt.in access |
| `RUNAK_API_KEY`, `RUNAK_API_URL` | RUNAK Music API access |
| `SHRUTI_API_KEY`, `SHRUTI_API_URL` | optional third-party download API |
| `MUST_JOIN` | force-join channel (username or id) |
| `CLONE_LOGGER` | chat that receives new-clone notices |
| `AI_API_KEY`, `AI_API_URL`, `AI_MODEL` | `/ai` command |
| `AUTO_LEAVE_EXEMPT` | comma separated chat ids the assistant never leaves |
| `SUPPORT_CHANNEL`, `SUPPORT_GROUP` | links shown in the bot |
| `START_IMG_URL`, `PING_IMG_URL`, `STATS_IMG_URL`, `STREAM_IMG_URL`, `PLAYLIST_IMG_URL`, `YOUTUBE_IMG_URL`, … | card pictures (default: the repo banner; every `*_IMG_URL` in `config.py` can be overridden) |
| `STREAMI_PICS` | comma separated start pictures for cloned bots |
| `UPSTREAM_REPO`, `UPSTREAM_BRANCH`, `GIT_TOKEN` | where `/update` and start-up pull code from |
| `DURATION_LIMIT`, `PLAYLIST_FETCH_LIMIT` | limits |
| `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` | Spotify links |

---

## 🗂️ Project layout

```text
RuhiMusic/
├── core/        bot, assistant (userbot), call engine, database (mongo / firestore), git, dirs
├── plugins/     main bot: admins, bot, misc, play, sudo, tools
├── cplugin/     plugins that run inside every cloned bot
├── platforms/   YouTube (multi-source), Spotify, SoundCloud, Telegram, Apple, Resso, Carbon
├── utils/       database, inline keyboards, decorators, stream helpers, thumbnails
strings/         language files (en, hi, ar, pa) and help texts
assets/          README banner
```

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `No database configured` | set `MONGO_DB_URI` **or** `FIREBASE_CREDENTIALS` |
| `Failed to connect to Firebase` | check the JSON is complete (or valid base64) and Firestore is created in the console |
| Bot exits at start with a log-group error | add the bot to `LOG_GROUP_ID` and promote it to admin; ids start with `-100` |
| Assistant can't join the voice chat | make sure the group has an active voice chat and the `STRING_SESSION` account isn't banned there |
| "Sign in to confirm you're not a bot" | put a `cookies/*.txt` file (or use `/cookies`) so `yt-dlp` can authenticate |
| Songs fail to download | keep `innertube` and `ytdlp` in `DOWNLOAD_SOURCES`; add `RITESH_API_KEY` for extra reliability |
| `/ai` says disabled | set `AI_API_KEY` |

---

## 🔒 Security

- Never commit `.env`, session strings, bot tokens or `FIREBASE_CREDENTIALS`.
- The bot sends **no** data to third parties other than the music APIs you configure.
- Cloned bots' tokens are stored in your database, so keep it private and use least-privilege Firebase rules.
- `/eval` and `/sh` are owner-only dev commands; never add untrusted users to `OWNER_ID`/sudo.

---

## 📝 Notes

- The assistant account is **never forced to join** any channel.
- Without `AI_API_KEY` the `/ai` command stays disabled; without `MUST_JOIN` there is no force-join.
- Code was verified with static checks and a simulated start-up. Live behaviour (Telegram, MongoDB, the download APIs) depends on your own keys and servers.
- Respect YouTube's and each API provider's terms of service.

---

## 📜 Credits & license

Ruhi x Music © 2026 **rohon-x04** &amp; **Runak** (@ezx.rohon).
Libraries such as Pyrogram/Kurigram, PyTgCalls and yt-dlp keep their own licenses.

<p align="center"><sub>Made with 🦋 by ʀᴏʜ4ɴ</sub></p>
