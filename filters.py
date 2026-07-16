"""Custom Pyrogram filters."""
from pyrogram import filters

from config import Config
from MusicBot.database import sudo


def command(cmds):
    """Multi-prefix command filter."""
    if isinstance(cmds, str):
        cmds = [cmds]
    return filters.command(cmds, prefixes=Config.COMMAND_PREFIXES)


async def _sudo_check(_, __, message):
    if not message.from_user:
        return False
    return await sudo.is_sudo(message.from_user.id)


sudo_only = filters.create(_sudo_check)


async def _owner_check(_, __, message):
    return bool(message.from_user and message.from_user.id == Config.OWNER_ID)


owner_only = filters.create(_owner_check)
