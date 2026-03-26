# 对话记录向量化系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Ollama Required](https://img.shields.io/badge/Ollama-Required-orange.svg)](https://ollama.ai)

一个高效、智能的对话记录向量化系统，能够自动从原始对话文件中提取、清理、向量化对话内容，并提供统一的搜索接口。

## ✨ 特性

- **数据完整性**：直接从原始session文件提取，不丢失任何对话
- **处理智能化**：智能过滤、清理、去重
- **存储高效化**：压缩存储，空间利用率高
- **搜索统一化**：新旧数据统一搜索接口
- **维护自动化**：定时任务自动运行
- **跨机器部署**：支持多种部署方案

## 🚀 快速开始

### 安装要求
- Python 3.8+
- [Ollama](https://ollama.ai) (运行 `ollama pull nomic-embed-text:latest`)
- Linux/Unix 系统

### 一键安装
```bash
# 克隆仓库
git clone https://github.com/yourusername/vectorize-system.git
cd vectorize-system

# 运行安装脚本
chmod +x scripts/install.sh
./scripts/install.sh
```

### 基本使用
```bash
# 向量化对话文件
python src/session_vectorizer.py vectorize

# 搜索历史对话
python src/unified_search.py "搜索关键词"

# 查看系统状态
python src/unified_search.py --stats
```

## 📁 项目结构

```
vectorize-system/
├── src/                    # 核心源代码
│   ├── session_vectorizer.py   # 向量化引擎
│   ├── unified_search.py       # 统一搜索工具
│   ├── simple_session_search.py # 简化搜索
│   ├── realtime_vectorize.py   # 实时处理
│   └── smart_vectorize.py      # 智能向量化
├── scripts/               # Shell脚本
│   ├── install.sh        # 安装脚本
│   └── auto_vectorize_v2.sh # 自动向量化
├── docs/                 # 文档
│   ├── 完整说明书.md     # 完整系统说明
│   ├── 快速入门指南.md   # 快速开始
│   ├── 技术架构文档.md   # 技术架构
│   └── API参考文档.md    # API文档
├── examples/             # 使用示例
├── tests/               # 测试文件
├── requirements.txt     # Python依赖
├── setup.py            # 打包配置
├── LICENSE             # 许可证
└── README.md           # 本文件
```

## 📚 详细文档

- [完整说明书](docs/对话记录向量化系统_完整说明书.md) - 系统完整说明
- [快速入门指南](docs/快速入门指南.md) - 5分钟快速开始
- [技术架构文档](docs/技术架构文档.md) - 系统架构设计
- [API参考文档](docs/API参考文档.md) - 所有API说明

## 🔧 配置说明

### 环境变量
```bash
export OLLAMA_HOST="http://localhost:11434"
export OLLAMA_MODEL="nomic-embed-text:latest"
export VECTORIZE_WORKDIR="/your/workspace"
```

### 定时任务
系统自动配置定时任务：
- 每6小时自动向量化
- 每天2:00自动备份

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 支持

如有问题，请：
1. 查看 [文档](docs/)
2. 提交 [Issue](https://github.com/yourusername/vectorize-system/issues)
3. 查看示例代码 [examples/](examples/)

---

**对话记录向量化系统** - 让历史对话搜索变得简单高效！ 🚀
