from PIL import Image
import pytest

from app.services.image_service import InvalidImageError, resize_image


def test_resize_image(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (1600, 1200), "red").save(source)
    result = resize_image(str(source), tmp_path / "out")
    assert result["width"] <= 800 and result["height"] <= 600
    assert (tmp_path / "out" / result["filename"]).is_file()


def test_invalid_image(tmp_path):
    source = tmp_path / "bad.png"
    source.write_text("not an image")
    with pytest.raises(InvalidImageError):
        resize_image(str(source), tmp_path / "out")
