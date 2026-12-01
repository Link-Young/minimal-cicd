"""单元测试：Flask 自带 test_client，不需要真正启动服务。"""
from app import app


def test_index_returns_message():
    resp = app.test_client().get("/")
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "CI/CD Demo is running!"


def test_health_returns_ok():
    resp = app.test_client().get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"
