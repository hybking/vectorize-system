# 对话记录向量化系统 - API参考文档

## 📚 概述

本文档提供对话记录向量化系统所有脚本和工具的API参考，包括参数说明、返回值、使用示例等。

---

## 🐍 Python脚本API

### 1. session_vectorizer.py

#### 1.1 命令行接口
```bash
# 基本用法
python3 session_vectorizer.py <action> [options]

# 可用action
vectorize    # 向量化文件
search       # 搜索对话
stats        # 显示统计
test         # 测试功能
```

#### 1.2 参数说明
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `action` | string | 必填 | 执行的操作 |
| `--query` | string | 无 | 搜索查询（search时必填） |
| `--limit` | int | 10 | 搜索结果数量 |
| `--files` | int | 无 | 限制处理的文件数量 |
| `--min-similarity` | float | 0.3 | 最小相似度（搜索时） |

#### 1.3 使用示例
```bash
# 向量化所有文件
python3 session_vectorizer.py vectorize

# 只处理5个文件
python3 session_vectorizer.py vectorize --files 5

# 搜索对话
python3 session_vectorizer.py search "美利坚" --limit 5

# 显示统计
python3 session_vectorizer.py stats
```

#### 1.4 Python API
```python
from session_vectorizer import SessionVectorizer

# 初始化
vectorizer = SessionVectorizer()

# 检查服务
if vectorizer.check_ollama():
    print("Ollama服务正常")

# 向量化文件
vectorizer.vectorize_all(limit_files=5)

# 搜索
results = vectorizer.search("搜索词", limit=10)
for result in results:
    print(f"相似度: {result['similarity']:.4f}")
    print(f"内容: {result['text']}")

# 获取统计
print(f"总对话数: {len(vectorizer.vector_data['conversations'])}")
```

### 2. unified_search.py

#### 2.1 命令行接口
```bash
# 基本用法
python3 unified_search.py [query] [options]

# 如果没有query参数，显示帮助
```

#### 2.2 参数说明
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `query` | string | 可选 | 搜索查询 |
| `--limit` | int | 15 | 结果数量 |
| `--stats` | bool | False | 显示统计信息 |
| `--date` | string | 无 | 按日期搜索 (YYYY-MM-DD) |

#### 2.3 使用示例
```bash
# 搜索对话
python3 unified_search.py "美利坚 300年"

# 按日期搜索
python3 unified_search.py --date 2026-03-24

# 显示统计
python3 unified_search.py --stats

# 搜索并限制结果
python3 unified_search.py "何足论" --limit 5
```

#### 2.4 Python API
```python
from unified_search import UnifiedSearch

# 初始化
searcher = UnifiedSearch()

# 搜索
results = searcher.search_all("搜索词", limit=20)
for i, result in enumerate(results, 1):
    print(f"{i}. [{result['source']}] {result['text'][:100]}...")

# 获取统计
searcher.stats()
```

### 3. simple_session_search.py

#### 3.1 命令行接口
```bash
# 基本用法
python3 simple_session_search.py [query] [options]
```

#### 3.2 参数说明
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `query` | string | 可选 | 搜索查询 |
| `--limit` | int | 10 | 结果数量 |
| `--stats` | bool | False | 显示统计信息 |
| `--date` | string | 无 | 按日期搜索 (YYYY-MM-DD) |

#### 3.3 使用示例
```bash
# 搜索对话
python3 simple_session_search.py "向量化系统"

# 显示统计
python3 simple_session_search.py --stats

# 按日期搜索
python3 simple_session_search.py --date 2026-03-26 --limit 20
```

#### 3.4 Python API
```python
from simple_session_search import SimpleSessionSearch

# 初始化
searcher = SimpleSessionSearch()

# 关键词搜索
results = searcher.keyword_search("搜索词", limit=10)
for result in results:
    print(f"匹配度: {result['score']:.2f}")
    print(f"时间: {result['time']}")
    print(f"内容: {result['text']}")

# 按日期搜索
date_results = searcher.search_by_date("2026-03-24", limit=20)

# 获取统计
searcher.stats()
```

### 4. realtime_vectorize.py

#### 4.1 命令行接口
```bash
# 基本用法
python3 realtime_vectorize.py <action> [options]
```

#### 4.2 参数说明
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `action` | string | 必填 | process/search/stats |
| `--query` | string | 无 | 搜索查询（search时必填） |
| `--limit` | int | 10 | 结果数量 |

#### 4.3 使用示例
```bash
# 处理最新文件
python3 realtime_vectorize.py process

# 实时搜索（自动处理最新文件）
python3 realtime_vectorize.py search "最新话题"

# 显示统计
python3 realtime_vectorize.py stats
```

