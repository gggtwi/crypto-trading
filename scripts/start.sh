#!/bin/bash
# Crypto Trading Bot 启动脚本

set -e

cd /home/cxin/.openclaw/workspace-task-worker-1/crypto-trading

case "$1" in
    start)
        echo "Starting Crypto Trading Bot..."
        python3 -m src.main --daemon --paper
        ;;
    stop)
        echo "Stopping Crypto Trading Bot..."
        python3 -m src.main --stop
        ;;
    status)
        python3 -m src.main --status
        ;;
    live)
        echo "⚠️  Starting in LIVE mode..."
        python3 -m src.main --daemon --live
        ;;
    *)
        echo "Usage: $0 {start|stop|status|live}"
        exit 1
        ;;
esac
