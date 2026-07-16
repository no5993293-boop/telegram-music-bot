"""
PyTgCalls wrapper – handles streaming, queue advancement, reconnection.
"""
import asyncio
import logging
from typing import Dict, List, Optional

from pytgcalls import PyTgCalls
from pytgcalls.exceptions import NoActiveGroupCall
from pytgcalls.types import MediaStream, AudioQuality
from pytgcalls.types.stream import StreamAudioEnded

from config import Config

LOGGER = logging.getLogger(__name__)


class Queue:
    """Per-chat queue item container."""

    def __init__(self):
        self.items: List[dict] = []
        self.loop: bool = False       # loop current song
        self.volume: int = 100

    def add(self, item: dict):
        self.items.append(item)

    def pop_next(self) -> Optional[dict]:
        if not self.items:
            return None
        if self.loop:
            return self.items[0]
        # remove finished song at index 0
        self.items.pop(0)
        return self.items[0] if self.items else None

    def current(self) -> Optional[dict]:
        return self.items[0] if self.items else None

    def clear(self):
        self.items.clear()


class CallsClient:
    def __init__(self, userbot):
        self.userbot = userbot
        self.pytgcalls = PyTgCalls(userbot)
        self.queues: Dict[int, Queue] = {}

    # ---------- lifecycle ----------
    async def start(self):
        await self.pytgcalls.start()
        self._register_handlers()
        LOGGER.info("PyTgCalls started")

    async def stop(self):
        try:
            await self.pytgcalls.stop()
        except Exception:
            pass

    # ---------- queue ----------
    def q(self, chat_id: int) -> Queue:
        return self.queues.setdefault(chat_id, Queue())

    # ---------- streaming ----------
    async def join_and_play(self, chat_id: int, file_or_url: str):
        stream = MediaStream(
            file_or_url,
            audio_parameters=AudioQuality.HIGH,
            video_flags=MediaStream.Flags.IGNORE,
        )
        await self.pytgcalls.play(chat_id, stream)

    async def pause(self, chat_id: int):
        await self.pytgcalls.pause_stream(chat_id)

    async def resume(self, chat_id: int):
        await self.pytgcalls.resume_stream(chat_id)

    async def leave(self, chat_id: int):
        try:
            await self.pytgcalls.leave_call(chat_id)
        except NoActiveGroupCall:
            pass
        self.q(chat_id).clear()

    async def change_volume(self, chat_id: int, volume: int):
        volume = max(1, min(200, int(volume)))
        await self.pytgcalls.change_volume_call(chat_id, volume)
        self.q(chat_id).volume = volume

    # ---------- skip / next ----------
    async def skip(self, chat_id: int) -> Optional[dict]:
        queue = self.q(chat_id)
        nxt = queue.pop_next()
        if not nxt:
            await self.leave(chat_id)
            return None
        await self.join_and_play(chat_id, nxt["file"])
        return nxt

    # ---------- events ----------
    def _register_handlers(self):
        pytgcalls = self.pytgcalls

        @pytgcalls.on_update()
        async def _on_update(_, update):
            if isinstance(update, StreamAudioEnded):
                chat_id = update.chat_id
                try:
                    await self.skip(chat_id)
                except Exception as e:
                    LOGGER.exception(f"Auto-next failed for {chat_id}: {e}")
                    await asyncio.sleep(2)
                    try:
                        await self.skip(chat_id)
                    except Exception:
                        pass
