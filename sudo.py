"""Sudo users – act like the owner but non-persistent to owner list."""
from MusicBot.database.mongo import mongo
from config import Config


async def add_sudo(user_id: int) -> bool:
    if await is_sudo(user_id):
        return False
    await mongo.sudoers.insert_one({"user_id": user_id})
    return True


async def remove_sudo(user_id: int) -> bool:
    r = await mongo.sudoers.delete_one({"user_id": user_id})
    return r.deleted_count > 0


async def is_sudo(user_id: int) -> bool:
    if user_id == Config.OWNER_ID:
        return True
    return bool(await mongo.sudoers.find_one({"user_id": user_id}))


async def list_sudo() -> list[int]:
    return [d["user_id"] async for d in mongo.sudoers.find({})]
