"""/join and /leave – assistant control."""
from pyrogram import filters
from pyrogram.types import Message

from MusicBot import app, userbot, call
from MusicBot.helpers.filters import command
from MusicBot.utils.permissions import is_admin


@app.on_message(command(["join"]) & filters.group)
async def _join(_, m: Message):
    if not await is_admin(m.chat.id, m.from_user.id):
        return await m.reply_text("🛡 Admins only.")
    if await userbot.is_in_chat(m.chat.id):
        return await m.reply_text("✅ Assistant is already here.")
    try:
        link = await app.export_chat_invite_link(m.chat.id)
    except Exception:
        return await m.reply_text(
            "❌ I need permission to create an invite link, or add the assistant manually."
        )
    ok = await userbot.join_chat_safe(link)
    if ok:
        await m.reply_text(f"✅ Assistant @{userbot.me.username if getattr(userbot,'me',None) else ''} joined.")
    else:
        await m.reply_text("❌ Assistant couldn't join.")


@app.on_message(command(["leave"]) & filters.group)
async def _leave(_, m: Message):
    if not await is_admin(m.chat.id, m.from_user.id):
        return await m.reply_text("🛡 Admins only.")
    try:
        await call.leave(m.chat.id)
    except Exception:
        pass
    try:
        await userbot.leave_chat(m.chat.id)
        await m.reply_text("👋 Assistant left the chat.")
    except Exception as e:
        await m.reply_text(f"❌ {e}")
