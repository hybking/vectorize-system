# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-03-26

### Added
- 初始发布：对话记录向量化系统
- 核心功能：session_vectorizer.py - 向量化引擎
- 搜索功能：unified_search.py - 统一搜索工具
- 安装脚本：install.sh - 一键安装
- 完整文档：docs/ - 中文技术文档
- 使用示例：examples/ - 快速开始示例
- 单元测试：tests/ - 基础测试

### Features
- 智能对话提取：从原始session文件提取对话
- 文本清理：自动过滤metadata和代码块
- 增量更新：避免重复处理相同文件
- 压缩存储：gzip压缩，节省空间
- 统一搜索：合并新旧向量存储搜索
- 定时任务：每6小时自动向量化

### Technical
- Python 3.8+ 支持
- Ollama 集成 (nomic-embed-text模型)
- MIT 许可证
- GitHub Actions 自动化
- Docker 支持
