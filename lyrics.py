"""/lyrics <song> – fetches lyrics via lyricsgenius."""
import asyncio

from pyrogram.types import Message

from MusicBot import app
from MusicBot.helpers.filters import command
from config import Config

try:
    import lyricsgenius
except ImportError:  # pragma: no cover
    lyricsgenius = None


def _fetch(query: str) -> str | None:
    if not Config.GENIUS_TOKEN or not lyricsgenius:
        return None
    try:
        g = lyricsgenius.Genius(
            Config.GENIUS_TOKEN,
            timeout=10,
            retries=2,
            remove_section_headers=True,
            skip_non_songs=True,
            verbose=False,
        )
        s = g.search_song(query)
        return s.lyrics if s else None
    except Exception:
        return None


@app.on_message(command(["lyrics"]))
async def _lyrics(_, m: Message):
    if len(m.command) < 2:
        return await m.reply_text("Usage: `/lyrics <song>`")
    q = m.text.split(None, 1)[1]
    if not Config.GENIUS_TOKEN:
        return await m.reply_text(
            "⚠️ `GENIUS_TOKEN` not set. Add it to `.env` to enable lyrics."
        )
    st = await m.reply_text("🔎 Fetching lyrics …")
    txt = await asyncio.to_thread(_fetch, q)
    if not txt:
        return await st.edit_text("❌ Lyrics not found.")
    # Telegram 4096-char limit
    if len(txt) > 4000:
        txt = txt[:3990] + "\n…"
    await st.edit_text(f"🎤 **Lyrics – {q}**\n\n{txt}")
