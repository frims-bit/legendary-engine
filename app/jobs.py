from .services.image_service import resize_image
from .services.prime_service import check_primes


def process_image(source_path: str) -> dict:
    return resize_image(source_path)


def process_primes(numbers: list[int]) -> list[dict]:
    return check_primes(numbers)
