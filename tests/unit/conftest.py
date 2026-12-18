from collections import deque

import pytest


@pytest.fixture
def api_headers(monkeypatch):
    from agent import api

    key = "test-only-api-key"
    monkeypatch.setenv("COST_ANALYZER_API_KEY", key)
    monkeypatch.setattr(api, "_recent_aws_requests", deque())
    return {"X-API-Key": key}
