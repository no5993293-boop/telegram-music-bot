"""/restart /update /logs."""
import asyncio
import os
import sys

from pyrogram.types import Message

from MusicBot import app, LOGGER
from MusicBot.helpers.filters import command, sudo_only


@app.on_message(command(["restart"]) & sudo_only)
async def _restart(_, m: Message):
    await m.reply_text("♻️ Restarting …")
    LOGGER.info("Restart requested by sudo")
    os.execv(sys.executable, [sys.executable, "-m", "MusicBot"])


@app.on_message(command(["update"]) & sudo_only)
async def _update(_, m: Message):
    st = await m.reply_text("⬇️ Running `git pull` …")
    proc = await asyncio.create_subprocess_shell(
        "git pull",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    out, _ = await proc.communicate()
    text = out.decode(errors="ignore")[-3800:]
    await st.edit_text(f"```\n{text}\n```")
    if "Already up to date" not in text:
        await m.reply_text("♻️ Restarting to apply update …")
        os.execv(sys.executable, [sys.executable, "-m", "MusicBot"])


@app.on_message(command(["logs"]) & sudo_only)
async def _logs(_, m: Message):
    log_file = "musicbot.log"
    if not os.path.exists(log_file):
        return await m.reply_text("No log file found.")
    try:
        await m.reply_document(log_file, caption="🗒 Latest logs")
    except Exception as e:
        await m.reply_text(f"❌ {e}")
