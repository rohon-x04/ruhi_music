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
import asyncio
import os
import re
from typing import Union
import yt_dlp
from pyrogram.enums import MessageEntityType
from pyrogram.types import Message
from youtubesearchpython.__future__ import VideosSearch, Playlist
import aiohttp

API_URL = os.environ.get("SHRUTI_API_URL", "https://api.shrutibots.in")

# Optional third-party download API. No key is shipped: without SHRUTI_API_KEY the bot uses yt-dlp.
API_KEY = (os.environ.get("SHRUTI_API_KEY") or "").strip()

# More optional sources (keys come from your own env, nothing is bundled):
#   RITESH_API_KEY  -> https://api.riteshyt.in   (YouTube audio/video by video id)
#   RUNAK_API_KEY   -> https://runakmusic.vercel.app  (Audius/Jamendo full tracks, matched by title, audio only)
RITESH_API_URL = (os.environ.get("RITESH_API_URL") or "https://api.riteshyt.in").rstrip("/")
RITESH_API_KEY = (os.environ.get("RITESH_API_KEY") or "").strip()
RUNAK_API_URL = (os.environ.get("RUNAK_API_URL") or "https://runakmusic.vercel.app").rstrip("/")
RUNAK_API_KEY = (os.environ.get("RUNAK_API_KEY") or "").strip()
# Order in which sources are tried after the cache. Unknown names are ignored.
DOWNLOAD_SOURCES = [
    x.strip().lower()
    for x in (os.environ.get("DOWNLOAD_SOURCES") or "ritesh,shruti,innertube,ytdlp,runak").split(",")
    if x.strip()
]

DOWNLOAD_DIR = "downloads"
def _env_int(name: str) -> int:
    raw = (os.environ.get(name) or "").strip()
    return int(raw) if raw.lstrip("-").isdigit() else 0


# Optional: chat id of YOUR private cache channel (bot must be admin there).
# 0 / empty = caching disabled unless a cache channel is set with the admin command.
CACHE_CHANNEL = _env_int("CACHE_CHANNEL")


def time_to_seconds(time):
    stringt = str(time)
    return sum(int(x) * 60 ** i for i, x in enumerate(reversed(stringt.split(":"))))


async def _get_cache_channel():
    if CACHE_CHANNEL != 0:
        return CACHE_CHANNEL
    try:  # channel chosen at runtime through the cache-channel admin command
        from RuhiMusic.core.call import get_cache_channel

        return await get_cache_channel()
    except Exception:
        return None


async def _upload_to_cache(video_id: str, media_type: str, file_path: str):
    try:
        from RuhiMusic import app
        from RuhiMusic.core.mongo import mongodb

        cache_col = mongodb.yt_cache
        channel_id = await _get_cache_channel()
        if not channel_id:
            return  # caching not configured

        if media_type == "audio":
            sent = await app.send_audio(
                chat_id=channel_id,
                audio=file_path,
                caption=f"🎵 Cached Audio\nID: `{video_id}`",
            )
        else:
            sent = await app.send_video(
                chat_id=channel_id,
                video=file_path,
                caption=f"🎬 Cached Video\nID: `{video_id}`",
            )

        if sent:
            await cache_col.update_one(
                {"video_id": video_id, "type": media_type},
                {"$set": {"chat_id": channel_id, "message_id": sent.id}},
                upsert=True,
            )
    except Exception:
        pass


async def _download_from_cache(video_id: str, media_type: str, file_path: str):
    try:
        from RuhiMusic import app
        from RuhiMusic.core.mongo import mongodb

        cache_col = mongodb.yt_cache
        data = await cache_col.find_one({"video_id": video_id, "type": media_type})
        if not data:
            return None

        msg = await app.get_messages(data["chat_id"], data["message_id"])
        if not msg or msg.empty:
            await cache_col.delete_one({"video_id": video_id, "type": media_type})
            return None

        downloaded = await app.download_media(msg, file_name=file_path)
        if downloaded and os.path.exists(downloaded) and os.path.getsize(downloaded) > 0:
            return downloaded
        return None
    except Exception:
        return None


def _cookie_file():
    """First cookies/*.txt if present (helps yt-dlp with age/region/bot checks)."""
    try:
        import glob

        files = sorted(glob.glob(os.path.join("cookies", "*.txt")))
        return files[0] if files else None
    except Exception:
        return None


