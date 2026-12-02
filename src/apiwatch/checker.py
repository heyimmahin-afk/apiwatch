from __future__ import annotations

import time
from typing import Any

import httpx


def check_endpoint(endpoint: dict[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        response = httpx.get(
            endpoint["url"], timeout=endpoint["timeout"], follow_redirects=True,
            headers={"User-Agent": "APIWatch/0.1.0"},
        )
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        expected = endpoint["expected_status"]
        ok = response.status_code == expected
        return {
            "success": ok, "status_code": response.status_code,
            "response_ms": elapsed,
            "error": None if ok else f"Expected HTTP {expected}, got {response.status_code}",
        }
    except httpx.TimeoutException:
        error = "Request timed out"
    except httpx.RequestError as exc:
        error = str(exc)[:300]
    return {
        "success": False, "status_code": None,
        "response_ms": round((time.perf_counter() - started) * 1000, 2),
        "error": error,
    }
