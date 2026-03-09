# 威哥股票助手 - 网页版

## 部署步骤

### 1. 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 仓库名：`weige-stock-app`
3. 设置为 Public（公开）
4. 点击 "Create repository"

### 2. 上传代码

在项目根目录执行：

```bash
cd /Users/wuzhiwei/WorkBuddy/Claw/web-app
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/tznwlala-max/weige-stock-app.git
git push -u origin main
```

### 3. 部署到 Vercel

1. 访问 https://vercel.com/new
2. 点击 "Import Project"
3. 选择刚才创建的 GitHub 仓库 `weige-stock-app`
4. 点击 "Deploy"

等待部署完成，Vercel 会给你一个网址，例如：`https://weige-stock-app.vercel.app`

### 4. 上传报告数据

每次股票筛选脚本运行后，需要把 JSON 格式的报告上传到 Vercel。可以：
- 手动上传
- 使用 GitHub Actions 自动上传
- 使用 Vercel Blob Storage

---

**注意：** 目前网页只能显示本地报告数据。如果要在手机上看到，需要：
1. 把报告数据推送到云端（GitHub/Vercel）
2. 修改 API 从云端读取数据

或者使用更简单的方案：直接把 index.html 放在本地，用本地服务器运行。
