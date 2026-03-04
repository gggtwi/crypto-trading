"""
Web API - FastAPI 管理界面

提供:
- 状态查询
- 价格查询
- 持仓管理
- 交易历史
- 策略管理
- 机器人控制
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

app = FastAPI(
    title="Crypto Trading API",
    description="Cryptocurrency trading management interface",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 模拟数据存储
_bot_state = {
    "running": False,
    "paper_mode": True,
    "start_time": None
}

_positions: List[Dict] = []
_trades: List[Dict] = []
_strategies: List[Dict] = [
    {"id": "1", "name": "SMA Cross", "symbol": "BTCUSDT", "enabled": True},
    {"id": "2", "name": "RSI Strategy", "symbol": "ETHUSDT", "enabled": False}
]


class TradeRequest(BaseModel):
    symbol: str
    side: str
    amount: float


class StrategyRequest(BaseModel):
    name: str
    symbol: str
    config: Optional[Dict[str, Any]] = None


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/status")
async def get_status():
    """获取机器人状态"""
    return {
        "running": _bot_state["running"],
        "paper_mode": _bot_state["paper_mode"],
        "start_time": _bot_state["start_time"],
        "uptime": None
    }


@app.get("/api/prices")
async def get_prices(symbols: Optional[str] = None):
    """获取价格"""
    # 模拟价格数据
    prices = {
        "BTCUSDT": {"price": 50000.0, "change_24h": 2.5},
        "ETHUSDT": {"price": 3000.0, "change_24h": 1.8},
        "BNBUSDT": {"price": 400.0, "change_24h": -0.5}
    }
    
    if symbols:
        symbol_list = symbols.split(",")
        prices = {k: v for k, v in prices.items() if k in symbol_list}
    
    return prices


@app.get("/api/positions")
async def get_positions():
    """获取持仓"""
    return _positions


@app.get("/api/trades")
async def get_trades(limit: int = Query(50, le=100)):
    """获取交易历史"""
    return _trades[-limit:]


@app.post("/api/trades")
async def create_trade(trade: TradeRequest):
    """创建交易"""
    new_trade = {
        "id": str(len(_trades) + 1),
        "symbol": trade.symbol,
        "side": trade.side,
        "amount": trade.amount,
        "price": 50000.0,  # 模拟价格
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    _trades.append(new_trade)
    return {"success": True, "trade": new_trade}


@app.get("/api/strategies")
async def get_strategies():
    """获取策略列表"""
    return _strategies


@app.post("/api/strategies")
async def create_strategy(strategy: StrategyRequest):
    """创建策略"""
    new_strategy = {
        "id": str(len(_strategies) + 1),
        "name": strategy.name,
        "symbol": strategy.symbol,
        "config": strategy.config or {},
        "enabled": True
    }
    _strategies.append(new_strategy)
    return {"success": True, "strategy": new_strategy}


@app.put("/api/strategies/{strategy_id}")
async def update_strategy(strategy_id: str, enabled: bool):
    """更新策略状态"""
    for s in _strategies:
        if s["id"] == strategy_id:
            s["enabled"] = enabled
            return {"success": True, "strategy": s}
    raise HTTPException(status_code=404, detail="Strategy not found")


@app.delete("/api/strategies/{strategy_id}")
async def delete_strategy(strategy_id: str):
    """删除策略"""
    global _strategies
    _strategies = [s for s in _strategies if s["id"] != strategy_id]
    return {"success": True}


@app.get("/api/metrics")
async def get_metrics():
    """获取性能指标"""
    return {
        "trade_count": len(_trades),
        "total_pnl": 150.0,
        "win_rate": 0.65,
        "win_count": 13,
        "loss_count": 7,
        "signals": {"buy": 10, "sell": 8}
    }


@app.post("/api/bot/start")
async def start_bot(paper_mode: bool = True):
    """启动机器人"""
    _bot_state["running"] = True
    _bot_state["paper_mode"] = paper_mode
    _bot_state["start_time"] = datetime.now().isoformat()
    return {"success": True, "message": "Bot started"}


@app.post("/api/bot/stop")
async def stop_bot():
    """停止机器人"""
    _bot_state["running"] = False
    return {"success": True, "message": "Bot stopped"}


@app.get("/api/logs")
async def get_logs(limit: int = Query(100, le=500)):
    """获取日志"""
    # 模拟日志
    logs = [
        {
            "timestamp": datetime.now().isoformat(),
            "level": "INFO",
            "message": "Bot started in paper mode"
        }
    ]
    return logs * min(limit, 10)


# Prometheus metrics endpoint
@app.get("/metrics")
async def prometheus_metrics():
    """Prometheus 格式指标"""
    return f"""# HELP crypto_trading_trade_count Total number of trades
# TYPE crypto_trading_trade_count counter
crypto_trading_trade_count {len(_trades)}

# HELP crypto_trading_bot_running Bot running status
# TYPE crypto_trading_bot_running gauge
crypto_trading_bot_running {1 if _bot_state['running'] else 0}
"""
