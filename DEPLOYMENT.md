# CodeInsight 云端部署指南

本文档提供详细的 Streamlit Community Cloud 部署步骤。

## 📋 前置条件

- [x] GitHub 账号
- [x] 本地项目已完成并测试通过
- [x] 所有依赖已在 `requirements.txt` 中列出

## 🚀 部署步骤

### 1️⃣ 初始化 Git 仓库并提交代码

```bash
# 初始化 Git 仓库
git init

# 添加所有文件
git add .

# 提交代码
git commit -m "Initial commit: CodeInsight v1.0"
```

### 2️⃣ 创建 GitHub 仓库

1. 访问 [GitHub](https://github.com)
2. 点击右上角 **+** → **New repository**
3. 填写仓库信息：
   - **Repository name**: `codeinsight`
   - **Description**: `代码仓库健康度分析工具 - Streamlit 应用`
   - **Public** (必须为公开仓库)
   - ⚠️ 不要勾选 "Initialize with README" (本地已有)
4. 点击 **Create repository**

### 3️⃣ 推送代码到 GitHub

```bash
# 添加远程仓库（替换 YOUR_USERNAME）
git remote add origin https://github.com/YOUR_USERNAME/codeinsight.git

# 推送代码
git branch -M main
git push -u origin main
```

### 4️⃣ 部署到 Streamlit Community Cloud

1. **访问 Streamlit Cloud**
   - 打开 https://share.streamlit.io
   - 使用 GitHub 账号登录

2. **创建新应用**
   - 点击 **New app**
   - 或点击右上角 **Create app**

3. **配置部署参数**
   - **Repository**: 选择 `YOUR_USERNAME/codeinsight`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL** (可选): 自定义子域名，如 `codeinsight-demo`

4. **高级设置（可选）**
   - Python version: 自动检测（3.8+）
   - Secrets: 无需配置

5. **点击 Deploy!**
   - 等待 2-3 分钟完成部署
   - 自动安装依赖并启动应用

### 5️⃣ 访问你的应用

部署成功后，你将获得：
- **应用 URL**: `https://YOUR_APP_NAME.streamlit.app`
- **分享链接**: 可以分享给任何人

## 🎯 测试部署

访问应用后，测试以下功能：

1. **GitHub 仓库分析**
   - 输入: `https://github.com/streamlit/streamlit`
   - 验证克隆和扫描功能

2. **本地模式提示**
   - 云端版本不支持本地文件夹扫描
   - 应用会自动提示使用 GitHub 模式

## 🔄 更新应用

### 本地更新代码后：

```bash
# 提交更改
git add .
git commit -m "描述你的更改"

# 推送到 GitHub
git push origin main
```

Streamlit Cloud 会自动检测到更新并重新部署（约 1-2 分钟）。

## ⚙️ 自定义配置

### 修改主题颜色

编辑 `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#FF4B4B"      # 主色调
backgroundColor = "#FFFFFF"    # 背景色
secondaryBackgroundColor = "#F0F2F6"  # 次要背景色
```

### 设置 Secrets（环境变量）

如需配置敏感信息：

1. 在 Streamlit Cloud 应用管理页面
2. 点击 **Settings** → **Secrets**
3. 添加 TOML 格式的配置

## 🐛 常见问题

### Q1: 部署失败，显示依赖安装错误

**解决方案**:
- 检查 `requirements.txt` 格式是否正确
- 确保包名和版本号有效
- 查看部署日志中的详细错误信息

### Q2: 应用启动慢

**原因**: 首次访问时冷启动需要 10-30 秒

**优化建议**:
- 使用 `@st.cache_data` 缓存数据
- 减少首次加载的计算量

### Q3: GitHub 仓库克隆失败

**可能原因**:
- 仓库是私有的（需要公开）
- 网络限制或超时
- URL 格式错误

### Q4: 如何查看日志

1. 在 Streamlit Cloud 控制台
2. 点击应用右侧的 **⋮** 菜单
3. 选择 **Logs** 查看实时日志

## 📊 监控和管理

### 查看应用状态

- **Dashboard**: https://share.streamlit.io
- **应用列表**: 显示所有已部署的应用
- **状态指示**: 🟢 运行中 / 🔴 错误 / ⚪ 休眠

### 应用管理

- **重启应用**: Settings → Reboot app
- **删除应用**: Settings → Delete app
- **查看资源使用**: Settings → Analytics

## 🎨 添加徽章到 README

在 README.md 中添加应用徽章：

```markdown
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://YOUR_APP_URL.streamlit.app)
```

## 💡 最佳实践

1. **定期更新**: 保持依赖包为最新稳定版本
2. **代码质量**: 部署前充分本地测试
3. **用户体验**: 添加加载提示和错误处理
4. **文档完善**: README 中提供清晰的使用说明
5. **版本控制**: 使用有意义的 commit 信息

## 📚 参考资源

- [Streamlit Cloud 官方文档](https://docs.streamlit.io/streamlit-community-cloud)
- [部署故障排除](https://docs.streamlit.io/streamlit-community-cloud/get-started/deploy-an-app/app-dependencies)
- [社区论坛](https://discuss.streamlit.io/)

## 🎉 完成！

你的 CodeInsight 应用现在已经在云端运行，全球都可以访问！

分享你的应用链接，让更多人使用这个强大的代码分析工具吧！🚀
