from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    """Configuration légère basée sur les variables d'environnement."""

    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    queue_name = os.getenv("QUEUE_NAME", "tasks")
    upload_dir = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads"))
    processed_dir = Path(os.getenv("PROCESSED_DIR", BASE_DIR / "processed"))
    max_upload_size = int(os.getenv("MAX_UPLOAD_SIZE", 10 * 1024 * 1024))
    max_image_width = int(os.getenv("MAX_IMAGE_WIDTH", 800))
    max_image_height = int(os.getenv("MAX_IMAGE_HEIGHT", 600))
    task_history_limit = int(os.getenv("TASK_HISTORY_LIMIT", 100))


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.processed_dir.mkdir(parents=True, exist_ok=True)
