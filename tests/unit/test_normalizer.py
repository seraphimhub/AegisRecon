from aegis.crawler.normalizer import normalize_url


def test_normalize_url_removes_tracking_and_fragment() -> None:
    assert normalize_url("/a?utm_source=x&b=2#frag", "https://Example.com") == "https://example.com/a?b=2"
