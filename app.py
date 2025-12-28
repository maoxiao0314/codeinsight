import os
import re
import pandas as pd
import streamlit as st
import plotly.express as px
import tempfile
import shutil
from git import Repo
from radon.complexity import cc_visit

__version__ = "1.1.0"
__author__ = "maochuanjun"


# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="CodeInsight - 代码仓库健康度分析",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 核心扫描引擎
# ============================================================
@st.cache_data
def analyze_codebase(directory):
    """扫描代码仓库，返回文件统计 DataFrame（含复杂度和代码异味）"""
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

                # 初始化统计变量
                lines = 0
                comment_lines = 0
                complexity = 0
                todo_count = 0
                fixme_count = 0
                hack_count = 0
                content = ""

                # 读取文件内容（用于多项分析）
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        lines = len(content.splitlines())

                        # 简单的注释行统计 (以 #, //, /*, * 开头)
                        # 重置文件指针再逐行读取以统计注释
                        f.seek(0)
                        for line in f:
                            stripped = line.strip()
                            if not stripped:
                                continue
                            if (
                                stripped.startswith("#")
                                or stripped.startswith("//")
                                or stripped.startswith("/*")
                                or stripped.startswith("*")
                            ):
                                comment_lines += 1

                except UnicodeDecodeError:
                    lines = 0
                except Exception:
                    lines = 0

                # 圈复杂度分析（仅 Python 文件）
                if extension == ".py" and content:
                    try:
                        complexities = cc_visit(content)
                        if complexities:
                            # 计算总圈复杂度（更能反映文件整体复杂度）
                            complexity = sum(c.complexity for c in complexities)
                    except SyntaxError:
                        complexity = 0
                    except Exception:
                        complexity = 0

                # 代码异味扫描（所有文本文件）
                if content:
                    todo_count = len(re.findall(r"\bTODO\b", content, re.IGNORECASE))
                    fixme_count = len(re.findall(r"\bFIXME\b", content, re.IGNORECASE))
                    hack_count = len(re.findall(r"\bHACK\b", content, re.IGNORECASE))

                data.append(
                    {
                        "filename": filename,
                        "extension": extension,
                        "size_kb": round(size_kb, 2),
                        "path": file_path,
                        "lines": lines,
                        "comment_lines": comment_lines,
                        "complexity": complexity,
                        "todo": todo_count,
                        "fixme": fixme_count,
                        "hack": hack_count,
                    }
                )

            except OSError:
                continue

    return pd.DataFrame(data)


def analyze_file_churn(repo, max_commits=100):
    """
    分析文件修改热度 (File Churn Analysis)

    通过遍历 Git 提交历史，统计每个文件的修改次数。
    高频修改的文件往往是：
    1. 核心业务逻辑（重要性高）
    2. Bug 热点（不稳定性高）
    3. 频繁变更需求的模块

    Args:
        repo: GitPython Repo 对象
        max_commits: 分析的最大提交数（默认 100）

    Returns:
        dict: {文件路径: 修改次数}
    """
    churn_data = {}

    try:
        # 遍历最近的 max_commits 次提交
        commit_count = 0
        for commit in repo.iter_commits():
            if commit_count >= max_commits:
                break

            commit_count += 1

            # 对于每个提交，统计修改的文件
            try:
                # 获取父提交（用于 diff）
                if commit.parents:
                    parent = commit.parents[0]
                    # 计算 diff
                    diffs = parent.diff(commit)

                    for diff in diffs:
                        # a_path 是旧文件路径，b_path 是新文件路径
                        # 优先使用 b_path（新路径），如果不存在则使用 a_path
                        file_path = diff.b_path if diff.b_path else diff.a_path

                        if file_path:
                            churn_data[file_path] = churn_data.get(file_path, 0) + 1
                else:
                    # 首次提交，统计所有新增文件
                    for item in commit.tree.traverse():
                        if item.type == "blob":  # 只统计文件，不统计目录
                            churn_data[item.path] = churn_data.get(item.path, 0) + 1

            except Exception:
                # 某些提交可能无法解析，跳过
                continue

    except Exception:
        # 如果整个过程失败，返回空字典
        pass

    return churn_data


