# 🧠 MarkdownMind Pro

<div align="center">

**AI驱动的Markdown文档智能分析与优化引擎**

**AI-Powered Markdown Document Intelligence Analysis & Optimization Engine**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

</div>

---

## 简体中文

### 🎉 项目介绍

**MarkdownMind Pro** 是一款轻量级、零依赖的Markdown文档智能分析与优化引擎，专为开发者和文档维护者设计。它能够自动检测文档中的问题、优化文档结构、生成美观的分析报告，让你的文档更加专业、规范、易读。

**灵感来源**：在日常开发中，我们发现维护高质量的Markdown文档是一项耗时且容易出错的任务。从失效链接到格式不一致，从结构混乱到SEO不友好，这些问题严重影响文档的专业性。MarkdownMind Pro 应运而生，旨在通过智能化工具解决这些痛点。

**自研差异化亮点**：
- 🚀 **零依赖架构**：仅需 PyYAML，无其他外部依赖
- 🎯 **12+ 智能检测规则**：覆盖标题、链接、代码块、表格等全方位检测
- ✨ **3级优化强度**：从安全修复到激进优化，满足不同场景需求
- 📊 **多格式报告**：支持 HTML（美观）、JSON（程序处理）、Markdown（易读）
- 🖥️ **交互式TUI**：友好的终端交互界面，无需记忆复杂命令

### ✨ 核心特性

| 特性 | 描述 | 状态 |
|------|------|------|
| 🔍 **文档健康度检测** | 自动检测 broken links、格式错误、可读性问题 | ✅ 可用 |
| 🎨 **智能结构优化** | 自动调整标题层级、优化目录结构、统一格式 | ✅ 可用 |
| 🔗 **链接完整性检查** | 检测失效链接、空链接、图片替代文本缺失 | ✅ 可用 |
| 📝 **代码块优化** | 检查代码块语言标识、格式标准化 | ✅ 可用 |
| 📊 **可视化报告** | 生成美观的HTML报告，支持深色/浅色主题 | ✅ 可用 |
| 🌐 **多语言支持** | 文档界面支持简体中文、繁体中文、英文 | ✅ 可用 |
| ⚡ **高性能处理** | 本地处理，无需联网，保护隐私 | ✅ 可用 |
| 🛠️ **可扩展规则** | 支持自定义检测规则，YAML配置 | ✅ 可用 |

### 🚀 快速开始

#### 环境要求

- **Python**: 3.8 或更高版本
- **操作系统**: Windows / macOS / Linux
- **依赖**: 仅需 PyYAML (≥6.0)

#### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/gitstq/MarkdownMind-Pro.git
cd MarkdownMind-Pro

# 安装依赖
pip install -r requirements.txt

# 或使用 pip 直接安装
pip install -e .
```

#### 快速使用

```bash
# 分析单个文档
python main.py analyze README.md

# 分析整个目录
python main.py analyze docs/

# 优化文档
python main.py optimize README.md --output optimized.md

# 生成HTML报告
python main.py report docs/ --format html

# 启动交互式界面
python main.py tui
```

### 📖 详细使用指南

#### 1. 文档分析

```bash
# 基础分析
markdownmind analyze README.md

# 指定输出格式
markdownmind analyze README.md --format json --output result.json

# 启用/禁用特定规则
markdownmind analyze README.md --rules heading-hierarchy broken-link
markdownmind analyze README.md --exclude trailing-whitespace
```

#### 2. 文档优化

```bash
# 标准优化
markdownmind optimize README.md --output optimized.md

# 安全级别（仅修复明显问题）
markdownmind optimize README.md --output optimized.md --fix-level safe

# 激进优化（可能改变文档结构）
markdownmind optimize README.md --output optimized.md --fix-level aggressive
```

#### 3. 报告生成

```bash
# HTML报告（推荐）
markdownmind report docs/ --format html --output report/

# JSON报告
markdownmind report docs/ --format json

# Markdown报告
markdownmind report docs/ --format markdown
```

#### 4. 配置文件

```bash
# 生成默认配置文件
markdownmind init

# 生成的 .markdownmind.yml 示例：
```

```yaml
rules:
  heading-hierarchy:
    enabled: true
    severity: warning
  broken-link:
    enabled: true
    severity: error

optimization:
  default_level: normal
  auto_toc: true
  min_headings_for_toc: 3
```

### 💡 设计思路与迭代规划

#### 设计理念

1. **简洁至上**：零依赖架构，降低使用门槛
2. **智能检测**：基于规则的静态分析，无需AI模型
3. **渐进优化**：3级优化强度，让用户掌控变更范围
4. **隐私优先**：本地处理，文档不上传云端

#### 技术选型

- **Python 3.8+**: 广泛兼容，生态丰富
- **PyYAML**: 唯一外部依赖，用于配置管理
- **正则表达式**: 高效解析Markdown结构
- **Dataclasses**: 清晰的数据模型设计

#### 后续迭代计划

- [ ] 支持插件系统，允许自定义规则
- [ ] 集成 LLM 进行智能内容建议
- [ ] 支持 Git 钩子，实现提交前检查
- [ ] 提供 VS Code 扩展
- [ ] 支持更多文档格式（AsciiDoc、reStructuredText）

### 📦 打包与部署

#### 作为 Python 包使用

```bash
# 安装
pip install markdownmind

# 使用
markdownmind --help
mdmind analyze README.md
```

#### 独立可执行文件

```bash
# 使用 PyInstaller 打包
pip install pyinstaller
pyinstaller --onefile main.py --name markdownmind

# 生成的可执行文件在 dist/ 目录
```

### 🤝 贡献指南

我们欢迎所有形式的贡献！

1. **Fork** 本仓库
2. 创建你的 **Feature Branch** (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启一个 **Pull Request**

#### 提交规范

- `feat:` 新功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### 📄 开源协议

本项目基于 [MIT](LICENSE) 协议开源。

---

## 繁體中文

### 🎉 專案介紹

**MarkdownMind Pro** 是一款輕量級、零依賴的Markdown文件智慧分析與最佳化引擎，專為開發者和文件維護者設計。

### ✨ 核心特性

- 🔍 **文件健康度檢測** - 自動檢測失效連結、格式錯誤
- 🎨 **智慧結構最佳化** - 自動調整標題層級、最佳化目錄結構
- 📊 **視覺化報告** - 生成美觀的HTML報告
- ⚡ **高效能處理** - 本地處理，無需連網

### 🚀 快速開始

```bash
# 安裝
pip install -r requirements.txt

# 分析文件
python main.py analyze README.md

# 最佳化文件
python main.py optimize README.md --output optimized.md
```

---

## English

### 🎉 Introduction

**MarkdownMind Pro** is a lightweight, zero-dependency Markdown document intelligence analysis and optimization engine designed for developers and documentation maintainers.

### ✨ Key Features

- 🔍 **Document Health Check** - Automatically detect broken links, formatting errors
- 🎨 **Smart Structure Optimization** - Auto-adjust heading hierarchy, optimize TOC
- 📊 **Visual Reports** - Generate beautiful HTML reports
- ⚡ **High Performance** - Local processing, no internet required

### 🚀 Quick Start

```bash
# Install
pip install -r requirements.txt

# Analyze document
python main.py analyze README.md

# Optimize document
python main.py optimize README.md --output optimized.md
```

---

<div align="center">

**Made with ❤️ by MarkdownMind Team**

[Report Bug](https://github.com/gitstq/MarkdownMind-Pro/issues) · [Request Feature](https://github.com/gitstq/MarkdownMind-Pro/issues)

</div>
