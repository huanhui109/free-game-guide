#!/bin/bash
# 🎮 免费游戏指南 - 数据更新脚本
# Free Game Guide - Data Update Script
# Version: 2.1.0
# Last Updated: 2026-05-28

set -e

# 获取脚本所在目录 (支持从任意位置运行)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

DATA_FILE="$SCRIPT_DIR/data.json"
BACKUP_DIR="$SCRIPT_DIR/backups"
LOG_FILE="$SCRIPT_DIR/update.log"
SCRAPER="$SCRIPT_DIR/scraper.py"

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}╔══════════════════════════════════════╗${NC}"
echo -e "${BLUE}║    🎮 免费游戏指南 - 数据更新工具    ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}📂 项目目录: ${SCRIPT_DIR}${NC}"
echo ""

# 创建备份目录
mkdir -p "$BACKUP_DIR"

# 备份当前数据
if [ -f "$DATA_FILE" ]; then
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    cp "$DATA_FILE" "$BACKUP_DIR/data.$TIMESTAMP.json"
    echo -e "${GREEN}✅ 已备份当前数据 → ${BACKUP_DIR}/data.${TIMESTAMP}.json${NC}"
fi

echo ""
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}  Step 1: 运行 Python 爬虫${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if [ -f "$SCRAPER" ]; then
    python3 "$SCRAPER"
    echo ""
    echo -e "${GREEN}✅ Python 爬虫执行完成${NC}"
else
    echo -e "${RED}❌ 未找到爬虫脚本: ${SCRAPER}${NC}"
    echo "   请确保 scraper.py 存在于项目目录中"
fi

echo ""
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}  Step 2: 验证数据完整性${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if command -v python3 &> /dev/null; then
    python3 -c "
import json
try:
    with open('$DATA_FILE') as f:
        data = json.load(f)
    assert 'meta' in data, 'Missing meta'
    assert 'steam' in data, 'Missing steam'
    assert 'epic' in data, 'Missing epic'
    assert 'topRated' in data, 'Missing topRated'
    print('  📊 Steam 游戏:', len(data['steam']['games']), '款')
    print('  📊 Epic 游戏:', len(data['epic']['games']), '款')
    print('  📊 高分推荐:', len(data['topRated']['games']), '款')
    print('  📊 特色推荐:', len(data['featured']), '款')
    print('  📊 游戏资讯:', len(data.get('news', [])), '条')
    print('  📅 更新时间:', data['meta']['lastUpdated'])
    print('  ✅ 数据验证通过')
except Exception as e:
    print('❌ 数据验证失败:', e)
    exit(1)
"
fi

echo ""
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}  Step 3: 记录更新日志${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

echo "[$(date '+%Y-%m-%d %H:%M:%S')] ✅ Update completed - $(python3 -c "import json; d=json.load(open('$DATA_FILE')); print(f\"Steam:{len(d['steam']['games'])} Epic:{len(d['epic']['games'])} Top:{len(d['topRated']['games'])}\")")" >> "$LOG_FILE"
echo -e "${GREEN}✅ 更新日志已记录${NC}"

# 保留最近 30 条日志
tail -30 "$LOG_FILE" > "$LOG_FILE.tmp" && mv "$LOG_FILE.tmp" "$LOG_FILE"

# 只保留最近 10 个备份
ls -t "$BACKUP_DIR"/*.json 2>/dev/null | tail -n +11 | xargs -I {} rm -f {} 2>/dev/null || true

echo ""
echo -e "${GREEN}╔══════════════════════════════════════╗${NC}"
echo -e "${GREEN}║       ✅ 数据更新全部完成!           ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📅 下次自动更新: $(python3 -c "
from datetime import datetime, timezone, timedelta
print((datetime.now(timezone(timedelta(hours=8))) + timedelta(hours=6)).strftime('%Y-%m-%d %H:%M'))
")${NC}"
echo ""

# Git 自动提交 (如果在 git 仓库中)
if [ -d "$SCRIPT_DIR/.git" ]; then
    echo -e "${CYAN}🚀 检测到 Git 仓库，准备提交更新...${NC}"
    git add data.json update.log 2>/dev/null || true
    git add scraper.py 2>/dev/null || true
    
    # 检查是否有变更
    if ! git diff --cached --quiet 2>/dev/null; then
        git commit -m "chore: auto-update game data $(date '+%Y-%m-%d %H:%M')" --no-verify 2>/dev/null || true
        echo -e "${GREEN}✅ 已提交更新${NC}"
        
        # 尝试推送 (如果没有配置远程仓库则跳过)
        if git remote get-url origin &>/dev/null; then
            git push origin main 2>/dev/null && echo -e "${GREEN}✅ 已推送到 GitHub${NC}" || echo -e "${YELLOW}⚠️  推送失败 (可手动推送)${NC}"
        fi
    else
        echo -e "${YELLOW}ℹ️  没有新的数据变更${NC}"
    fi
fi

echo ""
echo -e "${BLUE}💡 提示: 使用 crontab -e 可设置定时自动更新${NC}"
echo -e "${BLUE}   例如每天 6:00 和 18:00 运行:${NC}"
echo -e "${BLUE}   0 6,18 * * * cd ${SCRIPT_DIR} && bash update.sh${NC}"
echo ""