def clone_and_analyze(github_url):
    """克隆 GitHub 仓库到临时目录并分析（包含修改热度分析）"""
    temp_dir = None
    try:
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="codeinsight_")

        # 克隆仓库（完整历史，用于 Git Log 分析）
        # 注意：移除 depth=1 以获取完整历史
        repo = Repo.clone_from(github_url, temp_dir)

        # 1. 分析代码仓库（静态分析）
        df = analyze_codebase(temp_dir)

        # 2. 分析文件修改热度（时间维度分析）
        churn_data = analyze_file_churn(repo, max_commits=100)

        # 3. 将修改热度合并到 DataFrame
        if churn_data:
            # 为 DataFrame 添加 churn_count 列
            df["churn_count"] = 0  # 默认为 0

            # 遍历 DataFrame，匹配文件路径
            for idx, row in df.iterrows():
                file_path = row["path"]
                # 将绝对路径转换为相对路径（相对于 temp_dir）
                try:
                    rel_path = os.path.relpath(file_path, temp_dir)
                    # 统一路径分隔符（Git 使用 /）
                    rel_path = rel_path.replace(os.sep, "/")

                    # 查找匹配的修改次数
                    if rel_path in churn_data:
                        df.at[idx, "churn_count"] = churn_data[rel_path]
                except ValueError:
                    # 路径转换失败，保持默认值 0
                    pass
        else:
            # 如果没有获取到 churn 数据，添加空列
            df["churn_count"] = 0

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