#### 4.4 Python API
```python
from realtime_vectorize import process_latest_file, search_with_realtime

# 处理最新文件
success = process_latest_file()
if success:
    print("实时处理完成")

# 实时搜索
results = search_with_realtime("搜索词", limit=10)
print(f"找到 {len(results)} 个结果")
```

### 5. smart_vectorize.py

#### 5.1 命令行接口
```bash
# 基本用法
python3 smart_vectorize.py [options]
```

#### 5.2 参数说明
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--after-date` | string | 2026-03-19 | 只处理此日期之后的文件 |
| `--limit` | int | 无 | 限制文件数量 |
| `--dry-run` | bool | False | 只显示，不执行 |

#### 5.3 使用示例
```bash
# 处理3月20日之后的文件
python3 smart_vectorize.py --after-date 2026-03-20

# 只处理5个文件
python3 smart_vectorize.py --after-date 2026-03-19 --limit 5

# 干运行测试
python3 smart_vectorize.py --after-date 2026-03-24 --dry-run
```

---

## 🐚 Shell脚本API

### 1. auto_vectorize_v2.sh

#### 1.1 命令行接口
```bash
# 基本用法
./auto_vectorize_v2.sh
```

#### 1.2 环境变量
| 变量 | 默认值 | 说明 |
|------|--------|------|
| `LOG_FILE` | vectorize_v2.log | 日志文件路径 |
| `VECTORIZE_SCRIPT` | session_vectorizer.py | 向量化脚本路径 |

#### 1.3 使用示例
```bash
# 直接运行
cd /your/workspace
./auto_vectorize_v2.sh

# 指定日志文件
LOG_FILE="/tmp/vectorize.log" ./auto_vectorize_v2.sh

# 后台运行
nohup ./auto_vectorize_v2.sh > /dev/null 2>&1 &
```

#### 1.4 返回值
| 返回值 | 说明 |
|--------|------|
| 0 | 成功 |
| 1 | Ollama服务未运行 |
| 2 | 脚本执行错误 |

### 2. 环境配置脚本

#### 2.1 设置环境变量
```bash
# 设置工作目录
export VECTORIZE_WORKDIR="/your/workspace"

# 设置Ollama主机
export OLLAMA_HOST="http://localhost:11434"

# 设置日志级别
export LOG_LEVEL="INFO"
```

---

## 🔌 外部服务API

### 1. Ollama API

#### 1.1 嵌入向量API
```bash
# 获取文本向量
curl http://localhost:11434/api/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nomic-embed-text:latest",
    "prompt": "要向量化的文本",
    "stream": false
  }'

# 响应示例
{
  "embedding": [0.123, 0.456, ...]  # 768维向量
}
```

#### 1.2 服务状态API
```bash
# 检查服务状态
curl http://localhost:11434/api/tags

# 响应示例
{
  "models": [
    {
      "name": "nomic-embed-text:latest",
      "model": "nomic-embed-text:latest",
      "modified_at": "2026-03-19T19:59:44.877849371+08:00",
      "size": 274302450,
      "digest": "0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f"
    }
  ]
}
```

### 2. 系统监控API

#### 2.1 获取系统状态
```bash
# 检查向量存储状态
python3 -c "
import gzip, json, os
with gzip.open('vector_store_v2.json.gz', 'rt') as f:
    data = json.load(f)
print(f'对话数: {len(data[\"conversations\"])}')
print(f'文件大小: {os.path.getsize(\"vector_store_v2.json.gz\") / 1024 / 1024:.2f}MB')
"

# 检查处理进度
python3 -c "
import json
with open('processed_files.log', 'r') as f:
    data = json.load(f)
print(f'已处理文件: {len(data)}')
"
```

#### 2.2 性能监控
```bash
# 监控处理速度
time python3 session_vectorizer.py vectorize --files 1

# 监控搜索速度
time python3 unified_search.py "测试" --limit 5

# 监控内存使用
ps aux | grep "session_vectorizer" | awk '{print $4, $5, $6}'
```

---

## 📊 数据格式API

### 1. 向量存储格式

#### 1.1 读取向量存储
```python
import gzip
import json

# 读取压缩的向量存储
with gzip.open('vector_store_v2.json.gz', 'rt', encoding='utf-8') as f:
    data = json.load(f)

# 数据结构
print(f"版本: {data.get('version')}")
print(f"创建时间: {data.get('created_at')}")
print(f"对话数量: {len(data.get('conversations', []))}")

# 遍历对话
for conv in data.get('conversations', []):
    print(f"ID: {conv.get('id')}")
    print(f"角色: {conv.get('role')}")
    print(f"文本: {conv.get('text')[:100]}...")
    print(f"向量维度: {len(conv.get('embedding', []))}")
```

#### 1.2 写入向量存储
```python
import gzip
import json

