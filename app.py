import os
import pandas as pd
import streamlit as st
import tempfile
import shutil
import plotly.express as px
import subprocess

# 尝试导入 GitPython
try:
    from git import Repo
    GIT_PYTHON_AVAILABLE = True
except ImportError:
    GIT_PYTHON_AVAILABLE = False

st.set_page_config(page_title="Codebase Insight Pro", layout="wide", page_icon="🔍")

# ==========================================
# 核心工具函数
# ==========================================

def check_git_installed():
    """检查系统是否安装了 Git"""
    try:
        subprocess.run(
            ["git", "--version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def is_binary_file(file_path):
    """
    通过读取文件头检测是否为二进制文件。
    如果在前 1024 字节中发现 null 字节，通常认为是二进制文件。
    """
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(1024)
            return b"\x00" in chunk
    except Exception:
        return True  # 读取失败视为非文本

def analyze_codebase(directory):
    """
    遍历指定目录，收集代码库统计信息。
    """
    data = []
    
    # 定义需要跳过的目录
    skip_dirs = {
        ".git", "__pycache__", "venv", ".idea", "node_modules", 
        ".pytest_cache", ".mypy_cache", "build", "dist", "target", 
        "bin", "obj", ".vscode", ".github", "site-packages"
    }

    for root, dirs, files in os.walk(directory):
        # 修改 dirs 列表以跳过特定目录（必须原地修改）
        dirs[:] = [d for d in dirs if d not in skip_dirs]

        for file in files:
            file_path = os.path.join(root, file)
            
            # 获取基本信息
            try:
                size_kb = os.path.getsize(file_path) / 1024
            except OSError:
                continue

            name = file
            extension = os.path.splitext(file)[1].lower()
            
            lines = 0
            # 只有非二进制文件才尝试计算行数
            if not is_binary_file(file_path):
                # 尝试不同的编码
                encodings = ['utf-8', 'latin-1', 'gbk']
                for enc in encodings:
                    try:
                        with open(file_path, "r", encoding=enc) as f:
                            lines = sum(1 for _ in f)
                        break  # 成功读取则跳出循环
                    except (UnicodeDecodeError, LookupError):
                        continue
            
            data.append({
                "文件名": name,
                "扩展名": extension,
                "文件大小KB": round(size_kb, 2),
                "代码行数": lines,
                "完整路径": file_path
            })

    return pd.DataFrame(data)

@st.cache_data(show_spinner=False, ttl=3600)
def process_github_repo(github_url):
    """
    专门用于处理 GitHub 仓库的缓存函数。
    包含：克隆 -> 分析 -> 清理 -> 返回数据
    """
    temp_dir = None
    try:
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="codeinsight_")
        
        # 克隆仓库
        Repo.clone_from(github_url, temp_dir, depth=1)
        
        # 分析代码
        df = analyze_codebase(directory=temp_dir)
        
        # 返回数据（不返回 DataFrame 对象本身，避免 Streamlit 哈希问题，虽然 DataFrame 支持）
        # 这里直接返回 DataFrame 是安全的
        return df, None
    except Exception as e:
        return None, str(e)
    finally:
        # 清理临时目录
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception:
                pass

# ==========================================
# 主界面逻辑
# ==========================================

def main():
    st.title("🔍 Codebase Insight Pro")
    st.markdown("### 全能代码库分析与可视化工具")

    # 环境检查
    if not GIT_PYTHON_AVAILABLE:
        st.error("❌ 未检测到 GitPython 库。请在 `requirements.txt` 中添加 `GitPython` 并重新部署。")
        st.stop()
    
    if not check_git_installed():
        st.warning("⚠️ 系统未检测到 Git 可执行文件。GitHub 仓库克隆功能将不可用。请确保服务器安装了 Git。")

    # 侧边栏配置
    st.sidebar.header("配置面板")
    mode = st.sidebar.radio("选择分析模式", ["📂 本地目录", "🐙 GitHub 仓库"])

    df = None
    error_message = None

    if mode == "📂 本地目录":
        directory = st.sidebar.text_input("输入本地文件夹路径", value=".")
        if st.sidebar.button("开始分析"):
            if os.path.isdir(directory):
                with st.spinner(f"正在分析目录: {directory}..."):
                    df = analyze_codebase(directory)
            else:
                st.error("❌ 无效的目录路径")

    elif mode == "🐙 GitHub 仓库":
        github_url = st.sidebar.text_input("输入 GitHub 仓库 URL")
        if st.sidebar.button("克隆并分析"):
            if github_url:
                if not check_git_installed():
                    st.error("❌ 无法克隆：未安装 Git")
                else:
                    with st.spinner("正在克隆并分析仓库（这可能需要一点时间）..."):
                        df, error_message = process_github_repo(github_url)
                        if error_message:
                            st.error(f"❌ 发生错误: {error_message}")
            else:
                st.warning("请输入有效的 GitHub URL")

    # 结果展示
    if df is not None and not df.empty:
        st.success(f"✅ 分析完成！共找到 {len(df)} 个文件。")

        # 1. 概览指标
        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        total_lines = df["代码行数"].sum()
        total_size = df["文件大小KB"].sum()
        top_lang = df["扩展名"].mode()[0] if not df["扩展名"].empty else "N/A"

        c1.metric("总代码行数", f"{total_lines:,}")
        c2.metric("总大小 (KB)", f"{total_size:,.2f}")
        c3.metric("主要语言类型", top_lang)

        # 2. 数据表格
        st.markdown("### 📄 文件详细列表")
        st.dataframe(df, use_container_width=True)

        # 3. 可视化图表
        st.markdown("---")
        st.subheader("📊 代码库可视化")
        
        tab1, tab2, tab3 = st.tabs(["语言分布 (饼图)", "文件大小 (树状图)", "代码行数 vs 大小 (散点图)"])

        with tab1:
            # 按扩展名分组
            lang_stats = df.groupby("扩展名")["代码行数"].sum().reset_index()
            fig_pie = px.pie(lang_stats, values="代码行数", names="扩展名", title="按代码行数分布的语言占比")
            st.plotly_chart(fig_pie, use_container_width=True)

        with tab2:
            # 树状图需要非空路径
            if "完整路径" in df.columns:
                # 简化路径显示
                df["显示路径"] = df["完整路径"].apply(lambda p: os.path.basename(p))
                fig_tree = px.treemap(
                    df, 
                    path=[px.Constant("Project"), "扩展名", "文件名"], 
                    values="文件大小KB",
                    title="文件大小层级分布 (Treemap)"
                )
                st.plotly_chart(fig_tree, use_container_width=True)

        with tab3:
            fig_scatter = px.scatter(
                df, 
                x="代码行数", 
                y="文件大小KB", 
                color="扩展名", 
                hover_data=["文件名"],
                title="代码行数与文件大小的关系"
            )
            st.plotly_chart(fig_scatter, use_container_width=True)

    elif df is not None and df.empty:
        st.warning("⚠️ 该目录下没有找到符合条件的文件。")

if __name__ == "__main__":
    main()
