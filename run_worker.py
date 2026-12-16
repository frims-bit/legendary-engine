from rq import Queue, Worker

from app.config import settings
from app.redis_connection import get_redis_connection


if __name__ == "__main__":
    connection = get_redis_connection()
    worker = Worker([Queue(settings.queue_name, connection=connection)], connection=connection)
    worker.work()
