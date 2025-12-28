# CodeInsight - 代码仓库健康度分析

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)
[![GitHub](https://img.shields.io/badge/GitHub-CodeInsight-blue?logo=github)](https://github.com)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> 🔍 一款优雅的代码仓库健康度分析工具，支持 GitHub 仓库和本地项目分析

CodeInsight 是一个基于 Streamlit 的 Python 应用，用于分析代码仓库的健康度。它可以扫描本地文件夹或 GitHub 仓库，并提供关于代码行数、文件大小、语言分布等关键指标的可视化报告。

## ✨ 功能特性

- **双模式分析**
  - 🌐 GitHub 公开仓库分析
  - 📁 本地文件夹扫描
  
- **核心指标**
  - 📝 总代码行数统计
  - 📄 文件数量统计
  - 💾 项目总大小计算
  - 🏆 主要编程语言识别

- **可视化图表**
  - 🗺️ 代码结构热力图 (Treemap)
  - 🥧 语言分布饼图
  - 📊 文件详情数据表
  
- **高级功能**
  - 🔥 Top 10 巨型文件定位
  - 🎯 多维度排序（行数、大小、文件名）
  - ⚡ 智能缓存，避免重复扫描

## 🚀 快速开始

### 前置要求

- Python 3.8+
- pip

### 安装步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/your-username/codeinsight.git
   cd codeinsight
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **运行应用**
   ```bash
   streamlit run app.py
   ```

4. **访问应用**
   
   浏览器会自动打开，或手动访问：`http://localhost:8501`

## 📦 项目结构

```
codeinsight/
├── app.py              # 主程序入口（包含核心扫描引擎）
├── requirements.txt    # Python 依赖
├── README.md          # 项目文档
└── .gitignore         # Git 忽略规则
```

## 🎯 使用示例

### 分析 GitHub 仓库

1. 选择 "🌐 GitHub 仓库" 模式
2. 输入仓库链接，例如：`https://github.com/streamlit/streamlit`
3. 点击 "🚀 开始体检"

### 分析本地项目

1. 选择 "📁 本地文件夹" 模式
2. 输入项目路径，例如：`.` (当前目录) 或 `D:\Projects\myapp`
3. 点击 "🚀 开始体检"

## 🛠️ 技术栈

- **[Streamlit](https://streamlit.io)** - Web UI 框架
- **[Pandas](https://pandas.pydata.org)** - 数据处理
- **[Plotly](https://plotly.com/python/)** - 交互式可视化
- **[GitPython](https://gitpython.readthedocs.io/)** - Git 仓库操作

## 📋 依赖清单

- `streamlit` - Web 应用框架
- `pandas` - 数据分析库
- `plotly` - 可视化图表库
- `GitPython` - Git 仓库克隆和管理

## ☁️ 部署到 Streamlit Community Cloud

本项目可一键部署到 Streamlit Community Cloud：

1. Fork 本仓库到你的 GitHub 账号
2. 访问 [share.streamlit.io](https://share.streamlit.io/)
3. 点击 "New app"
4. 选择你的仓库、分支和主文件 `app.py`
5. 点击 "Deploy"

## 🎨 核心功能说明

### 扫描引擎

`analyze_codebase(directory)` 是核心函数，负责：
- 递归遍历目录
- 跳过常见无用目录（`.git`, `node_modules`, `venv` 等）
- 计算文件大小、代码行数
- 返回 Pandas DataFrame 格式数据

### 数据缓存

使用 `@st.cache_data` 装饰器优化性能，避免重复扫描相同目录。

### 容错处理

- 二进制文件：捕获 `UnicodeDecodeError`，行数设为 0
- 无效路径：显示错误提示
- 空结果：友好提示并停止执行

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

**Made with ❤️ by CodeInsight Team**
