"""
Bot (BOT_TOKEN) Pyrogram client.
"""
import logging

from pyrogram import Client
from pyrogram.enums import ParseMode

from config import Config

LOGGER = logging.getLogger(__name__)


class BotClient(Client):
    def __init__(self) -> None:
        super().__init__(
            name="MusicBot",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            bot_token=Config.BOT_TOKEN,
            in_memory=True,
            parse_mode=ParseMode.MARKDOWN,
            workers=32,
            max_concurrent_transmissions=4,
        )

    async def start(self):
        await super().start()
        me = await self.get_me()
        Config.BOT_ID = me.id
        Config.BOT_USERNAME = me.username or ""
        LOGGER.info(f"Bot started as @{Config.BOT_USERNAME} ({me.id})")

    async def stop(self, *_, **__):
        try:
            await super().stop()
        except ConnectionError:
            pass
        LOGGER.info("Bot stopped")
