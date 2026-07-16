"""Permission helpers."""
from pyrogram.enums import ChatMemberStatus, ChatType
from pyrogram.errors import RPCError

from MusicBot import app
from MusicBot.database import sudo, settings as db_settings


async def is_admin(chat_id: int, user_id: int) -> bool:
    try:
        m = await app.get_chat_member(chat_id, user_id)
    except RPCError:
        return False
    return m.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)


async def can_play(chat_id: int, user_id: int, chat_type) -> tuple[bool, str]:
    """Check whether user is allowed to queue music in this chat."""
    if chat_type == ChatType.PRIVATE:
        return True, ""
    if await sudo.is_sudo(user_id):
        return True, ""
    s = await db_settings.get_settings(chat_id)
    if s.get("admin_only") and not await is_admin(chat_id, user_id):
        return False, "🛡 Admin-only mode is on — ask an admin to play music."
    return True, ""
