# CodeInsight - AI Coding Agent Instructions

> 代码仓库健康度分析仪表盘 — Streamlit + Pandas + Plotly + GitPython

## 项目架构

```
app.py              # 主程序入口，包含扫描引擎 analyze_codebase()
requirements.txt    # Python 依赖配置
README.md          # 项目文档
.gitignore         # Git 忽略规则
venv/              # Python 虚拟环境（忽略）
```

## 技术栈

- **Streamlit**: Web UI 框架
- **Pandas**: 数据处理，核心数据结构为 DataFrame
- **Plotly Express**: 可视化 (Treemap, Pie Chart)
- **GitPython**: GitHub 仓库克隆和分析

## 开发命令

```bash
# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run app.py
```

## 核心功能

### `analyze_codebase(directory)` — 数据核心

返回 `pd.DataFrame`，包含列：

- `filename`: 文件名
- `extension`: 扩展名（如 `.py`）
- `size_kb`: 文件大小 (KB)
- `path`: 完整路径（使用 `os.path.join()` 确保跨平台）
- `lines`: 代码行数

### `clone_and_analyze(github_url)` — GitHub 仓库分析

- 克隆公开 GitHub 仓库到临时目录
- 调用 `analyze_codebase()` 进行分析
- 自动清理临时文件

### 目录过滤

扫描时跳过：`.git`, `__pycache__`, `venv`, `.venv`, `env`, `.idea`, `node_modules`

### 容错处理

- 二进制文件：捕获 `UnicodeDecodeError`，设 `lines=0`
- 无效路径：`st.error('路径无效，请检查输入')`
- 空结果：`if df.empty: st.warning("未找到文件"); st.stop()`
- GitHub 克隆失败：显示详细错误信息和解决建议

## UI 结构（已实现 ✅）

1. **侧边栏**

   - 分析模式选择（GitHub 仓库 / 本地文件夹）
   - 路径/URL 输入框
   - "开始体检" 按钮
   - 使用说明和推荐仓库

2. **顶部 KPI**

   - 使用 `st.columns` + `st.metric` 展示：
     - 📝 总代码行数
     - 📄 文件总数
     - 💾 总大小 (MB)
     - 🏆 主要编程语言

3. **可视化图表**

   - **代码结构热力图**: `px.treemap(path=['extension', 'filename'], values='lines', color='lines')`
   - **语言分布饼图**: `px.pie(names='extension', values='lines')`

4. **数据展示**
   - 文件详情表格（支持多维度排序）
   - Top 10 巨型文件列表

## 性能优化

- `@st.cache_data` 装饰器避免重复扫描
- GitHub 仓库使用 `depth=1` 只克隆最新提交

## 部署

支持部署到 Streamlit Community Cloud，无需额外配置。
