import hashlib

import httpx2
from nonebot import logger
from nonebot_plugin_alconna import UniMessage
from pydantic import BaseModel, ConfigDict

from src.service.cache import get_cache

API = "https://api.guiguiya.com/api/60s?type=json"


class _CachedImage(BaseModel):
    model_config = ConfigDict(ser_json_bytes="base64", val_json_bytes="base64")

    etag: str
    content: bytes


image_cache = get_cache("read_60s:cached_image", _CachedImage)


async def _fetch_image(client: httpx2.AsyncClient, image_url: str) -> bytes:
    key = hashlib.sha256(image_url.encode()).hexdigest()[:16]
    try:
        cached = await image_cache.get(key)
    except Exception as exc:
        logger.warning(f"Read60s cache read failed: {type(exc).__name__}")
        cached = None

    headers = {"If-None-Match": cached.etag} if cached else {}
    response = await client.get(image_url, headers=headers, timeout=10)
    if response.status_code == 304 and cached is not None:
        return cached.content
    response.raise_for_status()

    try:
        if etag := response.headers.get("ETag"):
            entry = _CachedImage(etag=etag, content=response.content)
            await image_cache.set(key, entry)
        elif cached is not None:
            await image_cache.delete(key)
    except Exception as exc:
        logger.warning(f"Read60s cache update failed: {type(exc).__name__}")
    return response.content


async def get_read60s_msg() -> UniMessage:
    try:
        async with httpx2.AsyncClient() as client:
            api_resp = await client.get(API, timeout=10)
            api_resp.raise_for_status()
            image_url = api_resp.json()["data"]["imageUrl"]
            image = await _fetch_image(client, image_url)
        return UniMessage.text("今日60S读世界已送达\n").image(raw=image)
    except Exception as exc:
        logger.error(f"Read60s fetch failed: {type(exc).__name__}")
        return UniMessage.text("今日60S读世界获取失败!")


__all__ = ["get_read60s_msg"]
