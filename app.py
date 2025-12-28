import os
import pandas as pd
import streamlit as st
import plotly.express as px
import tempfile
import shutil
from git import Repo

# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="CodeInsight - 代码仓库健康度分析", page_icon="🔍", layout="wide"
)


# ============================================================
# 核心扫描引擎
# ============================================================
@st.cache_data
def analyze_codebase(directory):
    """扫描代码仓库，返回文件统计 DataFrame"""
    data = []

    # 需要跳过的目录
    skip_dirs = {".git", "__pycache__", "venv", ".idea", "node_modules", ".venv", "env"}

    for root, dirs, files in os.walk(directory):
        # 原地修改 dirs 以跳过指定目录
        dirs[:] = [d for d in dirs if d not in skip_dirs]

        for file in files:
            file_path = os.path.join(root, file)

            try:
                # 文件统计
                size_kb = os.path.getsize(file_path) / 1024
                filename = file
                extension = os.path.splitext(file)[1] or "(无扩展名)"

                # 计算代码行数
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        lines = sum(1 for _ in f)
                except UnicodeDecodeError:
                    lines = 0
                except Exception:
                    lines = 0

                data.append(
                    {
                        "filename": filename,
                        "extension": extension,
                        "size_kb": round(size_kb, 2),
                        "path": file_path,
                        "lines": lines,
                    }
                )

            except OSError:
                continue

    return pd.DataFrame(data)


def clone_and_analyze(github_url):
    """克隆 GitHub 仓库到临时目录并分析"""
    temp_dir = None
    try:
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="codeinsight_")

        # 克隆仓库
        Repo.clone_from(
            github_url, temp_dir, depth=1
        )  # depth=1 只克隆最新提交，节省时间

        # 分析代码仓库
        df = analyze_codebase(temp_dir)

        return df, None  # 返回 DataFrame 和 None (无错误)

    except Exception as e:
        error_msg = f"克隆失败: {str(e)}"
        return None, error_msg

    finally:
        # 清理临时目录
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except Exception:
                pass  # 忽略清理错误


# ============================================================
# 侧边栏
# ============================================================
st.sidebar.title("🔍 CodeInsight")
st.sidebar.markdown("---")

# 选择分析模式
analysis_mode = st.sidebar.radio(
    "📌 分析模式", ["🌐 GitHub 仓库", "📁 本地文件夹"], help="选择要分析的代码来源"
)

if analysis_mode == "🌐 GitHub 仓库":
    github_url = st.sidebar.text_input(
        "🔗 GitHub 仓库链接",
        value="https://github.com/streamlit/streamlit",
        help="输入 GitHub 仓库的完整 URL",
        placeholder="https://github.com/user/repo",
    )
    input_value = github_url
else:
    directory_path = st.sidebar.text_input(
        "📁 项目根目录路径", value=".", help="输入要扫描的文件夹路径,默认为当前目录"
    )
    input_value = directory_path

