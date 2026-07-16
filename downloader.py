"""
yt-dlp async wrapper – search & download best audio.
Returns dict {file, title, duration, thumb, url, uploader}
"""
import asyncio
import os
import re
from typing import Optional

import yt_dlp

from config import Config

YOUTUBE_REGEX = re.compile(
    r"(?:https?://)?(?:www\.)?(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|live/))([\w\-]{6,})"
)


_ydl_opts_common = {
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
    "nocheckcertificate": True,
    "geo_bypass": True,
    "prefer_ffmpeg": True,
}


def _search_sync(query: str) -> Optional[dict]:
    with yt_dlp.YoutubeDL({**_ydl_opts_common, "default_search": "ytsearch1"}) as ydl:
        info = ydl.extract_info(query, download=False)
    if info and "entries" in info:
        entries = [e for e in info["entries"] if e]
        info = entries[0] if entries else None
    return info


def _download_sync(url: str) -> dict:
    outtmpl = os.path.join(Config.DOWNLOADS_DIR, "%(id)s.%(ext)s")
    opts = {
        **_ydl_opts_common,
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
    file_path = os.path.join(Config.DOWNLOADS_DIR, f"{info['id']}.mp3")
    return {
        "file": file_path,
        "title": info.get("title", "Unknown"),
        "duration": int(info.get("duration") or 0),
        "thumb": (info.get("thumbnails") or [{}])[-1].get("url", ""),
        "url": info.get("webpage_url"),
        "uploader": info.get("uploader", ""),
        "id": info["id"],
    }


async def search(query: str) -> Optional[dict]:
    """Return metadata WITHOUT downloading (used to build UI first)."""
    return await asyncio.to_thread(_search_sync, query)


async def download(query_or_url: str) -> dict:
    if not YOUTUBE_REGEX.search(query_or_url):
        info = await search(query_or_url)
        if not info:
            raise RuntimeError("No result found on YouTube")
        query_or_url = info.get("webpage_url") or info.get("url")
    return await asyncio.to_thread(_download_sync, query_or_url)
