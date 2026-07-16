"""Per-chat settings + global switches."""
from MusicBot.database.mongo import mongo


DEFAULTS = {
    "admin_only": False,   # only admins can queue music
    "play_type": "everyone",
}


async def get_settings(chat_id: int) -> dict:
    doc = await mongo.settings.find_one({"chat_id": chat_id})
    if not doc:
        return DEFAULTS.copy()
    merged = DEFAULTS.copy()
    merged.update({k: v for k, v in doc.items() if k in DEFAULTS})
    return merged


async def set_setting(chat_id: int, key: str, value) -> None:
    if key not in DEFAULTS:
        raise KeyError(key)
    await mongo.settings.update_one(
        {"chat_id": chat_id},
        {"$set": {"chat_id": chat_id, key: value}},
        upsert=True,
    )


# ---------- global (bot-wide) ----------
GLOBAL_KEY = "_global"


async def get_global(key: str, default=None):
    doc = await mongo.settings.find_one({"chat_id": GLOBAL_KEY})
    return (doc or {}).get(key, default)


async def set_global(key: str, value):
    await mongo.settings.update_one(
        {"chat_id": GLOBAL_KEY},
        {"$set": {key: value}},
        upsert=True,
    )