def determine_personality(df):
    """
    根据代码库特征判定'人格' - 数据叙事 (Data Storytelling)

    通过统计学特征给代码库贴上拟人化标签，让枯燥的数据变得生动有趣。
    """
    # 基础统计指标
    total_todos = df["todo"].sum()
    total_fixme = df["fixme"].sum()
    total_hack = df["hack"].sum()
    total_lines = df["lines"].sum()
    total_comments = df["comment_lines"].sum()
    avg_lines = df["lines"].mean() if len(df) > 0 else 0
    max_file_lines = df["lines"].max() if len(df) > 0 else 0

    # 语言多样性（扩展名种类数）
    unique_extensions = df["extension"].nunique()

    # 计算注释率（避免除以零）
    comment_ratio = total_comments / total_lines if total_lines > 0 else 0

    # 检测是否混合了多种常见语言
    extensions_set = set(df["extension"].unique())
    web_langs = {".html", ".css", ".js", ".jsx", ".ts", ".tsx", ".vue"}
    backend_langs = {".py", ".java", ".go", ".rb", ".php", ".cs"}
    has_web = len(extensions_set & web_langs) > 0
    has_backend = len(extensions_set & backend_langs) > 0
    is_multi_lang = has_web and has_backend

    # ============================================================
    # 人格判定规则引擎（优先级从高到低）
    # ============================================================

    # 1. 瑞士军刀 - 多语言混杂
    if unique_extensions >= 8 or is_multi_lang:
        return (
            "🔪 瑞士军刀 (The Swiss Army Knife)",
            f"代码库使用了 {unique_extensions} 种文件类型，从前端到后端无所不能，堪称全栈战士！",
            "success",  # 配色类型
        )

    # 2. 拖延症晚期 - 大量 TODO
    if total_todos > 20:
        return (
            "⏰ 拖延症晚期 (The Procrastinator)",
            f"发现 {total_todos} 个 TODO 标签！建议先把坑填了再挖新的，不然技术债会滚雪球。",
            "error",
        )

    # 3. 梦想家 - 中等 TODO
    if total_todos > 10:
        return (
            "💭 梦想家 (The Dreamer)",
            f"有 {total_todos} 个 TODO，充满了未来的可能性。想法很多，落地需努力！",
            "warning",
        )

    # 4. 巨石强森 - 超大文件
    if max_file_lines > 800:
        return (
            "🗿 巨石强森 (The Monolith)",
            f"最大文件达到 {max_file_lines} 行！喜欢把所有逻辑塞进一个文件，极其强壮但也难以撼动。建议考虑拆分。",
            "warning",
        )

    # 5. 高冷独行侠 - 极低注释率
    if comment_ratio < 0.01 and total_lines > 100:
        return (
            "❄️ 高冷独行侠 (The Silent Genius)",
            f"注释率仅 {comment_ratio*100:.1f}%，不喜欢解释，代码高效但难以接近。建议增加必要注释。",
            "info",
        )

    # 6. 神秘人 - 低注释率
    if comment_ratio < 0.05 and total_lines > 100:
        return (
            "🕵️ 神秘人 (The Mystery)",
            f"注释率 {comment_ratio*100:.1f}%，只有上帝知道他在写什么。代码就是最好的文档（真的吗？）",
            "info",
        )

    # 7. 技术债收藏家 - 大量 FIXME/HACK
    if (total_fixme + total_hack) > 10:
        return (
            "🏦 技术债收藏家 (The Debt Collector)",
            f"发现 {total_fixme} 个 FIXME 和 {total_hack} 个 HACK，技术债务堆积如山。是时候偿还了！",
            "error",
        )

    # 8. 完美主义者 - 高注释率 + 低技术债
    if comment_ratio > 0.2 and total_todos < 5 and avg_lines < 300:
        return (
            "💎 完美主义者 (The Perfectionist)",
            f"注释率 {comment_ratio*100:.1f}%，技术债务少，文件大小适中。这是一个维护良好的代码库！",
            "success",
        )

    # 9. 极简主义者 - 文件少且小
    if len(df) < 20 and avg_lines < 150:
        return (
            "🎯 极简主义者 (The Minimalist)",
            f"仅 {len(df)} 个文件，平均 {avg_lines:.0f} 行。Less is more，追求极致简洁的代码风格。",
            "success",
        )

    # 10. 默认 - 实干家
    return (
        "⚙️ 实干家 (The Doer)",
        f"平衡感很好，{len(df)} 个文件，注释率 {comment_ratio*100:.1f}%，{total_todos} 个待办事项。是团队的中流砥柱！",
        "info",
    )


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

