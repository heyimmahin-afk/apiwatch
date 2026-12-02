import httpx

from apiwatch.checker import check_endpoint


def test_successful_check(monkeypatch):
    class Response:
        status_code = 200

    monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: Response())
    result = check_endpoint({"url": "https://example.com", "timeout": 5,
                             "expected_status": 200})
    assert result["success"] is True
    assert result["status_code"] == 200


def test_unexpected_status(monkeypatch):
    class Response:
        status_code = 503

    monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: Response())
    result = check_endpoint({"url": "https://example.com", "timeout": 5,
                             "expected_status": 200})
    assert result["success"] is False
    assert "Expected HTTP 200" in result["error"]


def test_timeout(monkeypatch):
    def fail(*args, **kwargs):
        raise httpx.TimeoutException("slow")

    monkeypatch.setattr(httpx, "get", fail)
    result = check_endpoint({"url": "https://example.com", "timeout": 0.1,
                             "expected_status": 200})
    assert result["success"] is False
    assert result["error"] == "Request timed out"
