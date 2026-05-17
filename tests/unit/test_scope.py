from aegis.crawler.scope import Scope


def test_scope_allows_subdomains() -> None:
    scope = Scope.from_target("example.com")
    assert scope.contains("https://www.example.com/path")


def test_scope_blocks_other_domains() -> None:
    scope = Scope.from_target("example.com")
    assert not scope.contains("https://example.net")
