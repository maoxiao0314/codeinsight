# 更新日志 (CHANGELOG)

本文档记录 CodeInsight 项目的所有重要更改。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## [1.0.0] - 2025-12-28

### ✨ 新增功能

- **双模式分析**
  - GitHub 公开仓库分析功能
  - 本地文件夹扫描功能
  
- **核心指标展示**
  - 总代码行数统计
  - 文件数量统计
  - 项目总大小计算
  - 主要编程语言识别

- **可视化图表**
  - 代码结构热力图 (Plotly Treemap)
  - 语言分布饼图
  - 文件详情数据表（支持排序）

- **高级功能**
  - Top 10 巨型文件定位
  - 智能目录过滤（跳过 .git, node_modules 等）
  - 二进制文件容错处理
  - GitHub 仓库自动克隆和清理

### 🎨 用户界面

- 侧边栏配置面板
- 响应式布局设计
- 交互式图表
- 加载状态提示
- 错误处理和友好提示

### ⚙️ 技术实现

- 基于 Streamlit 1.45.1 框架
- 使用 Pandas 进行数据处理
- Plotly Express 可视化
- GitPython 实现仓库克隆
- @st.cache_data 性能优化

### 📚 文档

- 完整的 README.md 项目说明
- DEPLOYMENT.md 云端部署指南
- LICENSE (MIT)
- .streamlit/config.toml 配置文件

### 🚀 部署

- 成功部署到 Streamlit Community Cloud
- 支持自动重新部署
- 配置 Git 忽略规则
- 添加项目徽章

### 🔧 配置文件

- requirements.txt - Python 依赖清单
- .gitignore - Git 忽略规则
- .streamlit/config.toml - Streamlit 主题配置
- .github/copilot-instructions.md - AI 助手指南

---

## [未来计划]

### 🎯 待开发功能

- [ ] 添加代码复杂度分析
- [ ] 支持更多可视化图表（趋势图、依赖图）
- [ ] 导出分析报告（PDF/Excel）
- [ ] 支持私有仓库（需要 GitHub Token）
- [ ] 代码质量评分系统
- [ ] 多仓库对比功能
- [ ] 历史趋势分析
- [ ] 自定义过滤规则

### 💡 优化计划

- [ ] 添加应用截图到 README
- [ ] 创建视频演示
- [ ] 性能优化（大型仓库处理）
- [ ] 国际化支持（i18n）
- [ ] 深色主题选项
- [ ] 移动端适配优化

### 📖 文档改进

- [ ] API 文档
- [ ] 贡献指南
- [ ] 最佳实践文档
- [ ] 故障排除 FAQ

---

## 版本说明

### 版本号格式：MAJOR.MINOR.PATCH

- **MAJOR**: 不兼容的 API 修改
- **MINOR**: 向下兼容的功能性新增
- **PATCH**: 向下兼容的问题修正

---

**最后更新**: 2025年12月28日  
**项目状态**: ✅ 稳定版本，已部署上线  
**维护者**: maochuanjun
