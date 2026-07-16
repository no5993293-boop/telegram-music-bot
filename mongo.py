"""MongoDB connection singleton."""
import logging
from motor.motor_asyncio import AsyncIOMotorClient

from config import Config

LOGGER = logging.getLogger(__name__)


class Mongo:
    def __init__(self) -> None:
        self.client = AsyncIOMotorClient(Config.MONGO_URI)
        self.db = self.client[Config.MONGO_DB_NAME]

        # collections
        self.sudoers = self.db["sudoers"]
        self.blacklist = self.db["blacklist_chats"]
        self.gbans = self.db["gbans"]
        self.playlists = self.db["playlists"]
        self.stats = self.db["stats"]
        self.settings = self.db["settings"]
        self.served_chats = self.db["served_chats"]
        self.served_users = self.db["served_users"]

    async def ping(self):
        try:
            await self.client.admin.command("ping")
            LOGGER.info("MongoDB connected")
        except Exception as e:
            LOGGER.exception(f"MongoDB ping failed: {e}")
            raise


mongo = Mongo()
