#!/usr/bin/env python3
"""
Crypto Trading Tool - Main Entry Point

Usage:
    python -m src.main [options]
    
Options:
    --daemon      Run as background daemon
    --stop        Stop the daemon
    --status      Show daemon status
    --paper       Paper trading mode (default)
    --live        Live trading mode (dangerous!)
"""

import os
import sys
import signal
import asyncio
import argparse
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import load_config
from src.bot.trading_bot import TradingBot
from src.notify.feishu import FeishuNotifier


class DaemonManager:
    """守护进程管理器"""
    
    PID_FILE = Path(__file__).parent.parent / "data" / "crypto_trading.pid"
    LOG_FILE = Path(__file__).parent.parent / "data" / "crypto_trading.log"
    
    def __init__(self):
        self.bot = None
        self.running = False
    
    def start(self, paper_mode: bool = True):
        """启动守护进程"""
        if self.is_running():
            print("❌ 服务已在运行中")
            return False
        
        print(f"🚀 启动 Crypto Trading Bot ({'Paper' if paper_mode else 'Live'} 模式)...")
        
        # 创建 PID 文件
        self.PID_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.PID_FILE.write_text(str(os.getpid()))
        
        self.running = True
        
        # 设置信号处理
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)
        
        try:
            # 加载配置
            config = load_config()
            
            # 初始化 Bot
            self.bot = TradingBot(paper_mode=paper_mode)
            
            # 发送启动通知
            self._notify_startup(paper_mode)
            
            # 运行主循环
            asyncio.run(self._run_loop())
            
        except Exception as e:
            self._log(f"Error: {e}")
            self._cleanup()
            raise
    
    def stop(self):
        """停止守护进程"""
        if not self.is_running():
            print("❌ 服务未运行")
            return False
        
        pid = int(self.PID_FILE.read_text())
        try:
            os.kill(pid, signal.SIGTERM)
            print("✅ 已发送停止信号")
            self.PID_FILE.unlink(missing_ok=True)
            return True
        except ProcessLookupError:
            print("❌ 进程不存在")
            self.PID_FILE.unlink(missing_ok=True)
            return False
    
    def status(self):
        """检查服务状态"""
        if not self.is_running():
            return {"running": False, "pid": None}
        
        pid = int(self.PID_FILE.read_text())
        
        # 读取最后日志
        last_log = None
        if self.LOG_FILE.exists():
            lines = self.LOG_FILE.read_text().strip().split("\n")
            if lines:
                last_log = lines[-1]
        
        return {
            "running": True,
            "pid": pid,
            "last_log": last_log,
            "uptime": self._get_uptime(pid)
        }
    
    def is_running(self) -> bool:
        """检查是否运行中"""
        if not self.PID_FILE.exists():
            return False
        
        try:
            pid = int(self.PID_FILE.read_text())
            os.kill(pid, 0)  # Check if process exists
            return True
        except (ValueError, ProcessLookupError):
            return False
    
    def _handle_signal(self, signum, frame):
        """处理停止信号"""
        self._log(f"Received signal {signum}, shutting down...")
        self.running = False
    
    async def _run_loop(self):
        """主运行循环"""
        self._log("Bot started")
        
        while self.running:
            try:
                # 执行策略检查
                if self.bot:
                    await self.bot.run_once()
                
                # 每 60 秒检查一次
                await asyncio.sleep(60)
                
            except Exception as e:
                self._log(f"Loop error: {e}")
                await asyncio.sleep(10)  # 错误后等待
        
        self._cleanup()
        self._log("Bot stopped")
    
    def _cleanup(self):
        """清理资源"""
        self.PID_FILE.unlink(missing_ok=True)
        if self.bot:
            self.bot.stop()
    
    def _notify_startup(self, paper_mode: bool):
        """发送启动通知"""
        config = load_config()
        if hasattr(config, 'notification') and config.notification.feishu_webhook:
            notifier = FeishuNotifier(config.notification.feishu_webhook)
            mode = "📝 Paper Trading" if paper_mode else "⚠️ Live Trading"
            notifier.send_message(f"🚀 Crypto Trading Bot 已启动\n模式: {mode}")
    
    def _log(self, message: str):
        """写入日志"""
        timestamp = datetime.now().isoformat()
        log_line = f"[{timestamp}] {message}\n"
        
        self.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(self.LOG_FILE, "a") as f:
            f.write(log_line)
        
        print(log_line.strip())
    
    def _get_uptime(self, pid: int) -> str:
        """获取运行时间"""
        try:
            import psutil
            p = psutil.Process(pid)
            import datetime as dt
            uptime = dt.datetime.now() - dt.datetime.fromtimestamp(p.create_time())
            return str(uptime).split(".")[0]
        except:
            return "unknown"


def main():
    parser = argparse.ArgumentParser(description="Crypto Trading Bot")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon")
    parser.add_argument("--stop", action="store_true", help="Stop daemon")
    parser.add_argument("--status", action="store_true", help="Show status")
    parser.add_argument("--paper", action="store_true", default=True, help="Paper trading")
    parser.add_argument("--live", action="store_true", help="Live trading (dangerous!)")
    
    args = parser.parse_args()
    
    manager = DaemonManager()
    
    if args.stop:
        manager.stop()
    elif args.status:
        status = manager.status()
        print(json.dumps(status, indent=2))
    else:
        if args.live:
            confirm = input("⚠️  确定要使用真实交易模式吗？(yes/no): ")
            if confirm.lower() != "yes":
                print("已取消")
                return
            paper_mode = False
        else:
            paper_mode = True
        
        manager.start(paper_mode=paper_mode)


if __name__ == "__main__":
    main()
