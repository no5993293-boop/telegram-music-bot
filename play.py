"""/play – main entry, downloads then streams into voice chat."""
import logging

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import Message

from MusicBot import app, userbot, call
from MusicBot.helpers.filters import command
from MusicBot.utils import downloader
from MusicBot.utils.formatters import seconds_to_time
from MusicBot.utils.keyboards import player_kb
from MusicBot.utils.thumbnail import get_thumb
from MusicBot.utils.permissions import can_play
from MusicBot.database import stats, blacklist

LOGGER = logging.getLogger(__name__)


@app.on_message(command(["play", "p"]) & filters.group)
async def _play(_, m: Message):
    # -------- guards
    if await blacklist.is_chat_blacklisted(m.chat.id):
        return await m.reply_text("🚫 This chat is blacklisted.")
    if m.from_user and await blacklist.is_gbanned(m.from_user.id):
        return await m.reply_text("🚫 You are globally banned.")

    ok, why = await can_play(m.chat.id, m.from_user.id, m.chat.type)
    if not ok:
        return await m.reply_text(why)

    if len(m.command) < 2 and not m.reply_to_message:
        return await m.reply_text("Usage: `/play <song name or YouTube link>`")

    query = m.text.split(None, 1)[1] if len(m.command) > 1 else (m.reply_to_message.text or "")

    status = await m.reply_text("🔎 Searching …")

    # -------- ensure assistant is in the chat
    if not await userbot.is_in_chat(m.chat.id):
        try:
            invite = (await app.export_chat_invite_link(m.chat.id))
        except Exception:
            invite = None
        joined = await userbot.join_chat_safe(invite) if invite else False
        if not joined:
            return await status.edit_text(
                "❌ Assistant couldn't join this chat.\n"
                f"Please add @{userbot.me.username if getattr(userbot, 'me', None) else 'the assistant'} manually."
            )

    # -------- download
    try:
        await status.edit_text("⬇️ Downloading …")
        track = await downloader.download(query)
    except Exception as e:
        LOGGER.exception(e)
        return await status.edit_text(f"❌ Download failed:\n`{e}`")

    track["requested_by"] = m.from_user.mention if m.from_user else "Unknown"
    track["chat_id"] = m.chat.id

    # -------- queue / play
    q = call.q(m.chat.id)
    if q.items:
        q.add(track)
        pos = len(q.items) - 1
        await status.edit_text(
            f"➕ **Queued at #{pos}**\n"
            f"🎵 {track['title']}\n"
            f"⏱ {seconds_to_time(track['duration'])}\n"
            f"👤 by {track['requested_by']}"
        )
        return

    q.add(track)
    try:
        await call.join_and_play(m.chat.id, track["file"])
    except Exception as e:
        LOGGER.exception(e)
        q.items.pop()
        return await status.edit_text(f"❌ Playback error:\n`{e}`")

    await stats.inc_plays(m.chat.id)
    await stats.add_served_chat(m.chat.id)
    if m.from_user:
        await stats.add_served_user(m.from_user.id)

    thumb = await get_thumb(
        track["id"], track["thumb"], track["title"],
        track.get("uploader", ""), track["requested_by"],
    )

    caption = (
        f"▶️ **Now Playing**\n\n"
        f"🎵 **{track['title']}**\n"
        f"⏱ Duration : `{seconds_to_time(track['duration'])}`\n"
        f"👤 By       : {track['uploader']}\n"
        f"🙋 Requested: {track['requested_by']}"
    )
    await status.delete()
    if thumb:
        await m.reply_photo(thumb, caption=caption, reply_markup=player_kb())
    else:
        await m.reply_text(caption, reply_markup=player_kb(), disable_web_page_preview=True)
