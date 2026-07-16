"""
Assistant / userbot – logs in via STRING_SESSION and joins voice chats.
Auto-reconnect logic is handled by Pyrogram itself; we additionally re-attempt
start on transient failure.
"""
import asyncio
import logging

from pyrogram import Client
from pyrogram.enums import ChatMemberStatus
from pyrogram.errors import (
    ChatAdminRequired,
    UserAlreadyParticipant,
    UserNotParticipant,
    InviteHashExpired,
    InviteHashInvalid,
    FloodWait,
)

from config import Config

LOGGER = logging.getLogger(__name__)


class Assistant(Client):
    def __init__(self) -> None:
        super().__init__(
            name="MusicBotAssistant",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            session_string=Config.STRING_SESSION,
            in_memory=True,
        )

    # ---------- lifecycle ----------
    async def start(self):
        retries = 0
        while True:
            try:
                await super().start()
                me = await self.get_me()
                Config.ASSISTANT_ID = me.id
                Config.ASSISTANT_USERNAME = me.username or ""
                LOGGER.info(
                    f"Assistant started as @{Config.ASSISTANT_USERNAME} ({me.id})"
                )
                return
            except FloodWait as f:
                LOGGER.warning(f"FloodWait {f.value}s starting assistant")
                await asyncio.sleep(f.value)
            except Exception as e:
                retries += 1
                LOGGER.exception(f"Assistant start error (attempt {retries}): {e}")
                if retries >= 5:
                    raise
                await asyncio.sleep(5)

    async def stop(self, *_, **__):
        try:
            await super().stop()
        except ConnectionError:
            pass
        LOGGER.info("Assistant stopped")

    # ---------- helpers ----------
    async def join_chat_safe(self, chat) -> bool:
        """
        Join a chat by @username or invite-link.
        Returns True if joined or already in.
        """
        try:
            await self.join_chat(chat)
            return True
        except UserAlreadyParticipant:
            return True
        except (InviteHashExpired, InviteHashInvalid):
            LOGGER.warning(f"Invalid invite link: {chat}")
            return False
        except FloodWait as f:
            LOGGER.warning(f"FloodWait {f.value}s joining {chat}")
            await asyncio.sleep(f.value)
            return await self.join_chat_safe(chat)
        except Exception as e:
            LOGGER.warning(f"join_chat_safe({chat}) failed: {e}")
            return False

    async def is_in_chat(self, chat_id: int) -> bool:
        try:
            m = await self.get_chat_member(chat_id, "me")
            return m.status not in (
                ChatMemberStatus.LEFT,
                ChatMemberStatus.BANNED,
            )
        except UserNotParticipant:
            return False
        except Exception:
            return False
