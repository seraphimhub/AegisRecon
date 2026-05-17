from aegis.analyzers.javascript import JavaScriptAnalyzer


def test_javascript_analyzer_finds_routes() -> None:
    result = JavaScriptAnalyzer().analyze("fetch('/api/users'); const ws='wss://example.com/ws'")
    assert "/api/users" in result.api_routes
    assert "wss://example.com/ws" in result.websockets
