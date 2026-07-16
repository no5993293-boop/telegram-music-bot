"""Inline keyboards used across the UI."""
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import Config


def player_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("⏸ Pause", callback_data="pl:pause"),
                InlineKeyboardButton("▶️ Resume", callback_data="pl:resume"),
                InlineKeyboardButton("⏭ Skip", callback_data="pl:skip"),
            ],
            [
                InlineKeyboardButton("🔁 Loop", callback_data="pl:loop"),
                InlineKeyboardButton("📜 Queue", callback_data="pl:queue"),
                InlineKeyboardButton("⏹ Stop", callback_data="pl:stop"),
            ],
        ]
    )


def start_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "➕ Add me to your group",
                    url=f"https://t.me/{Config.BOT_USERNAME}?startgroup=true",
                )
            ],
            [
                InlineKeyboardButton("💬 Support", url=Config.SUPPORT_GROUP),
                InlineKeyboardButton("📢 Channel", url=Config.SUPPORT_CHANNEL),
            ],
            [InlineKeyboardButton("📖 Help", callback_data="help:main")],
        ]
    )


def help_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🎵 Music", callback_data="help:music"),
                InlineKeyboardButton("🛡 Admin", callback_data="help:admin"),
            ],
            [InlineKeyboardButton("🔙 Back", callback_data="help:back")],
        ]
    )
