"""/ping, /alive."""
import time
import psutil

from pyrogram.types import Message

from MusicBot import app, Config
from MusicBot.helpers.filters import command
from MusicBot.utils.formatters import get_readable_time


@app.on_message(command(["ping"]))
async def _ping(_, m: Message):
    t = time.perf_counter()
    reply = await m.reply_text("🏓 Pinging …")
    dt = (time.perf_counter() - t) * 1000
    await reply.edit_text(
        f"🏓 **Pong!**  `{dt:.2f} ms`\n"
        f"⏱ Uptime: `{get_readable_time(int(time.time() - Config.START_TIME))}`"
    )


@app.on_message(command(["alive"]))
async def _alive(_, m: Message):
    uptime = get_readable_time(int(time.time() - Config.START_TIME))
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    await m.reply_text(
        f"✅ **{Config.BOT_NAME} is alive**\n\n"
        f"• Uptime : `{uptime}`\n"
        f"• CPU    : `{cpu}%`\n"
        f"• RAM    : `{ram}%`\n"
        f"• Disk   : `{disk}%`\n"
        f"• Bot    : @{Config.BOT_USERNAME}\n"
        f"• Ass.   : @{Config.ASSISTANT_USERNAME}"
    )