# 准备数据
vector_store = {
    "version": "2.0",
    "created_at": "2026-03-26T20:00:00.000000",
    "conversations": [
        {
            "id": "test_1",
            "role": "user",
            "text": "测试对话",
            "timestamp": "2026-03-26T20:00:00.000000",
            "file": "test.jsonl",
            "line": 1,
            "hash": "abcd1234",
            "embedding": [0.1, 0.2, 0.3]  # 实际是768维
        }
    ],
    "metadata": {
        "total_conversations": 1,
        "last_updated": "2026-03-26T20:00:00.000000",
        "source": "test"
    }
}

# 压缩保存
with gzip.open('test_vector_store.json.gz', 'wt', encoding='utf-8') as f:
    json.dump(vector_store, f, ensure_ascii=False, indent=2)
```

### 2. 处理日志格式

#### 2.1 读取处理日志
```python
import json

# 读取处理日志
with open('processed_files.log', 'r') as f:
    processed_files = json.load(f)

# 查看处理记录
for file_hash, record in processed_files.items():
    print(f"文件: {record.get('file')}")
    print(f"处理时间: {record.get('processed_at')}")
    print(f"找到对话: {record.get('conversations_found')}")
```

#### 2.2 更新处理日志
```python
import json
import hashlib

# 读取现有日志
with open('processed_files.log', 'r') as f:
    processed_files = json.load(f)

# 添加新记录
filepath = "/path/to/file.jsonl"
with open(filepath, 'rb') as f:
    file_hash = hashlib.md5(f.read()).hexdigest()

processed_files[file_hash] = {
    "file": "file.jsonl",
    "processed_at": "2026-03-26T20:00:00.000000",
    "conversations_found": 42
}

# 保存更新
with open('processed_files.log', 'w') as f:
    json.dump(processed_files, f, indent=2)
```

### 3. 搜索结果格式

#### 3.1 统一搜索结果
```python
# unified_search.py 返回格式
results = [
    {
        'score': 2.5,                    # 匹配度分数
        'text': '对话内容...',           # 对话文本（前300字符）
        'role': 'user',                  # 说话者角色
        'time': '2026-03-24 07:36:12',   # 格式化时间
        'source': 'new',                 # 数据源（new/old）
        'file': '文件名.jsonl'           # 来源文件
    }
]
```

#### 3.2 简化搜索结果
```python
# simple_session_search.py 返回格式
results = [
    {
        'score': 2.0,                    # 匹配度分数
        'text': '对话内容...',           # 对话文本（前300字符）
        'role': 'assistant',             # 说话者角色
        'time': '2026-03-26 09:00:29',   # 格式化时间
        'file': '文件名.jsonl',          # 来源文件
        'line': 40                       # 行号（如果可用）
    }
]
```

---

## 🧪 测试API

### 1. 单元测试
```python
# test_session_vectorizer.py
import unittest
from session_vectorizer import SessionVectorizer

class TestSessionVectorizer(unittest.TestCase):
    def setUp(self):
        self.vectorizer = SessionVectorizer()
    
    def test_clean_text(self):
        text = "Conversation info...\n实际内容"
        cleaned = self.vectorizer.clean_text(text)
        self.assertNotIn("Conversation info", cleaned)
        self.assertIn("实际内容", cleaned)
    
    def test_get_file_hash(self):
        # 创建测试文件
        with open("/tmp/test.txt", "w") as f:
            f.write("test content")
        
        hash1 = self.vectorizer.get_file_hash("/tmp/test.txt")
        hash2 = self.vectorizer.get_file_hash("/tmp/test.txt")
        self.assertEqual(hash1, hash2)

if __name__ == '__main__':
    unittest.main()
```

### 2. 集成测试
```bash
# 测试完整流程
#!/bin/bash
# test_integration.sh

echo "=== 集成测试开始 ==="

# 1. 清理测试环境
rm -f test_vector_store.json.gz test_processed.log

# 2. 运行向量化
python3 session_vectorizer.py vectorize --files 1

# 3. 测试搜索
python3 unified_search.py "测试" --limit 5

# 4. 验证结果
if [ -f "vector_store_v2.json.gz" ]; then
    echo "✅ 向量存储创建成功"
else
    echo "❌ 向量存储创建失败"
    exit 1
fi

echo "=== 集成测试完成 ==="
```

### 3. 性能测试
```python
# performance_test.py
import time
from session_vectorizer import SessionVectorizer

def test_performance():
    vectorizer = SessionVectorizer()
    
    # 测试向量化速度
    start = time.time()
    vectorizer.vectorize_all(limit_files=3)
    elapsed = time.time() - start
    
    print(f"处理3个文件耗时: {elapsed:.2f}秒")
    
    # 测试搜索速度
    start = time.time()
    for _ in range(