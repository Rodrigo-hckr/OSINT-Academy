import redis.asyncio as aioredis
from config import settings

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis


async def set_refresh_token(user_id: str, token: str, expire_days: int = 7):
    r = await get_redis()
    await r.setex(
        f"refresh:{user_id}",
        expire_days * 86400,
        token,
    )


async def get_refresh_token(user_id: str) -> str | None:
    r = await get_redis()
    return await r.get(f"refresh:{user_id}")


async def delete_refresh_token(user_id: str):
    r = await get_redis()
    await r.delete(f"refresh:{user_id}")


async def cache_set(key: str, value: str, ttl: int = 300):
    r = await get_redis()
    await r.setex(key, ttl, value)


async def cache_get(key: str) -> str | None:
    r = await get_redis()
    return await r.get(key)
