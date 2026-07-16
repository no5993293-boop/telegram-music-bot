"""Blacklist chats + global bans."""
from MusicBot.database.mongo import mongo


# ---------- chat blacklist ----------
async def blacklist_chat(chat_id: int) -> bool:
    if await is_chat_blacklisted(chat_id):
        return False
    await mongo.blacklist.insert_one({"chat_id": chat_id})
    return True


async def unblacklist_chat(chat_id: int) -> bool:
    r = await mongo.blacklist.delete_one({"chat_id": chat_id})
    return r.deleted_count > 0


async def is_chat_blacklisted(chat_id: int) -> bool:
    return bool(await mongo.blacklist.find_one({"chat_id": chat_id}))


async def list_blacklisted() -> list[int]:
    return [d["chat_id"] async for d in mongo.blacklist.find({})]


# ---------- global ban ----------
async def gban_user(user_id: int, reason: str = "") -> bool:
    if await is_gbanned(user_id):
        return False
    await mongo.gbans.insert_one({"user_id": user_id, "reason": reason})
    return True


async def ungban_user(user_id: int) -> bool:
    r = await mongo.gbans.delete_one({"user_id": user_id})
    return r.deleted_count > 0


async def is_gbanned(user_id: int) -> bool:
    return bool(await mongo.gbans.find_one({"user_id": user_id}))


async def list_gbanned() -> list[int]:
    return [d["user_id"] async for d in mongo.gbans.find({})]