# 代码异味过滤器（仅在扫描后显示）
st.sidebar.markdown("---")
show_debt_filter = st.sidebar.checkbox(
    "🚨 只显示包含技术债务的文件", value=False, help="过滤包含 TODO/FIXME/HACK 的文件"
)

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

        # 本地文件夹没有 Git 历史分析，添加空的 churn_count 列
        if "churn_count" not in df.columns:
            df["churn_count"] = 0

    # 检查结果
    if df is None or df.empty:
        st.warning("⚠️ 未找到任何文件")
        st.stop()

    # --------------------------------------------------------
    # 🤖 仓库人格测试结果 (创新点：数据拟人化叙事)
    # --------------------------------------------------------
    personality, desc, color_type = determine_personality(df)

    # 在侧边栏醒目展示（使用大字体和边框）
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🧬 仓库人格测试")

    # 根据人格类型选择不同的提示框样式
    if color_type == "success":
        st.sidebar.success(f"**{personality}**\n\n{desc}")
    elif color_type == "warning":
        st.sidebar.warning(f"**{personality}**\n\n{desc}")
    elif color_type == "error":
        st.sidebar.error(f"**{personality}**\n\n{desc}")
    else:
        st.sidebar.info(f"**{personality}**\n\n{desc}")

    st.sidebar.markdown("---")

    # 在主界面顶部展示超大 Banner（最醒目的位置）
    st.markdown(f"# 🧬 {personality}")

    if color_type == "success":
        st.success(f"### {desc}", icon="✨")
    elif color_type == "warning":
        st.warning(f"### {desc}", icon="⚠️")
    elif color_type == "error":
        st.error(f"### {desc}", icon="🚨")
    else:
        st.info(f"### {desc}", icon="🤖")

    st.markdown("---")

    # 应用代码异味过滤器
    df_filtered = df.copy()
    if show_debt_filter:
        df_filtered = df_filtered[
            (df_filtered["todo"] > 0)
            | (df_filtered["fixme"] > 0)
            | (df_filtered["hack"] > 0)
        ]
        if df_filtered.empty:
            st.info("✨ 恭喜！没有发现技术债务标签")
            st.stop()

    st.success(
        f"✅ 扫描完成！共发现 {len(df)} 个文件"
        + (f"，其中 {len(df_filtered)} 个包含技术债务" if show_debt_filter else "")
    )

    # --------------------------------------------------------
    # 顶部 KPI 指标
    # --------------------------------------------------------
    st.markdown("### 📈 核心指标")

    col1, col2, col3, col4, col5 = st.columns(5)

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
        if not df[df["lines"] > 0].empty:
            main_lang = df.groupby("extension")["lines"].sum().idxmax()
            st.metric("🏆 主要语言", main_lang)
        else:
            st.metric("🏆 主要语言", "N/A")

    with col5:
        # 平均复杂度（仅 Python 文件）
        py_files = df[df["extension"] == ".py"]
        if not py_files.empty and py_files["complexity"].sum() > 0:
            avg_complexity = py_files["complexity"].mean()
            st.metric("🧠 平均复杂度", f"{avg_complexity:.2f}")
        else:
            st.metric("🧠 平均复杂度", "N/A")

    st.markdown("---")

    # --------------------------------------------------------
    # 可视化图表
    # --------------------------------------------------------
    chart_col1, chart_col2 = st.columns([2, 1])

    with chart_col1:
        st.markdown("### 🗺️ 代码结构热力图")

        # 过滤掉行数为 0 的文件（Treemap 需要正值）
        df_treemap = df_filtered[df_filtered["lines"] > 0].copy()

        if not df_treemap.empty:
            # 使用复杂度作为颜色（如果有Python文件）
            if df_treemap["complexity"].sum() > 0:
                fig_treemap = px.treemap(
                    df_treemap,
                    path=["extension", "filename"],
                    values="lines",
                    color="complexity",
                    color_continuous_scale="RdBu_r",  # 红蓝反转：蓝色=低复杂度，红色=高复杂度
                    title="文件结构（方块大小=代码行数，颜色=复杂度）",
                    hover_data={"complexity": ":.2f", "lines": True},
                )
            else:
                fig_treemap = px.treemap(
                    df_treemap,
                    path=["extension", "filename"],
                    values="lines",
                    color="lines",
                    color_continuous_scale="Blues",
                    title="文件结构（方块大小=代码行数）",
                )
            fig_treemap.update_layout(height=500)
            st.plotly_chart(fig_treemap, use_container_width=True)
        else:
            st.info("没有包含代码的文件可供展示")

    with chart_col2:
        st.markdown("### 🥧 语言分布")

        # 按扩展名统计行数
        lang_stats = df_filtered.groupby("extension")["lines"].sum().reset_index()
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

    # --------------------------------------------------------
    # 复杂度散点图（"屎山"定位器）
    # --------------------------------------------------------
    st.markdown("---")
    st.markdown('### 🎯 代码复杂度分析（"屎山"定位器）')

    df_complexity = df_filtered[
        (df_filtered["lines"] > 0) & (df_filtered["complexity"] > 0)
    ].copy()

    if not df_complexity.empty:
        # 为高复杂度文件添加颜色标记
        df_complexity['complexity_level'] = df_complexity['complexity'].apply(
            lambda x: '🔥 极高风险 (>50)' if x > 50 
            else '⚠️ 高复杂度 (>10)' if x > 10 
            else '✅ 正常'
        )
        
        # 定义颜色映射
        color_map = {
            '🔥 极高风险 (>50)': '#FF0000',  # 鲜红色
            '⚠️ 高复杂度 (>10)': '#FF8C00',   # 橙色
            '✅ 正常': '#4CAF50'              # 绿色
        }
        
        fig_scatter = px.scatter(
            df_complexity,
            x="lines",
            y="complexity",
            color="complexity_level",
            size="size_kb",
            hover_name="filename",
            hover_data={
                "lines": True,
                "complexity": ":.2f",
                "size_kb": ":.2f",
                "extension": True,
                "complexity_level": False,  # 不在 hover 中重复显示
            },
            title="代码行数 vs 复杂度（气泡大小=文件大小，颜色=风险等级）",
            labels={
                "lines": "代码行数",
                "complexity": "圈复杂度",
                "complexity_level": "风险等级",
            },
            color_discrete_map=color_map,
            category_orders={"complexity_level": ['✅ 正常', '⚠️ 高复杂度 (>10)', '🔥 极高风险 (>50)']},
        )

        # 添加警戒线
        fig_scatter.add_hline(
            y=10,
            line_dash="dash",
            line_color="orange",
            annotation_text="高复杂度警戒线 (10)",
            annotation_position="right",
        )
        
        # 添加极高风险警戒线
        if df_complexity["complexity"].max() > 50:
            fig_scatter.add_hline(
                y=50,
                line_dash="dash",
                line_color="red",
                annotation_text="极高风险线 (50)",
                annotation_position="right",
            )

        fig_scatter.update_layout(height=500)
        st.plotly_chart(fig_scatter, use_container_width=True)

        # 高复杂度文件警告
        extreme_complexity = df_complexity[df_complexity["complexity"] > 50].sort_values(
            "complexity", ascending=False
        )
        high_complexity = df_complexity[
            (df_complexity["complexity"] > 10) & (df_complexity["complexity"] <= 50)
        ].sort_values("complexity", ascending=False)
        
        if not extreme_complexity.empty:
            st.error(f"🚨 发现 {len(extreme_complexity)} 个极高风险文件（复杂度 > 50）！急需重构！")
            with st.expander("查看极高风险文件列表", expanded=True):
                st.dataframe(
                    extreme_complexity[["filename", "lines", "complexity", "extension"]],
                    column_config={
                        "filename": "文件名",
                        "lines": st.column_config.NumberColumn("代码行数", format="%d"),
                        "complexity": st.column_config.NumberColumn(
                            "复杂度", format="%.2f"
                        ),
                        "extension": "类型",
                    },
                    hide_index=True,
                    use_container_width=True,
                )
        
        if not high_complexity.empty:
            st.warning(f"⚠️ 发现 {len(high_complexity)} 个高复杂度文件（复杂度 10-50）")
            with st.expander("查看高复杂度文件列表", expanded=False):
                st.dataframe(
                    high_complexity[["filename", "lines", "complexity", "extension"]],
                    column_config={
                        "filename": "文件名",
                        "lines": st.column_config.NumberColumn("代码行数", format="%d"),
                        "complexity": st.column_config.NumberColumn(
                            "复杂度", format="%.2f"
                        ),
                        "extension": "类型",
                    },
                    hide_index=True,
                    use_container_width=True,
                )
        
        if extreme_complexity.empty and high_complexity.empty:
            st.success("✨ 太棒了！所有文件的复杂度都在健康范围内（≤10）")
    else:
        st.info("💡 没有检测到 Python 文件的复杂度数据")

    # --------------------------------------------------------
    # 文件修改热点地图（时间维度分析）
    # --------------------------------------------------------
    # 仅在分析 GitHub 仓库时显示（本地文件夹可能没有 Git 历史）
    if "churn_count" in df.columns and df["churn_count"].sum() > 0:
        st.markdown("---")
        st.markdown("### 🔥 文件修改热点地图（Most Unstable Files）")
        st.caption(
            "💡 高频修改的文件往往是：① 核心业务逻辑（重要性高） ② Bug 热点（不稳定性高） ③ 频繁变更需求的模块"
        )

        # 获取修改次数最多的前 10 个文件
        top_churn = (
            df_filtered[df_filtered["churn_count"] > 0]
            .nlargest(10, "churn_count")
            .copy()
        )

        if not top_churn.empty:
            # 创建柱状图
            fig_churn = px.bar(
                top_churn,
                x="churn_count",
                y="filename",
                orientation="h",
                color="churn_count",
                color_continuous_scale="Reds",
                title=f"Top 10 最不稳定的文件（基于最近 100 次提交）",
                labels={"churn_count": "修改次数", "filename": "文件名"},
                hover_data={
                    "filename": True,
                    "extension": True,
                    "lines": True,
                    "churn_count": True,
                },
            )

            fig_churn.update_layout(
                height=500,
                yaxis={"categoryorder": "total ascending"},  # 按修改次数排序
                showlegend=False,
            )

            st.plotly_chart(fig_churn, use_container_width=True)

            # 显示详细统计
            churn_col1, churn_col2, churn_col3 = st.columns(3)
            with churn_col1:
                st.metric("🔄 总修改次数", f"{df['churn_count'].sum():,}")
            with churn_col2:
                avg_churn = df[df["churn_count"] > 0]["churn_count"].mean()
                st.metric("📊 平均修改次数", f"{avg_churn:.1f}")
            with churn_col3:
                max_churn = df["churn_count"].max()
                st.metric("🏆 最高修改次数", f"{max_churn}")

            # 高频修改文件警告
            high_churn = df_filtered[df_filtered["churn_count"] > 10].sort_values(
                "churn_count", ascending=False
            )
            if not high_churn.empty:
                st.warning(
                    f"⚠️ 发现 {len(high_churn)} 个高频修改文件（修改次数 > 10），建议重点关注稳定性"
                )
                with st.expander("查看高频修改文件列表", expanded=False):
                    st.dataframe(
                        high_churn[["filename", "extension", "lines", "churn_count"]],
                        column_config={
                            "filename": "文件名",
                            "extension": "类型",
                            "lines": st.column_config.NumberColumn(
                                "代码行数", format="%d"
                            ),
                            "churn_count": st.column_config.NumberColumn(
                                "修改次数", format="%d"
                            ),
                        },
                        hide_index=True,
                        use_container_width=True,
                    )
        else:
            st.info("💡 所有文件修改次数均为 0 或已被过滤")

    st.markdown("---")

    # --------------------------------------------------------
    # 技术债务扫描结果
    # --------------------------------------------------------
    total_debt = df["todo"].sum() + df["fixme"].sum() + df["hack"].sum()

    if total_debt > 0:
        st.markdown("### 🚨 技术债务扫描")

        debt_col1, debt_col2, debt_col3 = st.columns(3)
        with debt_col1:
            st.metric("📌 TODO 标签", f"{df['todo'].sum()}")
        with debt_col2:
            st.metric("🔧 FIXME 标签", f"{df['fixme'].sum()}")
        with debt_col3:
            st.metric("⚠️ HACK 标签", f"{df['hack'].sum()}")

        # 待办事项列表
        debt_files = df[(df["todo"] > 0) | (df["fixme"] > 0) | (df["hack"] > 0)].copy()
        debt_files["total_debt"] = (
            debt_files["todo"] + debt_files["fixme"] + debt_files["hack"]
        )
        debt_files = debt_files.sort_values("total_debt", ascending=False)

        with st.expander(
            f"📋 待办事项列表（{len(debt_files)} 个文件包含技术债务）", expanded=True
        ):
            st.dataframe(
                debt_files[
                    ["filename", "extension", "todo", "fixme", "hack", "total_debt"]
                ],
                column_config={
                    "filename": "文件名",
                    "extension": "类型",
                    "todo": st.column_config.NumberColumn("TODO", format="%d"),
                    "fixme": st.column_config.NumberColumn("FIXME", format="%d"),
                    "hack": st.column_config.NumberColumn("HACK", format="%d"),
                    "total_debt": st.column_config.NumberColumn("总计", format="%d"),
                },
                hide_index=True,
                use_container_width=True,
            )

    st.markdown("---")

    # --------------------------------------------------------
    # 文件详情表格
    # --------------------------------------------------------
    st.markdown("### 📋 文件详情")

    # 排序选项
    sort_col1, sort_col2 = st.columns([1, 3])
    with sort_col1:
        # 如果有 churn_count 列，添加到排序选项
        sort_options = ["lines", "complexity", "size_kb", "filename"]
        if "churn_count" in df.columns:
            sort_options.insert(0, "churn_count")

        sort_by = st.selectbox("排序依据", sort_options)

    df_display = df_filtered.sort_values(sort_by, ascending=False)

    # 根据是否有 churn_count 列动态配置列
    column_config = {
        "filename": "文件名",
        "extension": "扩展名",
        "size_kb": st.column_config.NumberColumn("大小 (KB)", format="%.2f"),
        "path": "完整路径",
        "lines": st.column_config.NumberColumn("代码行数", format="%d"),
        "complexity": st.column_config.NumberColumn("复杂度", format="%.2f"),
        "todo": st.column_config.NumberColumn("TODO", format="%d"),
        "fixme": st.column_config.NumberColumn("FIXME", format="%d"),
        "hack": st.column_config.NumberColumn("HACK", format="%d"),
    }

    if "churn_count" in df.columns:
        column_config["churn_count"] = st.column_config.NumberColumn(
            "修改次数", format="%d"
        )

    st.dataframe(
        df_display,
        column_config=column_config,
        use_container_width=True,
        height=400,
    )

    # --------------------------------------------------------
    # Top 10 巨型文件
    # --------------------------------------------------------
    st.markdown("### 🔥 Top 10 巨型文件")

    # 根据是否有 churn_count 动态选择显示列
    columns_to_show = ["filename", "extension", "lines", "complexity", "size_kb"]
    if "churn_count" in df.columns:
        columns_to_show.append("churn_count")

    top_files = df_filtered.nlargest(10, "lines")[columns_to_show]

    # 动态配置列
    top_files_config = {
        "filename": "文件名",
        "extension": "扩展名",
        "lines": st.column_config.NumberColumn("代码行数", format="%d"),
        "complexity": st.column_config.NumberColumn("复杂度", format="%.2f"),
        "size_kb": st.column_config.NumberColumn("大小 (KB)", format="%.2f"),
    }

    if "churn_count" in df.columns:
        top_files_config["churn_count"] = st.column_config.NumberColumn(
            "修改次数", format="%d"
        )

    st.dataframe(
        top_files,
        column_config=top_files_config,
        use_container_width=True,
        hide_index=True,
    )

else:
    # 欢迎界面
    st.markdown(
        """
    ## 👋 欢迎使用 CodeInsight
    
    CodeInsight 是一款代码仓库健康度分析工具，支持分析 **GitHub 公开仓库**和**本地项目**：
    
    ### 🎯 核心功能
    
    - 🌐 **GitHub 仓库分析** - 输入任何公开仓库链接即可分析
    - 📊 **可视化代码分布** - 通过热力图直观展示文件结构
    - 📈 **核心指标统计** - 代码行数、文件数、项目大小一目了然
    - 🥧 **语言分布分析** - 了解项目使用的编程语言占比
    - 🔥 **巨型文件定位** - 快速发现需要重构的大文件
    - 🧠 **代码复杂度分析** - Python 文件的圈复杂度检测
    - 🚨 **技术债务扫描** - TODO/FIXME/HACK 标签统计
    
    ### ✨ 创新功能
    
    - 🧬 **仓库人格测试** - 数据拟人化叙事，10 种代码库性格类型
    - 🔥 **文件修改热点地图** - 基于 Git Log 的时间维度分析，发现最不稳定的文件
    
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
