from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from agent import api


@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", "/cost-analysis"),
        ("POST", "/recommendations"),
        ("POST", "/threshold-recommendations"),
        ("POST", "/alternatives/evaluate"),
        ("GET", "/cost-analysis/example"),
        ("GET", "/recommendations/example"),
    ],
)
def test_protected_routes_reject_missing_and_wrong_keys(method, path, api_headers, monkeypatch):
    build_service = Mock()
    read_saved = Mock()
    monkeypatch.setattr(api, "_build_service", build_service)
    monkeypatch.setattr(api, "ConfigService", read_saved)
    with TestClient(api.app) as client:
        assert client.request(method, path).status_code == 401
        assert client.request(method, path, headers={"X-API-Key": "wrong"}).status_code == 401
    build_service.assert_not_called()
    read_saved.assert_not_called()


def test_missing_server_key_fails_closed(monkeypatch):
    monkeypatch.delenv("COST_ANALYZER_API_KEY", raising=False)
    with TestClient(api.app) as client:
        assert client.get("/health").status_code == 200
        assert client.post("/cost-analysis", json={}).status_code == 503


def test_post_limit_is_shared_and_recovers(api_headers, monkeypatch):
    clock = Mock(return_value=100.0)
    monkeypatch.setattr(api, "monotonic", clock)
    service = Mock()
    service.evaluate.return_value = {"status": "evaluated"}
    workflow = Mock()
    monkeypatch.setitem(api.app.dependency_overrides, api.get_service, lambda: service)
    monkeypatch.setitem(api.app.dependency_overrides, api.get_cost_workflow, workflow)
    with TestClient(api.app, headers=api_headers) as client:
        body = {"alternative_id": "test"}
        for _ in range(10):
            assert client.post("/alternatives/evaluate", json=body).status_code == 200
        throttled = client.post("/cost-analysis", json={})
        assert throttled.status_code == 429
        assert throttled.headers["Retry-After"] == "60"
        workflow.assert_not_called()
        clock.return_value = 160.0
        assert client.post("/alternatives/evaluate", json=body).status_code == 200


@pytest.mark.parametrize("path,dependency,handler", [
    ("/cost-analysis", api.get_cost_workflow, "analyze"),
    ("/threshold-recommendations", api.get_service, "run"),
])
def test_long_date_range_rejected_before_execution(path, dependency, handler, api_headers, monkeypatch):
    service = Mock()
    monkeypatch.setitem(api.app.dependency_overrides, dependency, lambda: service)
    with TestClient(api.app, headers=api_headers) as client:
        response = client.post(path, json={"start_date": "2025-01-01", "end_date": "2025-04-05"})
    assert response.status_code == 422
    assert "93 days" in response.text
    getattr(service, handler).assert_not_called()
