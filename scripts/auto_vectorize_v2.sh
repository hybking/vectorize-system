#!/bin/bash
# 自动向量化脚本 v2 - 处理原始session文件

LOG_FILE="/root/.openclaw/workspace/vectorize_v2.log"
VECTORIZE_SCRIPT="/root/.openclaw/workspace/session_vectorizer.py"

echo "=== 自动向量化开始 (v2): $(date) ===" >> "$LOG_FILE"

# 检查 Ollama 是否运行
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "错误: Ollama 服务未运行" >> "$LOG_FILE"
    exit 1
fi

# 运行向量化
cd /root/.openclaw/workspace
python3 "$VECTORIZE_SCRIPT" vectorize >> "$LOG_FILE" 2>&1

echo "=== 自动向量化完成: $(date) ===" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

# 显示统计信息
python3 "$VECTORIZE_SCRIPT" stats >> "$LOG_FILE" 2>&1