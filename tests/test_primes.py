from app.services.prime_service import check_primes, is_prime


def test_prime_values():
    assert [is_prime(n) for n in [-2, 0, 1, 2, 3, 4, 97]] == [False, False, False, True, True, False, True]


def test_prime_batch():
    assert check_primes([2, 9]) == [{"number": 2, "is_prime": True}, {"number": 9, "is_prime": False}]
