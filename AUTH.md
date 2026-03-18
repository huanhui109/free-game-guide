# GitHub 部署认证指南

## 当前状态

**本地仓库：** ✅ 已创建
**远程仓库：** ✅ 已创建 (https://github.com/huanhui109/free-game-guide)
**代码推送：** 🟡 需要认证

---

## 🔐 认证方式

### 方式 1: Personal Access Token (推荐)

**步骤：**

1. **访问 Token 设置页面**
   https://github.com/settings/tokens

2. **点击 "Generate new token (classic)"**

3. **填写信息**
   - Note: `JARVIS Game Website Deploy`
   - Expiration: `No expiration` (或选择 90 天)

4. **勾选权限**
   - ✅ `repo` (Full control of private repositories)
     - 这会同时勾选所有子权限

5. **点击 "Generate token"**

6. **复制 Token**
   - ⚠️ **重要：** Token 只显示一次，请立即复制保存
   - 格式类似：`ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

7. **将 Token 私信发送给我**

---

### 方式 2: 使用 SSH 密钥 (更安全)

**步骤：**

1. **生成 SSH 密钥**
   ```bash
   ssh-keygen -t ed25519 -C "1099935611@qq.com"
   ```

2. **查看公钥**
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```

3. **添加到 GitHub**
   - 访问 https://github.com/settings/keys
   - 点击 "New SSH key"
   - 粘贴公钥内容
   - 保存

4. **切换远程仓库为 SSH**
   ```bash
   git remote set-url origin git@github.com:huanhui109/free-game-guide.git
   ```

5. **推送代码**
   ```bash
   git push -u origin main
   ```

---

### 方式 3: 手动上传文件 (无需认证)

**步骤：**

1. **访问仓库**
   https://github.com/huanhui109/free-game-guide

2. **点击 "uploading an existing file"**

3. **上传文件**
   - index.html
   - data.json
   - script.js
   - update.sh
   - preview.sh
   - README.md
   - DEPLOY.md

4. **Commit changes**

5. **告诉我"已上传"，我配置 Pages**

---

## 📋 推荐方案

**如果选择方式 1 (Token)：**
- 优点：自动化、可重复使用
- 缺点：需要生成 Token

**如果选择方式 3 (手动上传)：**
- 优点：无需配置、简单直接
- 缺点：文件多时需要逐个上传

---

## ⏭️ 下一步

**请选择您喜欢的方式：**

1. **方式 1** → 生成 Token 后私信发给我
2. **方式 2** → 我帮您生成 SSH 密钥
3. **方式 3** → 您手动上传文件后告诉我

**收到确认后，我立即完成部署并启用 GitHub Pages！** 🚀

---

_Created: 2026-03-18 | JARVIS_
