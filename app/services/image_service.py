from pathlib import Path
from uuid import uuid4

from PIL import Image, UnidentifiedImageError

from ..config import settings


class InvalidImageError(ValueError):
    pass


def resize_image(source_path: str, output_dir: str | Path | None = None) -> dict[str, str | int]:
    source = Path(source_path)
    destination_dir = Path(output_dir) if output_dir else settings.processed_dir
    if not source.is_file():
        raise InvalidImageError("Le fichier image est introuvable.")
    try:
        with Image.open(source) as image:
            image.verify()
        with Image.open(source) as image:
            image.load()
            image.thumbnail((settings.max_image_width, settings.max_image_height), Image.Resampling.LANCZOS)
            suffix = source.suffix.lower() if source.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} else ".png"
            output_name = f"{uuid4().hex}{suffix}"
            destination_dir.mkdir(parents=True, exist_ok=True)
            destination = destination_dir / output_name
            if suffix in {".jpg", ".jpeg"} and image.mode in {"RGBA", "LA", "P"}:
                image = image.convert("RGB")
            image.save(destination)
            return {"filename": output_name, "width": image.width, "height": image.height}
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("Le fichier fourni n'est pas une image valide.") from exc
