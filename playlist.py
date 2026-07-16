"""User personal playlists."""
from MusicBot.database.mongo import mongo


async def add_track(user_id: int, track: dict) -> None:
    await mongo.playlists.update_one(
        {"user_id": user_id},
        {"$push": {"tracks": track}},
        upsert=True,
    )


async def get_playlist(user_id: int) -> list[dict]:
    doc = await mongo.playlists.find_one({"user_id": user_id})
    return doc["tracks"] if doc and "tracks" in doc else []


async def clear_playlist(user_id: int) -> None:
    await mongo.playlists.update_one(
        {"user_id": user_id}, {"$set": {"tracks": []}}, upsert=True
    )


async def remove_track(user_id: int, index: int) -> bool:
    tracks = await get_playlist(user_id)
    if 0 <= index < len(tracks):
        tracks.pop(index)
        await mongo.playlists.update_one(
            {"user_id": user_id}, {"$set": {"tracks": tracks}}
        )
        return True
    return False