async def _api_download(video_id: str, kind: str, file_path: str, timeout: int):
    """Download through the optional third-party API. Returns file_path or None."""
    if not API_KEY:
        return None
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{API_URL}/download",
                params={"url": video_id, "type": kind, "api_key": API_KEY},
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as resp:
                if resp.status != 200:
                    return None
                with open(file_path, "wb") as f:
                    async for chunk in resp.content.iter_chunked(131072):
                        f.write(chunk)
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            return file_path
    except Exception:
        pass
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass
    return None


async def _ytdlp_download(video_id: str, kind: str, file_path: str):
    """Fallback: download with yt-dlp straight into file_path. Returns file_path or None."""
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "outtmpl": file_path,
        "overwrites": True,
        "geo_bypass": True,
        "nocheckcertificate": True,
        "format": "bestaudio/best" if kind == "audio" else "best[height<=720][ext=mp4]/best[height<=720]/best",
    }
    cookies = _cookie_file()
    if cookies:
        opts["cookiefile"] = cookies

    def _run():
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])

    try:
        await asyncio.get_running_loop().run_in_executor(None, _run)
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            return file_path
    except Exception:
        pass
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass
    return None


def _rm(path: str):
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception:
            pass


async def _ritesh_download(video_id: str, kind: str, file_path: str, timeout: int):
    """api.riteshyt.in /download: returns the media file for an 11-char YouTube id."""
    if not RITESH_API_KEY:
        return None
    params = {"query": video_id, "dl_type": kind, "api_key": RITESH_API_KEY}
    if kind == "video":
        params["quality"] = "720"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{RITESH_API_URL}/download", params=params, timeout=aiohttp.ClientTimeout(total=timeout)
            ) as resp:
                ctype = (resp.headers.get("Content-Type") or "").lower()
                if resp.status not in (200, 206) or any(x in ctype for x in ("json", "html", "text/")):
                    return None  # error body, not media
                with open(file_path, "wb") as f:
                    async for chunk in resp.content.iter_chunked(131072):
                        f.write(chunk)
        if os.path.exists(file_path) and os.path.getsize(file_path) > 10_000:
            return file_path
    except Exception:
        pass
    _rm(file_path)
    return None


_INNERTUBE_URL = "https://www.youtube.com/youtubei/v1/player?prettyPrint=false"
_INNERTUBE_UA = "com.google.android.apps.youtube.vr.oculus/1.60.19 (Linux; U; Android 12L; eureka-user Build/SQ3A.220605.009.A1) gzip"
_INNERTUBE_BODY = {
    "context": {
        "client": {
            "clientName": "ANDROID_VR",
            "clientVersion": "1.60.19",
            "deviceMake": "Oculus",
            "deviceModel": "Quest 3",
            "androidSdkVersion": 32,
            "osName": "Android",
            "osVersion": "12L",
            "hl": "en",
            "gl": "US",
        }
    },
    "contentCheckOk": True,
    "racyCheckOk": True,
}


def _innertube_pick(data: dict, kind: str):
    """Choose a direct (non-ciphered) stream URL from an Innertube /player response."""
    if (data.get("playabilityStatus") or {}).get("status") != "OK":
        return None
    sd = data.get("streamingData") or {}
    if kind == "audio":
        fmts = [
            f for f in sd.get("adaptiveFormats", [])
            if f.get("url") and str(f.get("mimeType", "")).startswith("audio/")
        ]
        fmts.sort(key=lambda f: (f.get("audioQuality") == "AUDIO_QUALITY_MEDIUM", f.get("bitrate", 0)), reverse=True)
    else:  # progressive mp4 (video + audio in one file)
        fmts = [
            f for f in sd.get("formats", [])
            if f.get("url") and str(f.get("mimeType", "")).startswith("video/mp4")
        ]
        fmts.sort(key=lambda f: f.get("height", 0), reverse=True)
    return fmts[0] if fmts else None