scan_button = st.sidebar.button("🚀 开始体检", type="primary", use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
### 使用说明
1. 选择分析模式（GitHub/本地）
2. 输入仓库链接或文件夹路径
3. 点击"开始体检"按钮
4. 查看代码健康度分析报告

### 💡 推荐仓库
- `streamlit/streamlit`
- `pallets/flask`
- `psf/requests`
"""
)

# ============================================================
# 主界面
# ============================================================
st.title("📊 代码仓库健康度分析")

if scan_button:
    df = None

    if analysis_mode == "🌐 GitHub 仓库":
        # 验证 URL
        if not github_url or not github_url.startswith("http"):
            st.error("❌ 请输入有效的 GitHub 仓库链接")
            st.stop()

        # 克隆并分析 GitHub 仓库
        with st.spinner("🌐 正在克隆仓库，请稍候..."):
            df, error = clone_and_analyze(github_url)

        if error:
            st.error(f"❌ {error}")
            st.info("💡 请确保：\n- URL 格式正确\n- 仓库是公开的\n- 网络连接正常")
            st.stop()

    else:  # 本地文件夹模式
        # 验证路径
        if not os.path.isdir(directory_path):
            st.error("❌ 路径无效，请检查输入")
            st.stop()

        # 扫描代码仓库
        with st.spinner("📁 正在扫描代码仓库..."):
            df = analyze_codebase(directory_path)

    # 检查结果
    if df is None or df.empty:
        st.warning("⚠️ 未找到任何文件")
        st.stop()

    st.success(f"✅ 扫描完成！共发现 {len(df)} 个文件")

    # --------------------------------------------------------
    # 顶部 KPI 指标
    # --------------------------------------------------------
    st.markdown("### 📈 核心指标")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_lines = df["lines"].sum()
        st.metric("📝 总代码行数", f"{total_lines:,}")

    with col2:
        total_files = len(df)
        st.metric("📄 文件总数", f"{total_files:,}")

    with col3:
        total_size_mb = df["size_kb"].sum() / 1024
        st.metric("💾 总大小", f"{total_size_mb:.2f} MB")

    with col4:
        # 主要编程语言（行数最多的扩展名）
        main_lang = df.groupby("extension")["lines"].sum().idxmax()
        st.metric("🏆 主要语言", main_lang)

    st.markdown("---")

    # --------------------------------------------------------
    # 可视化图表
    # --------------------------------------------------------
    chart_col1, chart_col2 = st.columns([2, 1])

    with chart_col1:
        st.markdown("### 🗺️ 代码结构热力图")

        # 过滤掉行数为 0 的文件（Treemap 需要正值）
        df_treemap = df[df["lines"] > 0].copy()

        if not df_treemap.empty:
            fig_treemap = px.treemap(
                df_treemap,
                path=["extension", "filename"],
                values="lines",
                color="lines",
                color_continuous_scale="Blues",
                title="文件结构（方块大小 = 代码行数）",
            )
            fig_treemap.update_layout(height=500)
            st.plotly_chart(fig_treemap, use_container_width=True)
        else:
            st.info("没有包含代码的文件可供展示")

    with chart_col2:
        st.markdown("### 🥧 语言分布")

        # 按扩展名统计行数
        lang_stats = df.groupby("extension")["lines"].sum().reset_index()
        lang_stats = lang_stats[lang_stats["lines"] > 0]

        if not lang_stats.empty:
            fig_pie = px.pie(
                lang_stats,
                names="extension",
                values="lines",
                title="代码行数占比",
                hole=0.4,
            )
            fig_pie.update_layout(height=500)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("没有可统计的语言分布")

    st.markdown("---")

    # --------------------------------------------------------
    # 文件详情表格
    # --------------------------------------------------------
    st.markdown("### 📋 文件详情")

    # 排序选项
    sort_col1, sort_col2 = st.columns([1, 3])
    with sort_col1:
        sort_by = st.selectbox("排序依据", ["lines", "size_kb", "filename"])

    df_display = df.sort_values(sort_by, ascending=False)
    st.dataframe(
        df_display,
        column_config={
            "filename": "文件名",
            "extension": "扩展名",
            "size_kb": st.column_config.NumberColumn("大小 (KB)", format="%.2f"),
            "path": "完整路径",
            "lines": st.column_config.NumberColumn("代码行数", format="%d"),
        },
        use_container_width=True,
        height=400,
    )

    # --------------------------------------------------------
    # Top 10 巨型文件
    # --------------------------------------------------------
    st.markdown("### 🔥 Top 10 巨型文件")
    top_files = df.nlargest(10, "lines")[["filename", "extension", "lines", "size_kb"]]
    st.dataframe(
        top_files,
        column_config={
            "filename": "文件名",
            "extension": "扩展名",
            "lines": st.column_config.NumberColumn("代码行数", format="%d"),
            "size_kb": st.column_config.NumberColumn("大小 (KB)", format="%.2f"),
        },
        use_container_width=True,
        hide_index=True,
    )

else:
    # 欢迎界面
    st.markdown(
        """
    ## 👋 欢迎使用 CodeInsight
    
    CodeInsight 是一款代码仓库健康度分析工具，支持分析 **GitHub 公开仓库**和**本地项目**：
    
    - 🌐 **GitHub 仓库分析** - 输入任何公开仓库链接即可分析
    - 📊 **可视化代码分布** - 通过热力图直观展示文件结构
    - 📈 **核心指标统计** - 代码行数、文件数、项目大小一目了然
    - 🥧 **语言分布分析** - 了解项目使用的编程语言占比
    - 🔥 **巨型文件定位** - 快速发现需要重构的大文件
    
    ---
    
    👈 **在左侧选择分析模式，输入链接/路径，点击"开始体检"按钮开始分析**
    
    ### 🎯 快速开始
    
    试试分析这些热门开源项目：
    - [Streamlit](https://github.com/streamlit/streamlit) - 数据应用框架
    - [Flask](https://github.com/pallets/flask) - Python Web 框架
    - [Requests](https://github.com/psf/requests) - HTTP 库
    """
    )

# ============================================================
# 页脚
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown("Made with ❤️ by CodeInsight")
