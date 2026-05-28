# 🎮 免费游戏指南 2026

> 收录 Steam 和 Epic 平台热门免费游戏，自动更新数据，实时展示最新游戏资讯

![Version](https://img.shields.io/badge/version-2.1.0-blue)
![Last Updated](https://img.shields.io/badge/last%20updated-2026--05--28-brightgreen)
![GitHub Pages](https://img.shields.io/badge/deploy-GitHub%20Pages-success)

---

## ✨ 功能特性

| 功能 | 状态 | 说明 |
|------|------|------|
| 🏆 游戏展示 | ✅ | 卡片式布局，悬停动画效果 |
| 🔍 分类筛选 | ✅ | 按类型（FPS/MOBA/RPG/动作等）筛选 Steam 游戏 |
| 📱 响应式设计 | ✅ | 适配手机 / 平板 / 桌面 |
| ⭐ 评分系统 | ✅ | 星级评分，Top 20 高分榜 |
| 📰 游戏资讯 | ✅ | 最新游戏新闻动态 |
| 🕷️ 自动爬虫 | ✅ | Python 爬虫定时抓取 Steam + Epic 数据 |
| 🔄 定时更新 | ✅ | GitHub Actions 每 6 小时自动更新 |
| 🔔 实时通知 | ✅ | 数据更新时页面自动提示 |
| 🔎 导航锚点 | ✅ | 平滑滚动 + 滚动监听高亮 |
| 📦 数据备份 | ✅ | 更新前自动备份，保留 10 个历史版本 |

---

## 🗂️ 文件结构

```
free-game-guide/
├── index.html           # 主页面 (含 CSS 内嵌)
├── script.js            # 前端交互逻辑
├── data.json            # 游戏数据 (自动生成)
├── scraper.py           # 🆕 Python 爬虫 (Steam + Epic)
├── update.sh            # 数据更新脚本
├── preview.sh           # 本地预览服务器
├── backups/             # 数据备份目录
├── .github/
│   └── workflows/
│       └── scrape.yml   # 🆕 GitHub Actions 定时爬取工作流
├── README.md            # 项目文档
├── DEPLOY.md            # 部署指南
└── AUTH.md              # 认证指南
```

---

## 🚀 快速开始

### 1️⃣ 本地预览

```bash
cd free-game-guide
bash preview.sh
# 访问 http://localhost:8080
```

### 2️⃣ 手动更新数据

```bash
bash update.sh
# 或直接运行 Python 爬虫
python3 scraper.py
```

### 3️⃣ 部署到 GitHub Pages

```bash
# 推送代码到 GitHub
git add .
git commit -m "🎮 Initial commit"
git push -u origin main

# 在 GitHub 仓库启用 Pages
# Settings → Pages → Source: main → Save
```

---

## 🕷️ 爬虫说明

`scraper.py` 是一个多源数据爬虫，支持：

| 数据源 | 方式 | 频率 |
|--------|------|------|
| Steam 特色游戏 | Steam Store API | 每次运行时 |
| Steam 热销榜 | Steam Search 页面解析 | 每次运行时 |
| Steam 知名免费游戏 | 内置已知游戏列表 (44 款) | 离线可用 |
| Epic 热门游戏 | 内置已知游戏列表 (12 款) + API | 每次运行时 |
| 游戏资讯 | 内置动态生成 (8 条) | 每次运行时 |

> **离线模式**: 即使没有网络，爬虫也能使用内置的知名游戏列表生成完整数据。

---

## 🔄 自动更新机制

### GitHub Actions (推荐)

项目已配置 `.github/workflows/scrape.yml`，会自动：

- **定时触发**: 每天 UTC 22:00 / 4:00 / 10:00 / 16:00 (北京时间 6/12/18/22 点)
- **代码变更触发**: 当 `scraper.py` 或工作流文件变更时自动运行
- **手动触发**: 在 GitHub Actions 页面点击 "Run workflow"

流程：运行爬虫 → 更新 data.json → 自动 commit + push → GitHub Pages 自动部署

### 本地 Cron (备选)

```bash
# 每天 6:00 和 18:00 自动更新
crontab -e
0 6,18 * * * cd /path/to/free-game-guide && bash update.sh
```

---

## 📊 数据格式

```json
{
  "meta": { "version": "2.1.0", "lastUpdated": "...", "nextUpdate": "..." },
  "featured": [{ "name": "Dota 2", "platform": "Steam", "rating": 4.8, ... }],
  "steam": { "count": 44, "games": [...] },
  "epic": { "count": 12, "games": [...] },
  "topRated": { "count": 20, "games": [...] },
  "news": [{ "title": "Steam 夏季特卖即将开幕", "source": "Steam", ... }]
}
```

---

## 📝 更新日志

### v2.1.0 (2026-05-28)
- ✅ 新增 `scraper.py` Python 爬虫，支持 Steam + Epic 多数据源
- ✅ 新增游戏资讯 / 新闻板块 (`news` 数据 + UI)
- ✅ 新增 GitHub Actions 定时自动更新工作流
- ✅ 重写 `update.sh`，修复路径兼容性，增加自动 Git 提交
- ✅ 游戏数据扩展至 44 款 Steam + 12 款 Epic
- ✅ 优化数据格式，增加版本号和时间戳跟踪

### v1.0.0 (2026-03-18)
- ✅ 初始版本发布
- ✅ 基础游戏展示功能
- ✅ 分类筛选功能
- ✅ 响应式设计

---

## 🤝 技术支持

由 **JARVIS 智能管家** 提供技术支持 | 维护者: Jason Lee

[![GitHub](https://img.shields.io/badge/GitHub-huanhui109%2Ffree--game--guide-blue)](https://github.com/huanhui109/free-game-guide)