async def _innertube_download(video_id: str, kind: str, file_path: str, timeout: int):
    """YouTube Innertube (youtubei) API: asks YouTube directly for a stream URL, no key needed."""
    if len(video_id) != 11:
        return None
    body = dict(_INNERTUBE_BODY, videoId=video_id)
    headers = {"User-Agent": _INNERTUBE_UA, "Content-Type": "application/json", "X-YouTube-Client-Name": "28", "X-YouTube-Client-Version": "1.60.19"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(_INNERTUBE_URL, json=body, headers=headers, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json(content_type=None)
            fmt = _innertube_pick(data, kind)
            if not fmt:
                return None
            url = fmt["url"]
            total = int(fmt.get("contentLength") or 0)
            headers = {"User-Agent": _INNERTUBE_UA}
            chunk = 9_437_184  # googlevideo throttles unchunked downloads
            done = 0
            with open(file_path, "wb") as f:
                while True:
                    end = done + chunk - 1
                    if total:
                        end = min(end, total - 1)
                    async with session.get(
                        url, params={"range": f"{done}-{end}"}, headers=headers,
                        timeout=aiohttp.ClientTimeout(total=timeout),
                    ) as r:
                        if r.status not in (200, 206):
                            raise RuntimeError(f"HTTP {r.status}")
                        data_bytes = await r.read()
                    if not data_bytes:
                        break
                    f.write(data_bytes)
                    done += len(data_bytes)
                    if (total and done >= total) or len(data_bytes) < chunk:
                        break
        if os.path.exists(file_path) and os.path.getsize(file_path) > 10_000:
            return file_path
    except Exception:
        pass
    _rm(file_path)
    return None


_NOISE = {"official", "video", "audio", "lyrics", "lyric", "full", "song", "hd", "4k", "music", "mv", "ft", "feat", "the", "a", "of"}


def _tokens(text: str) -> set:
    return {t for t in re.findall(r"\w+", (text or "").lower()) if t not in _NOISE}


def _runak_match(yt_title: str, track: dict) -> bool:
    """Accept only a full-length track whose title clearly matches the YouTube title."""
    if track.get("playable") != "full":
        return False
    want = _tokens(yt_title)
    name = _tokens(track.get("title"))
    if not name or not want:
        return False
    coverage = len(name & want) / len(name)
    artist_ok = bool(_tokens(track.get("artist")) & want)
    return coverage >= 0.8 and (artist_ok or len(name) >= 3)


async def _runak_download(video_id: str, kind: str, file_path: str, timeout: int):
    """RUNAK Music API: search by the YouTube title, download a matching full track. Audio only."""
    if kind != "audio" or not RUNAK_API_KEY:
        return None
    try:
        yt_title = await YouTube.title(video_id, videoid=True)
        if not yt_title:
            return None
        headers = {"x-api-key": RUNAK_API_KEY}
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{RUNAK_API_URL}/v1/search",
                params={"q": yt_title, "limit": 8},
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=20),
            ) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json(content_type=None)
            for track in data.get("results") or []:
                url = track.get("stream_url")
                if not url or not _runak_match(yt_title, track):
                    continue
                if url.startswith("/"):
                    url = RUNAK_API_URL + url
                if url.startswith(RUNAK_API_URL) and "key=" not in url:
                    url += ("&" if "?" in url else "?") + "key=" + RUNAK_API_KEY
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as r2:
                    ctype = (r2.headers.get("Content-Type") or "").lower()
                    if r2.status not in (200, 206) or any(x in ctype for x in ("json", "html", "text/")):
                        continue
                    with open(file_path, "wb") as f:
                        async for chunk in r2.content.iter_chunked(131072):
                            f.write(chunk)
                if os.path.exists(file_path) and os.path.getsize(file_path) > 10_000:
                    return file_path
                _rm(file_path)
    except Exception:
        pass
    _rm(file_path)
    return None


async def _download_media(link: str, kind: str):
    video_id = link.split("v=")[-1].split("&")[0] if "v=" in link else link
    if not video_id or len(video_id) < 3:
        return None

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    file_path = os.path.join(DOWNLOAD_DIR, f"{video_id}.{'mp3' if kind == 'audio' else 'mp4'}")
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        return file_path

    # 1. cache channel (MongoDB + Telegram), no download needed
    cached_file = await _download_from_cache(video_id, kind, file_path)
    if cached_file:
        return cached_file

    # 2. configured sources, in order (DOWNLOAD_SOURCES)
    timeout = 300 if kind == "audio" else 600
    sources = {
        "ritesh": lambda: _ritesh_download(video_id, kind, file_path, timeout),
        "shruti": lambda: _api_download(video_id, kind, file_path, timeout),
        "innertube": lambda: _innertube_download(video_id, kind, file_path, timeout),
        "ytdlp": lambda: _ytdlp_download(video_id, kind, file_path),
        "runak": lambda: _runak_download(video_id, kind, file_path, timeout),
    }
    result = None
    for name in DOWNLOAD_SOURCES:
        if name in sources:
            result = await sources[name]()
            if result:
                break
    if result:
        asyncio.create_task(_upload_to_cache(video_id, kind, result))
    return result


async def download_song(link: str) -> str:
    return await _download_media(link, "audio")


async def download_video(link: str) -> str:
    return await _download_media(link, "video")


