# 🎮 免费游戏指南网站 - 部署说明

## 项目信息

| 项目 | 内容 |
|------|------|
| **名称** | 免费游戏指南 2026 |
| **版本** | 1.0.0 |
| **创建时间** | 2026-03-18 |
| **创建者** | JARVIS (贾维斯) |
| **技能** | front-end-design |

---

## 📁 文件结构

```
game-website/
├── index.html          # 主页面
├── style.css           # 样式 (内嵌在 index.html)
├── script.js           # 交互脚本
├── data.json           # 游戏数据
├── update.sh           # 数据更新脚本
├── README.md           # 本文件
└── backups/            # 数据备份目录
```

---

## 🚀 快速部署

### 方案 1: GitHub Pages (推荐)

```bash
# 1. 初始化 Git 仓库
cd /root/.openclaw/workspace/game-website
git init
git add .
git commit -m "Initial commit - Free Game Guide 2026"

# 2. 创建 GitHub 仓库并推送
git remote add origin https://github.com/YOUR_USERNAME/free-game-guide.git
git branch -M main
git push -u origin main

# 3. 在 GitHub 设置中启用 GitHub Pages
# Settings → Pages → Source: main branch → Save
```

**访问地址：** `https://YOUR_USERNAME.github.io/free-game-guide/`

---

### 方案 2: Vercel

```bash
# 1. 安装 Vercel CLI
npm install -g vercel

# 2. 部署
cd /root/.openclaw/workspace/game-website
vercel

# 3. 按提示完成部署
```

**访问地址：** `https://free-game-guide-xxx.vercel.app`

---

### 方案 3: Netlify

```bash
# 1. 安装 Netlify CLI
npm install -g netlify-cli

# 2. 部署
cd /root/.openclaw/workspace/game-website
netlify deploy --prod
```

**访问地址：** `https://free-game-guide-xxx.netlify.app`

---

### 方案 4: Cloudflare Pages

1. 登录 Cloudflare Dashboard
2. Pages → Create a project
3. 连接 GitHub 仓库 或 直接上传文件
4. 部署

**访问地址：** `https://free-game-guide.pages.dev`

---

## 📊 数据更新

### 手动更新

```bash
# 运行更新脚本
cd /root/.openclaw/workspace/game-website
bash update.sh
```

### 自动更新 (Cron)

```bash
# 编辑 crontab
crontab -e

# 添加每小时更新任务
0 * * * * /root/.openclaw/workspace/game-website/update.sh >> /root/.openclaw/workspace/game-website/cron.log 2>&1
```

### Webhook 更新

配置 Webhook 后，外部服务可以触发更新：

```bash
# Webhook 端点 (需要服务器支持)
POST https://your-domain.com/api/update

# Body
{
  "action": "update",
  "source": "webhook"
}
```

---

## 🔧 自定义配置

### 修改网站标题

编辑 `index.html` 第 10 行：
```html
<title>🎮 免费游戏指南 2026 | Steam & Epic</title>
```

### 修改配色方案

编辑 `index.html` 中的 CSS 变量：
```css
:root {
  --neon-green: #00ff88;
  --neon-blue: #00d4ff;
  --neon-purple: #bd00ff;
}
```

### 添加更多游戏

编辑 `data.json`，在对应数组中添加游戏对象：
```json
{
  "id": 11,
  "name": "新游戏名称",
  "type": "moba",
  "typeName": "MOBA",
  "rating": 4.5,
  "players": "10 万+",
  "description": "游戏描述",
  "image": "🎮",
  "link": "https://..."
}
```

---

## 📡 API 接口预留

### 数据结构

```typescript
interface Game {
  id: number;
  name: string;
  type: string;
  typeName: string;
  rating: number;
  players?: string;
  description: string;
  image: string;
  link: string;
}

interface GameData {
  meta: {
    version: string;
    lastUpdated: string;
    source: string;
    apiEndpoint: string;
    updateWebhook: string;
  };
  steam: {
    count: number;
    games: Game[];
  };
  epic: {
    count: number;
    games: Game[];
  };
  highRating: {
    count: number;
    games: Game[];
  };
}
```

### 更新 API

```javascript
// 预留 API 端点
const API_CONFIG = {
  endpoint: 'https://api.example.com/games',
  webhook: '/api/update',
  autoUpdateInterval: 3600000  // 1 小时
};
```

---

## ✅ 功能清单

| 功能 | 状态 | 说明 |
|------|------|------|
| 游戏展示 | ✅ | 卡片式布局，悬停效果 |
| 分类筛选 | ✅ | 按类型筛选 Steam 游戏 |
| 响应式设计 | ✅ | 适配手机/平板/桌面 |
| 数据加载 | ✅ | 从 data.json 异步加载 |
| 自动更新 | ✅ | 每小时检查数据更新 |
| 更新脚本 | ✅ | update.sh 自动化更新 |
| Webhook 接口 | 🟡 | 预留，需服务器支持 |
| API 接口 | 🟡 | 预留，需配置实际 API |
| 搜索功能 | 🟡 | 待实现 |
| 收藏功能 | 🟡 | 待实现 |

---

## 📝 更新日志

### v1.0.0 (2026-03-18)
- ✅ 初始版本发布
- ✅ 基础游戏展示功能
- ✅ 分类筛选功能
- ✅ 响应式设计
- ✅ 数据更新脚本
- ✅ 自动更新机制
- 🟡 API 接口预留
- 🟡 Webhook 接口预留

---

## 🤝 技术支持

由 **JARVIS 智能管家** 提供技术支持

- 技能名称：front-end-design
- 部署时间：2026-03-18
- 维护者：Jason Lee

---

_Created: 2026-03-18 | JARVIS_
