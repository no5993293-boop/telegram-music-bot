"""/start, /help and inline help callbacks."""
from pyrogram import filters
from pyrogram.types import Message, CallbackQuery

from MusicBot import app
from MusicBot.helpers.filters import command
from MusicBot.utils.keyboards import start_kb, help_kb
from MusicBot.database import stats
from config import Config


START_TEXT = (
    "👋 **Hey {name}!**\n\n"
    "I'm **{bot}**, a professional Telegram Voice Chat music bot.\n"
    "I can stream **HD audio** from YouTube directly into your group's voice chat.\n\n"
    "🎵 Use /help to see everything I can do."
)

HELP_MAIN = (
    "📖 **Help Menu**\n\n"
    "Choose a category below to see commands."
)

HELP_MUSIC = (
    "🎵 **Music Commands**\n\n"
    "• `/play <song | link>` – play or queue\n"
    "• `/pause` – pause playback\n"
    "• `/resume` – resume playback\n"
    "• `/skip` – skip current track\n"
    "• `/stop` – stop & leave VC\n"
    "• `/queue` – show queue\n"
    "• `/volume <1-200>` – set volume\n"
    "• `/loop <on|off>` – toggle loop\n"
    "• `/shuffle` – shuffle queue\n"
    "• `/join` – assistant joins VC\n"
    "• `/leave` – assistant leaves VC\n"
    "• `/lyrics <song>` – fetch lyrics\n"
    "• `/playlist` – your saved tracks"
)

HELP_ADMIN = (
    "🛡 **Admin / Owner Commands**\n\n"
    "• `/adminonly <on|off>` – restrict queueing to admins\n"
    "• `/sudo <add|del|list> [id]`\n"
    "• `/blchat <add|del|list> [id]`\n"
    "• `/gban <id> [reason]`  •  `/ungban <id>`\n"
    "• `/broadcast <text>`\n"
    "• `/restart`  •  `/update`  •  `/logs`\n"
    "• `/stats`  •  `/ping`  •  `/alive`"
)


@app.on_message(command(["start"]) & filters.private)
async def _start_pm(_, m: Message):
    await stats.add_served_user(m.from_user.id)
    await m.reply_text(
        START_TEXT.format(name=m.from_user.mention, bot=Config.BOT_NAME),
        reply_markup=start_kb(),
        disable_web_page_preview=True,
    )


@app.on_message(command(["start"]) & filters.group)
async def _start_group(_, m: Message):
    await stats.add_served_chat(m.chat.id)
    await m.reply_text(f"✅ **{Config.BOT_NAME}** is alive here.\nUse /help to see commands.")


@app.on_message(command(["help"]))
async def _help(_, m: Message):
    await m.reply_text(HELP_MAIN, reply_markup=help_kb())


@app.on_callback_query(filters.regex(r"^help:"))
async def _help_cb(_, cq: CallbackQuery):
    _, section = cq.data.split(":", 1)
    if section == "music":
        await cq.message.edit_text(HELP_MUSIC, reply_markup=help_kb())
    elif section == "admin":
        await cq.message.edit_text(HELP_ADMIN, reply_markup=help_kb())
    elif section == "back":
        await cq.message.edit_text(HELP_MAIN, reply_markup=help_kb())
    elif section == "main":
        await cq.message.edit_text(HELP_MAIN, reply_markup=help_kb())
    await cq.answer()
