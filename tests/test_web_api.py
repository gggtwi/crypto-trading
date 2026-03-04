import pytest
from fastapi.testclient import TestClient
from src.web.api import app

class TestWebAPI:
    """测试 Web API"""
    
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_get_status(self, client):
        """测试获取状态"""
        response = client.get("/api/status")
        assert response.status_code == 200
        data = response.json()
        assert "running" in data
    
    def test_get_prices(self, client):
        """测试获取价格"""
        response = client.get("/api/prices")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
    
    def test_get_positions(self, client):
        """测试获取持仓"""
        response = client.get("/api/positions")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_trades(self, client):
        """测试获取交易历史"""
        response = client.get("/api/trades")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_strategies(self, client):
        """测试获取策略列表"""
        response = client.get("/api/strategies")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_metrics(self, client):
        """测试获取指标"""
        response = client.get("/api/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "trade_count" in data
    
    def test_start_bot(self, client):
        """测试启动机器人"""
        response = client.post("/api/bot/start")
        assert response.status_code == 200
        assert response.json()["success"] == True
    
    def test_stop_bot(self, client):
        """测试停止机器人"""
        response = client.post("/api/bot/stop")
        assert response.status_code == 200
        assert response.json()["success"] == True
    
    def test_get_logs(self, client):
        """测试获取日志"""
        response = client.get("/api/logs?limit=10")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