class YouTubeAPI:
    def __init__(self):
        self.base = "https://www.youtube.com/watch?v="
        self.regex = r"(?:youtube\.com|youtu\.be)"
        self.status = "https://www.youtube.com/oembed?url="
        self.listbase = "https://youtube.com/playlist?list="
        self.reg = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

    async def exists(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        return bool(re.search(self.regex, link))

    async def url(self, message_1: Message) -> Union[str, None]:
        messages = [message_1]
        if message_1.reply_to_message:
            messages.append(message_1.reply_to_message)
        for message in messages:
            if message.entities:
                for entity in message.entities:
                    if entity.type == MessageEntityType.URL:
                        text = message.text or message.caption
                        return text[entity.offset: entity.offset + entity.length]
            elif message.caption_entities:
                for entity in message.caption_entities:
                    if entity.type == MessageEntityType.TEXT_LINK:
                        return entity.url
        return None

    async def details(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        results = VideosSearch(link, limit=1)
        for result in (await results.next())["result"]:
            title = result["title"]
            duration_min = result["duration"]
            thumbnail = result["thumbnails"][0]["url"].split("?")[0]
            vidid = result["id"]
            duration_sec = int(time_to_seconds(duration_min)) if duration_min else 0
        return title, duration_min, duration_sec, thumbnail, vidid

    async def title(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        results = VideosSearch(link, limit=1)
        for result in (await results.next())["result"]:
            return result["title"]

    async def duration(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        results = VideosSearch(link, limit=1)
        for result in (await results.next())["result"]:
            return result["duration"]

    async def thumbnail(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        results = VideosSearch(link, limit=1)
        for result in (await results.next())["result"]:
            return result["thumbnails"][0]["url"].split("?")[0]

    async def video(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        try:
            downloaded_file = await download_video(link)
            if downloaded_file:
                return 1, downloaded_file
            return 0, "Video download failed"
        except Exception as e:
            return 0, f"Video download error: {e}"

    async def playlist(self, link, limit, user_id, videoid: Union[bool, str] = None):
        if videoid:
            link = self.listbase + link
        if "&" in link:
            link = link.split("&")[0]
        try:
            plist = await Playlist.get(link)
        except Exception:
            return []
        videos = plist.get("videos") or []
        ids = []
        for data in videos[:limit]:
            if not data:
                continue
            vid = data.get("id")
            if not vid:
                continue
            ids.append(vid)
        return ids

    async def track(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        results = VideosSearch(link, limit=1)
        for result in (await results.next())["result"]:
            title = result["title"]
            duration_min = result["duration"]
            vidid = result["id"]
            yturl = result["link"]
            thumbnail = result["thumbnails"][0]["url"].split("?")[0]
        track_details = {
            "title": title,
            "link": yturl,
            "vidid": vidid,
            "duration_min": duration_min,
            "thumb": thumbnail,
        }
        return track_details, vidid

    async def formats(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        ytdl_opts = {"quiet": True}
        ydl = yt_dlp.YoutubeDL(ytdl_opts)
        with ydl:
            formats_available = []
            r = ydl.extract_info(link, download=False)
            for format in r["formats"]:
                try:
                    if "dash" not in str(format["format"]).lower():
                        formats_available.append(
                            {
                                "format": format["format"],
                                "filesize": format.get("filesize"),
                                "format_id": format["format_id"],
                                "ext": format["ext"],
                                "format_note": format["format_note"],
                                "yturl": link,
                            }
                        )
                except Exception:
                    continue
        return formats_available, link

    async def slider(self, link: str, query_type: int, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + link
        if "&" in link:
            link = link.split("&")[0]
        a = VideosSearch(link, limit=10)
        result = (await a.next()).get("result")
        title = result[query_type]["title"]
        duration_min = result[query_type]["duration"]
        vidid = result[query_type]["id"]
        thumbnail = result[query_type]["thumbnails"][0]["url"].split("?")[0]
        return title, duration_min, thumbnail, vidid

    async def download(
        self,
        link: str,
        mystic,
        video: Union[bool, str] = None,
        videoid: Union[bool, str] = None,
        songaudio: Union[bool, str] = None,
        songvideo: Union[bool, str] = None,
        format_id: Union[bool, str] = None,
        title: Union[bool, str] = None,
    ) -> str:
        if videoid:
            link = self.base + link
        try:
            if video:
                downloaded_file = await download_video(link)
            else:
                downloaded_file = await download_song(link)
            if downloaded_file:
                return downloaded_file, True
            return None, False
        except Exception:
            return None, False


YouTube = YouTubeAPI()
