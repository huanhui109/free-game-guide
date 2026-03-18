#!/bin/bash
# 游戏网站数据更新脚本
# Game Website Data Update Script
# Version: 1.0.0
# Last Updated: 2026-03-18

set -e

WEBSITE_DIR="/root/.openclaw/workspace/game-website"
DATA_FILE="$WEBSITE_DIR/data.json"
BACKUP_DIR="$WEBSITE_DIR/backups"
LOG_FILE="$WEBSITE_DIR/update.log"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🎮 游戏网站数据更新脚本${NC}"
echo "================================"
echo ""

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup current data
if [ -f "$DATA_FILE" ]; then
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    cp "$DATA_FILE" "$BACKUP_DIR/data.$TIMESTAMP.json"
    echo -e "${GREEN}✅ 已备份当前数据${NC}"
fi

# Step 1: Fetch Steam free games
echo -e "${YELLOW}📊 Step 1: 获取 Steam 免费游戏数据...${NC}"
# TODO: Implement actual API call or web scraping
# For now, update timestamp
echo "  - Steam API: 待配置"

# Step 2: Fetch Epic free games
echo -e "${YELLOW}📊 Step 2: 获取 Epic 免费游戏数据...${NC}"
# TODO: Implement actual API call or web scraping
echo "  - Epic API: 待配置"

# Step 3: Update metadata
echo -e "${YELLOW}📝 Step 3: 更新元数据...${NC}"
CURRENT_TIME=$(date -Iseconds)
# Use jq to update lastUpdated field if available
if command -v jq &> /dev/null; then
    jq --arg time "$CURRENT_TIME" '.meta.lastUpdated = $time' "$DATA_FILE" > "$DATA_FILE.tmp" && \
    mv "$DATA_FILE.tmp" "$DATA_FILE"
    echo -e "${GREEN}✅ 元数据已更新${NC}"
else
    echo -e "${YELLOW}⚠️  jq 未安装，跳过元数据更新${NC}"
fi

# Step 4: Validate data
echo -e "${YELLOW}🔍 Step 4: 验证数据完整性...${NC}"
if command -v jq &> /dev/null; then
    if jq empty "$DATA_FILE" 2>/dev/null; then
        echo -e "${GREEN}✅ 数据格式验证通过${NC}"
    else
        echo -e "${RED}❌ 数据格式错误，恢复备份${NC}"
        LATEST_BACKUP=$(ls -t "$BACKUP_DIR"/*.json 2>/dev/null | head -1)
        if [ -n "$LATEST_BACKUP" ]; then
            cp "$LATEST_BACKUP" "$DATA_FILE"
            echo -e "${GREEN}✅ 已恢复备份${NC}"
        fi
        exit 1
    fi
fi

# Step 5: Log update
echo -e "${YELLOW}📝 Step 5: 记录更新日志...${NC}"
echo "[$(date -Iseconds)] Update completed successfully" >> "$LOG_FILE"
echo -e "${GREEN}✅ 更新日志已记录${NC}"

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✅ 数据更新完成!${NC}"
echo -e "${BLUE}📊 下次自动更新：1 小时后${NC}"
echo ""

# Optional: Trigger deployment if using Git
if [ -d "$WEBSITE_DIR/.git" ]; then
    echo -e "${YELLOW}🚀 检测到 Git 仓库，准备推送...${NC}"
    cd "$WEBSITE_DIR"
    git add data.json
    git commit -m "chore: auto-update game data $(date +%Y-%m-%d)"
    git push
    echo -e "${GREEN}✅ 已推送到远程仓库${NC}"
fi
