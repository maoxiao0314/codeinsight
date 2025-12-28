# CodeInsight 云端部署快速指令

## 🚀 快速部署三步走

### 第一步：创建 GitHub 仓库

1. 访问：https://github.com/new
2. 仓库名：`codeinsight`
3. 描述：`代码仓库健康度分析工具 - Streamlit 应用`
4. 选择 **Public**
5. ⚠️ **不要**勾选任何初始化选项
6. 点击 **Create repository**

### 第二步：推送代码到 GitHub

**替换下面的 `YOUR_USERNAME` 为你的 GitHub 用户名**，然后在终端运行：

```bash
git remote add origin https://github.com/YOUR_USERNAME/codeinsight.git
git branch -M main
git push -u origin main
```

### 第三步：部署到 Streamlit Cloud

1. 访问：https://share.streamlit.io
2. 使用 GitHub 账号登录
3. 点击 **New app**
4. 选择：
   - Repository: `YOUR_USERNAME/codeinsight`
   - Branch: `main`
   - Main file path: `app.py`
5. 点击 **Deploy!**

### ✅ 完成！

等待 2-3 分钟，你的应用就会上线！

你会获得一个类似这样的网址：
```
https://codeinsight-xxxxx.streamlit.app
```

---

## 📝 示例命令（复制粘贴）

假设你的 GitHub 用户名是 `myusername`：

```bash
# 添加远程仓库
git remote add origin https://github.com/myusername/codeinsight.git

# 推送代码
git branch -M main
git push -u origin main
```

---

## 🔗 重要链接

- **创建 GitHub 仓库**: https://github.com/new
- **Streamlit Cloud 登录**: https://share.streamlit.io
- **详细部署文档**: 查看 DEPLOYMENT.md

---

## ⚡ 更新应用

代码修改后：

```bash
git add .
git commit -m "描述你的更改"
git push origin main
```

Streamlit Cloud 会自动重新部署！

---

**祝部署顺利！🎉**
