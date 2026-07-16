"""/pause /resume /skip /stop /volume /loop /shuffle + inline callbacks."""
import random

from pyrogram import filters
from pyrogram.types import Message, CallbackQuery

from MusicBot import app, call
from MusicBot.helpers.filters import command
from MusicBot.utils.formatters import seconds_to_time
from MusicBot.utils.permissions import is_admin


async def _guard(m: Message) -> bool:
    if not m.from_user:
        return False
    if not await is_admin(m.chat.id, m.from_user.id):
        await m.reply_text("🛡 Admins only.")
        return False
    return True


# --------------------- commands ---------------------
@app.on_message(command(["pause"]) & filters.group)
async def _pause(_, m: Message):
    if not await _guard(m):
        return
    try:
        await call.pause(m.chat.id)
        await m.reply_text("⏸ Paused.")
    except Exception as e:
        await m.reply_text(f"❌ {e}")


@app.on_message(command(["resume"]) & filters.group)
async def _resume(_, m: Message):
    if not await _guard(m):
        return
    try:
        await call.resume(m.chat.id)
        await m.reply_text("▶️ Resumed.")
    except Exception as e:
        await m.reply_text(f"❌ {e}")


@app.on_message(command(["skip", "next"]) & filters.group)
async def _skip(_, m: Message):
    if not await _guard(m):
        return
    nxt = await call.skip(m.chat.id)
    if not nxt:
        return await m.reply_text("⏹ Queue empty. Left voice chat.")
    await m.reply_text(
        f"⏭ Skipped.\n▶️ Now: **{nxt['title']}** — `{seconds_to_time(nxt['duration'])}`"
    )


@app.on_message(command(["stop", "end"]) & filters.group)
async def _stop(_, m: Message):
    if not await _guard(m):
        return
    await call.leave(m.chat.id)
    await m.reply_text("⏹ Stopped and left the voice chat.")


@app.on_message(command(["volume", "vol"]) & filters.group)
async def _volume(_, m: Message):
    if not await _guard(m):
        return
    if len(m.command) < 2 or not m.command[1].isdigit():
        return await m.reply_text("Usage: `/volume <1-200>`")
    try:
        await call.change_volume(m.chat.id, int(m.command[1]))
        await m.reply_text(f"🔊 Volume set to `{m.command[1]}%`.")
    except Exception as e:
        await m.reply_text(f"❌ {e}")


@app.on_message(command(["loop"]) & filters.group)
async def _loop(_, m: Message):
    if not await _guard(m):
        return
    q = call.q(m.chat.id)
    if len(m.command) >= 2 and m.command[1].lower() in ("on", "off"):
        q.loop = m.command[1].lower() == "on"
    else:
        q.loop = not q.loop
    await m.reply_text(f"🔁 Loop: **{'ON' if q.loop else 'OFF'}**")


@app.on_message(command(["shuffle"]) & filters.group)
async def _shuffle(_, m: Message):
    if not await _guard(m):
        return
    q = call.q(m.chat.id)
    if len(q.items) <= 2:
        return await m.reply_text("Nothing to shuffle.")
    head, rest = q.items[0], q.items[1:]
    random.shuffle(rest)
    q.items = [head] + rest
    await m.reply_text(f"🔀 Shuffled `{len(rest)}` upcoming tracks.")


# --------------------- inline callbacks ---------------------
@app.on_callback_query(filters.regex(r"^pl:"))
async def _player_cb(_, cq: CallbackQuery):
    action = cq.data.split(":", 1)[1]
    chat_id = cq.message.chat.id
    if not await is_admin(chat_id, cq.from_user.id):
        return await cq.answer("Admins only.", show_alert=True)

    try:
        if action == "pause":
            await call.pause(chat_id)
            await cq.answer("Paused")
        elif action == "resume":
            await call.resume(chat_id)
            await cq.answer("Resumed")
        elif action == "skip":
            await call.skip(chat_id)
            await cq.answer("Skipped")
        elif action == "stop":
            await call.leave(chat_id)
            await cq.answer("Stopped")
        elif action == "loop":
            q = call.q(chat_id)
            q.loop = not q.loop
            await cq.answer(f"Loop {'ON' if q.loop else 'OFF'}")
        elif action == "queue":
            q = call.q(chat_id)
            if not q.items:
                await cq.answer("Empty queue", show_alert=True)
            else:
                text = "\n".join(
                    f"{i}. {t['title'][:40]}"
                    for i, t in enumerate(q.items[:10])
                )
                await cq.answer(text[:180], show_alert=True)
    except Exception as e:
        await cq.answer(str(e), show_alert=True)
