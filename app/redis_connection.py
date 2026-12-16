from redis import Redis

from .config import settings


def get_redis_connection() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=False)
