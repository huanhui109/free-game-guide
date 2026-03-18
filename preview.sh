#!/bin/bash
# 本地预览服务器
# 用于在本地测试游戏网站

WEBSITE_DIR="/root/.openclaw/workspace/game-website"
PORT=${1:-8080}

echo "🎮 启动本地预览服务器..."
echo "📁 目录：$WEBSITE_DIR"
echo "🌐 地址：http://localhost:$PORT"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

cd "$WEBSITE_DIR"
python3 -m http.server $PORT
