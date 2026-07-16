"""
Compose a nice song thumbnail (YT cover + title strip).
"""
import os
import asyncio
import aiohttp
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from config import Config


async def _download(url: str, path: str):
    async with aiohttp.ClientSession() as s:
        async with s.get(url) as r:
            if r.status != 200:
                return None
            with open(path, "wb") as f:
                f.write(await r.read())
    return path


def _make(base_path: str, out_path: str, title: str, uploader: str, requested_by: str):
    img = Image.open(base_path).convert("RGB")
    img = img.resize((1280, 720))
    blur = img.filter(ImageFilter.GaussianBlur(20))
    canvas = Image.new("RGB", (1280, 720), (0, 0, 0))
    canvas.paste(blur, (0, 0))

    cover = img.resize((360, 360))
    canvas.paste(cover, (60, 180))

    draw = ImageDraw.Draw(canvas)
    try:
        font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
        font_mid = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    except OSError:
        font_big = ImageFont.load_default()
        font_mid = ImageFont.load_default()

    draw.text((460, 210), "🎵 NOW PLAYING", fill=(255, 200, 0), font=font_mid)
    draw.text((460, 260), title[:38], fill=(255, 255, 255), font=font_big)
    draw.text((460, 340), f"by {uploader[:32]}", fill=(200, 200, 200), font=font_mid)
    draw.text((460, 400), f"Requested by {requested_by[:32]}", fill=(180, 180, 180), font=font_mid)

    canvas.save(out_path, "JPEG", quality=90)
    return out_path


async def get_thumb(video_id: str, thumb_url: str, title: str, uploader: str, requested_by: str) -> str | None:
    if not thumb_url:
        return None
    base = os.path.join(Config.CACHE_DIR, f"{video_id}_raw.jpg")
    out = os.path.join(Config.CACHE_DIR, f"{video_id}_card.jpg")
    if os.path.exists(out):
        return out
    got = await _download(thumb_url, base)
    if not got:
        return None
    return await asyncio.to_thread(_make, base, out, title, uploader, requested_by)
