from src.api.rate_limit import RateLimiter


def test_allows_requests_under_the_limit():
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    assert limiter.check("1.2.3.4") is True
    assert limiter.check("1.2.3.4") is True
    assert limiter.check("1.2.3.4") is True


def test_blocks_requests_over_the_limit():
    limiter = RateLimiter(max_requests=2, window_seconds=60)

    assert limiter.check("1.2.3.4") is True
    assert limiter.check("1.2.3.4") is True
    assert limiter.check("1.2.3.4") is False


def test_tracks_clients_independently():
    limiter = RateLimiter(max_requests=1, window_seconds=60)

    assert limiter.check("1.2.3.4") is True
    assert limiter.check("5.6.7.8") is True
    assert limiter.check("1.2.3.4") is False


def test_old_requests_expire_out_of_the_window():
    limiter = RateLimiter(max_requests=1, window_seconds=0.05)

    assert limiter.check("1.2.3.4") is True
    assert limiter.check("1.2.3.4") is False

    import time

    time.sleep(0.1)
    assert limiter.check("1.2.3.4") is True
