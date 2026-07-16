"""
Utility to generate a Pyrogram STRING_SESSION for the assistant account.
Run:   python3 -m MusicBot.session
"""
import asyncio
from pyrogram import Client


async def main() -> None:
    print("=== Pyrogram String Session Generator ===")
    api_id = int(input("API_ID: ").strip())
    api_hash = input("API_HASH: ").strip()

    async with Client(":memory:", api_id=api_id, api_hash=api_hash, in_memory=True) as app_:
        session = await app_.export_session_string()
        me = await app_.get_me()
        print("\n---------- STRING_SESSION ----------")
        print(session)
        print("------------------------------------")
        print(f"Logged in as: {me.first_name} (@{me.username})  id={me.id}")


if __name__ == "__main__":
    asyncio.run(main())
