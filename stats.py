"""Statistics – total plays, chats, users."""
from MusicBot.database.mongo import mongo


async def add_served_chat(chat_id: int):
    await mongo.served_chats.update_one(
        {"chat_id": chat_id}, {"$set": {"chat_id": chat_id}}, upsert=True
    )


async def add_served_user(user_id: int):
    await mongo.served_users.update_one(
        {"user_id": user_id}, {"$set": {"user_id": user_id}}, upsert=True
    )


async def count_chats() -> int:
    return await mongo.served_chats.count_documents({})


async def count_users() -> int:
    return await mongo.served_users.count_documents({})


async def inc_plays(chat_id: int, delta: int = 1):
    await mongo.stats.update_one(
        {"chat_id": chat_id},
        {"$inc": {"plays": delta}},
        upsert=True,
    )


async def total_plays() -> int:
    total = 0
    async for d in mongo.stats.find({}):
        total += d.get("plays", 0)
    return total


async def get_served_chats() -> list[int]:
    return [d["chat_id"] async for d in mongo.served_chats.find({})]


async def get_served_users() -> list[int]:
    return [d["user_id"] async for d in mongo.served_users.find({})]
