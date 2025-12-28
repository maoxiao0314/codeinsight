# ============================================================
# CodeInsight 自动部署助手
# ============================================================
# 使用方法: python deploy_helper.py
# ============================================================

import os
import sys
import subprocess

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def run_command(cmd, description):
    """执行命令并显示结果"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print(f"✅ {description} 成功!")
            if result.stdout.strip():
                print(result.stdout)
            return True
        else:
            print(f"❌ {description} 失败!")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def main():
    print_header("CodeInsight 云端部署助手 🚀")
    
    print("本工具将帮助你完成以下操作：")
    print("1. 检查 Git 状态")
    print("2. 配置 GitHub 远程仓库")
    print("3. 推送代码到 GitHub")
    print("4. 提供 Streamlit Cloud 部署指南\n")
    
    # 检查是否在正确的目录
    if not os.path.exists("app.py"):
        print("❌ 错误: 未找到 app.py 文件")
        print("请确保在项目根目录运行此脚本!")
        sys.exit(1)
    
    # 步骤 1: 检查 Git 状态
    print_header("步骤 1/4: 检查 Git 状态")
    run_command("git status", "检查 Git 状态")
    
    # 步骤 2: 配置远程仓库
    print_header("步骤 2/4: 配置 GitHub 远程仓库")
    print("📝 首先，请在 GitHub 创建一个新仓库:")
    print("   访问: https://github.com/new")
    print("   - 仓库名: codeinsight")
    print("   - 可见性: Public (公开)")
    print("   - 不要勾选任何初始化选项\n")
    
    input("按 Enter 继续，当你已经创建好 GitHub 仓库...")
    
    username = input("\n请输入你的 GitHub 用户名: ").strip()
    
    if not username:
        print("❌ 用户名不能为空!")
        sys.exit(1)
    
    remote_url = f"https://github.com/{username}/codeinsight.git"
    
    print(f"\n🔗 将配置远程仓库: {remote_url}")
    
    # 检查是否已有 remote
    result = subprocess.run("git remote", shell=True, capture_output=True, text=True)
    if "origin" in result.stdout:
        print("⚠️  检测到已存在的 origin，将先删除...")
        run_command("git remote remove origin", "删除旧的 origin")
    
    if run_command(f'git remote add origin {remote_url}', "添加远程仓库"):
        print("✅ 远程仓库配置成功!")
    
    # 步骤 3: 推送代码
    print_header("步骤 3/4: 推送代码到 GitHub")
    
    confirm = input("是否立即推送代码到 GitHub? (y/n): ").strip().lower()
    
    if confirm == 'y':
        print("\n正在推送代码...")
        if run_command("git branch -M main", "设置主分支为 main"):
            if run_command("git push -u origin main", "推送代码到 GitHub"):
                print("\n🎉 代码已成功推送到 GitHub!")
    else:
        print("\n⏭️  跳过推送，你可以稍后手动执行:")
        print(f"   git branch -M main")
        print(f"   git push -u origin main")
    
    # 步骤 4: Streamlit Cloud 部署指南
    print_header("步骤 4/4: 部署到 Streamlit Cloud")
    print("📦 接下来，访问 Streamlit Cloud 进行部署:\n")
    print("1. 访问: https://share.streamlit.io")
    print("2. 使用 GitHub 账号登录")
    print("3. 点击 'New app' 按钮")
    print("4. 填写部署信息:")
    print(f"   - Repository: {username}/codeinsight")
    print("   - Branch: main")
    print("   - Main file path: app.py")
    print("5. 点击 'Deploy!' 按钮\n")
    print("⏱️  等待 2-3 分钟，你的应用就会上线！\n")
    print(f"🌐 你的应用将在以下地址访问:")
    print(f"   https://codeinsight-{username}.streamlit.app")
    print("   (实际 URL 可能略有不同)\n")
    
    print_header("部署完成！🎉")
    print("📚 详细文档:")
    print("   - 快速开始: DEPLOY_QUICKSTART.md")
    print("   - 完整指南: DEPLOYMENT.md")
    print("   - 项目说明: README.md\n")
    print("💡 如有问题，请查看部署文档或访问 Streamlit 社区论坛。\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  部署已取消")
        sys.exit(0)
