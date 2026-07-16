"""/broadcast – send message to every served chat / user."""
import asyncio

from pyrogram.errors import FloodWait
from pyrogram.types import Message

from MusicBot import app
from MusicBot.helpers.filters import command, sudo_only
from MusicBot.database import stats


@app.on_message(command(["broadcast"]) & sudo_only)
async def _broadcast(_, m: Message):
    if not m.reply_to_message and len(m.command) < 2:
        return await m.reply_text(
            "Reply to a message OR use: `/broadcast <text>`\n"
            "Flags: `-users` `-chats` (default: both)"
        )

    flags = [c.lower() for c in m.command if c.lower() in ("-users", "-chats")]
    targets = []
    if not flags or "-chats" in flags:
        targets += [("chat", i) for i in await stats.get_served_chats()]
    if not flags or "-users" in flags:
        targets += [("user", i) for i in await stats.get_served_users()]

    text = None
    if m.reply_to_message is None:
        text = m.text.split(None, 1)[1]
        # strip flags
        for f in flags:
            text = text.replace(f, "").strip()

    st = await m.reply_text(f"📣 Broadcasting to {len(targets)} targets…")
    ok = fail = 0
    for kind, tid in targets:
        try:
            if m.reply_to_message:
                await m.reply_to_message.copy(tid)
            else:
                await app.send_message(tid, text)
            ok += 1
        except FloodWait as f:
            await asyncio.sleep(f.value)
        except Exception:
            fail += 1
        await asyncio.sleep(0.05)
    await st.edit_text(f"✅ Sent: `{ok}`   ❌ Failed: `{fail}`")
