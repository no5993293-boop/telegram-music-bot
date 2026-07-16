"""/queue command – list upcoming tracks."""
from pyrogram import filters
from pyrogram.types import Message

from MusicBot import app, call
from MusicBot.helpers.filters import command
from MusicBot.utils.formatters import seconds_to_time, progress_bar


@app.on_message(command(["queue", "q"]) & filters.group)
async def _queue(_, m: Message):
    q = call.q(m.chat.id)
    if not q.items:
        return await m.reply_text("📭 Queue is empty.")

    current = q.items[0]
    lines = [
        "📃 **Current Queue**\n",
        f"▶️ **Now:** {current['title'][:45]}",
        f"   ⏱ `{seconds_to_time(current['duration'])}`  "
        f"👤 {current.get('requested_by', '')}",
        f"   {progress_bar(0, current['duration'])}\n",
    ]
    if len(q.items) > 1:
        lines.append("⏭ **Up next:**")
        for i, t in enumerate(q.items[1:11], start=1):
            lines.append(
                f"`{i}.` {t['title'][:40]} — `{seconds_to_time(t['duration'])}`"
            )
        remaining = len(q.items) - 11
        if remaining > 0:
            lines.append(f"…and **{remaining}** more.")
    lines.append(f"\n🔁 Loop: `{'ON' if q.loop else 'OFF'}`   🔊 Vol: `{q.volume}%`")
    await m.reply_text("\n".join(lines))
