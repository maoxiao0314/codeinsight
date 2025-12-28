# 贡献指南 (CONTRIBUTING)

感谢你对 CodeInsight 项目的关注！我们欢迎所有形式的贡献。

## 🤝 如何贡献

### 报告问题 (Bug Reports)

如果你发现了 Bug，请：

1. 在 [Issues](https://github.com/maochuanjun/CodeInsight/issues) 中搜索，确保问题未被报告
2. 创建新 Issue，包含：
   - 清晰的标题
   - 详细的问题描述
   - 复现步骤
   - 预期行为 vs 实际行为
   - 环境信息（OS、Python 版本、依赖版本）
   - 截图或错误日志（如果适用）

### 功能建议 (Feature Requests)

我们欢迎新功能建议！请：

1. 在 Issues 中搜索，确保想法未被提出
2. 创建新 Issue，标签为 `enhancement`
3. 详细说明：
   - 功能的使用场景
   - 为什么这个功能有用
   - 可能的实现方案（可选）

### 提交代码 (Pull Requests)

#### 开发流程

1. **Fork 仓库**
   ```bash
   # 在 GitHub 上点击 Fork 按钮
   ```

2. **克隆到本地**
   ```bash
   git clone https://github.com/YOUR_USERNAME/CodeInsight.git
   cd CodeInsight
   ```

3. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```

4. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

5. **进行开发**
   - 遵循代码风格（见下文）
   - 添加必要的注释
   - 保持代码简洁

6. **测试**
   ```bash
   streamlit run app.py
   # 手动测试所有功能
   ```

7. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   # 或
   git commit -m "fix: resolve issue #123"
   ```

8. **推送到 GitHub**
   ```bash
   git push origin feature/your-feature-name
   ```

9. **创建 Pull Request**
   - 访问你的 Fork 仓库
   - 点击 "Compare & pull request"
   - 填写 PR 描述

#### Commit 信息规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 格式：

```
<type>(<scope>): <subject>

<body>

<footer>
```

**类型 (type)**：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 代码重构
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建/工具相关

**示例**：
```bash
feat(analysis): add code complexity calculation
fix(ui): resolve chart rendering issue on mobile
docs(readme): update installation instructions
```

## 📝 代码风格

### Python 代码规范

- 遵循 [PEP 8](https://pep8.org/)
- 使用 4 空格缩进
- 行长度限制 100 字符
- 使用有意义的变量名
- 添加类型提示（推荐）

### 代码格式化

推荐使用以下工具：

```bash
# 安装格式化工具
pip install black isort

# 格式化代码
black app.py
isort app.py
```

### 注释规范

```python
def analyze_codebase(directory):
    """
    扫描代码仓库，返回文件统计 DataFrame
    
    Args:
        directory (str): 要扫描的目录路径
        
    Returns:
        pd.DataFrame: 包含文件统计信息的 DataFrame，
                     列包括：filename, extension, size_kb, path, lines
    """
    # 实现代码...
```

## 🧪 测试

目前项目使用手动测试。未来计划添加自动化测试。

### 手动测试清单

提交 PR 前，请确保：

- [ ] GitHub 仓库分析功能正常
- [ ] 本地文件夹扫描功能正常
- [ ] 所有图表正常渲染
- [ ] KPI 指标计算正确
- [ ] 错误处理正常工作
- [ ] 在不同浏览器测试（Chrome, Firefox, Safari）
- [ ] 响应式布局正常

## 📚 文档

如果你的 PR 包含新功能：

- 更新 README.md
- 添加必要的代码注释
- 更新 CHANGELOG.md
- 考虑添加使用示例

## 🎯 优先级

我们特别欢迎以下方面的贡献：

1. **Bug 修复**
2. **性能优化**
3. **文档改进**
4. **UI/UX 优化**
5. **新可视化图表**
6. **代码质量分析功能**

## ❓ 需要帮助？

- 查看 [README.md](README.md) 了解项目概况
- 查看 [DEPLOYMENT.md](DEPLOYMENT.md) 了解部署流程
- 在 [Issues](https://github.com/maochuanjun/CodeInsight/issues) 中提问
- 查看已有的 PR 了解流程

## 📜 许可协议

贡献的代码将基于 [MIT License](LICENSE) 开源。

---

**感谢你的贡献！🎉**

每一个贡献，无论大小，都让 CodeInsight 变得更好！
