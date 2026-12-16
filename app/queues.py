from rq import Queue

from .config import settings
from .redis_connection import get_redis_connection


def get_queue() -> Queue:
    return Queue(settings.queue_name, connection=get_redis_connection(), default_timeout=300)
