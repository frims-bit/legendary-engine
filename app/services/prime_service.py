from math import isqrt


def is_prime(number: int) -> bool:
    """Retourne True si number est un nombre premier."""
    if number < 2:
        return False
    if number in (2, 3):
        return True
    if number % 2 == 0:
        return False
    for divisor in range(3, isqrt(number) + 1, 2):
        if number % divisor == 0:
            return False
    return True


def check_primes(numbers: list[int]) -> list[dict[str, int | bool]]:
    return [{"number": number, "is_prime": is_prime(number)} for number in numbers]
