#!/usr/bin/env python3
"""
改进版对话记录向量化工具
直接从原始session文件提取对话并向量化
支持增量更新和智能过滤
"""

import os
import json
import gzip
import time
from datetime import datetime, timedelta
from pathlib import Path
import requests
import hashlib

# 配置
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "nomic-embed-text:latest"
SESSIONS_DIR = "/root/.openclaw/agents/main/sessions"
VECTOR_STORE = "/root/.openclaw/workspace/vector_store_v2.json.gz"
PROCESSED_LOG = "/root/.openclaw/workspace/processed_files.log"

class SessionVectorizer:
    def __init__(self):
        self.vector_store_path = Path(VECTOR_STORE)
        self.processed_log_path = Path(PROCESSED_LOG)
        self.vector_data = self.load_vector_store()
        self.processed_files = self.load_processed_log()
        
    def check_ollama(self):
        """检查 Ollama 服务是否运行"""
        try:
            response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_embedding(self, text):
        """使用 Ollama 获取文本嵌入向量"""
        try:
            # 清理文本，去掉过长的内容
            clean_text = self.clean_text(text)
            if len(clean_text) < 10:
                return None
                
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": clean_text[:2000],  # 限制长度
                "stream": False
            }
            response = requests.post(f"{OLLAMA_HOST}/api/embeddings", 
                                   json=payload, timeout=30)
            if response.status_code == 200:
                return response.json()["embedding"]
            else:
                print(f"获取嵌入失败: {response.status_code}")
                return None
        except Exception as e:
            print(f"获取嵌入时出错: {e}")
            return None
    
    def clean_text(self, text):
        """清理文本，去掉metadata、代码块等"""
        if not text:
            return ""
        
        # 去掉Conversation info metadata
        lines = text.split('\n')
        clean_lines = []
        skip_next = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # 跳过metadata块
            if line.startswith('Conversation info'):
                skip_next = True
                continue
            if skip_next and line.startswith('```'):
                skip_next = False
                continue
            if skip_next:
                continue
                
            # 跳过代码块
            if line.startswith('```'):
                continue
                
            # 跳过JSON内容
            if line.startswith('{') and line.endswith('}'):
                continue
                
            # 跳过过短的行
            if len(line) < 5:
                continue
                
            clean_lines.append(line)
        
        return ' '.join(clean_lines)
    
    def extract_conversations_from_session(self, filepath):
        """从session文件提取对话"""
        conversations = []
        file_hash = self.get_file_hash(filepath)
        
        # 如果文件已经处理过，跳过
        if file_hash in self.processed_files:
            print(f"  文件已处理过，跳过: {os.path.basename(filepath)}")
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    try:
                        data = json.loads(line.strip())
                        if data.get('type') == 'message':
                            role = data['message'].get('role')
                            
                            # 只处理user和assistant
                            if role not in ['user', 'assistant']:
                                continue
                            
                            content = data['message'].get('content', [])
                            timestamp = data.get('timestamp', '')
                            
                            # 提取纯文本
                            text_parts = []
                            for item in content:
                                if isinstance(item, dict):
                                    if item.get('type') == 'text':
                                        text = item.get('text', '')
                                        if text and len(text.strip()) > 20:
                                            text_parts.append(text.strip())
                            
                            if text_parts:
                                full_text = ' '.join(text_parts)
                                clean_text = self.clean_text(full_text)
                                
                                if clean_text and len(clean_text) > 30:
                                    # 生成对话ID
                                    conv_id = f"{os.path.basename(filepath)}_{line_num}"
                                    
                                    conversations.append({
                                        'id': conv_id,
                                        'role': role,
                                        'text': clean_text[:1000],  # 限制长度
                                        'timestamp': timestamp,
                                        'file': os.path.basename(filepath),
                                        'line': line_num,
                                        'hash': hashlib.md5(clean_text.encode()).hexdigest()[:8]
                                    })
                    except json.JSONDecodeError:
                        continue
                    except Exception as e:
                        print(f"  解析错误行 {line_num}: {e}")
                        continue
            
            # 记录已处理的文件
            self.processed_files[file_hash] = {
                'file': os.path.basename(filepath),
                'processed_at': datetime.now().isoformat(),
                'conversations_found': len(conversations)
            }
            
        except Exception as e:
            print(f"  读取文件错误: {e}")
        
        return conversations
    
    def get_file_hash(self, filepath):
        """计算文件哈希值"""
        try:
            with open(filepath, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return os.path.basename(filepath)
    
    def load_vector_store(self):
        """加载向量存储"""
        if not self.vector_store_path.exists():
            return {
                "version": "2.0",
                "created_at": datetime.now().isoformat(),
                "conversations": [],
                "metadata": {
                    "total_conversations": 0,
                    "last_updated": datetime.now().isoformat(),
                    "source": "session_files"
                }
            }
        
        try:
            with gzip.open(self.vector_store_path, 'rt', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载向量存储失败: {e}")
            return {
                "version": "2.0",
                "created_at": datetime.now().isoformat(),
                "conversations": [],
                "metadata": {
                    "total_conversations": 0,
                    "last_updated": datetime.now().isoformat(),
                    "source": "session_files"
                }
            }
    
    def load_processed_log(self):
        """加载已处理文件日志"""
        if not self.processed_log_path.exists():
            return {}
        
        try:
            with open(self.processed_log_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def save_vector_store(self):
        """保存向量存储"""
        try:
            # 更新元数据
            self.vector_data['metadata']['total_conversations'] = len(self.vector_data['conversations'])
            self.vector_data['metadata']['last_updated'] = datetime.now().isoformat()
            
            # 压缩保存
            with gzip.open(self.vector_store_path, 'wt', encoding='utf-8') as f:
                json.dump(self.vector_data, f, ensure_ascii=False, indent=2)
            
            print(f"向量存储已保存: {self.vector_store_path}")
            print(f"总对话数: {len(self.vector_data['conversations'])}")
            
            # 保存处理日志
            with open(self.processed_log_path, 'w', encoding='utf-8') as f:
                json.dump(self.processed_files, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"保存向量存储失败: {e}")
            return False
    
    def find_session_files(self):
        """查找所有session文件"""
        session_files = []
        sessions_dir = Path(SESSIONS_DIR)
        
        if not sessions_dir.exists():
            print(f"错误: sessions目录不存在: {SESSIONS_DIR}")
            return []
        
        # 查找所有.jsonl文件
        for filepath in sessions_dir.glob("*.jsonl*"):
            # 跳过lock文件和deleted文件
            if 'lock' in filepath.name or 'deleted' in filepath.name:
                continue
            session_files.append(str(filepath))
        
        # 按修改时间排序（最新的先处理）
        session_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        
        return session_files
    
    def vectorize_all(self, limit_files=None):
        """向量化所有session文件"""
        if not self.check_ollama():
            print("错误: Ollama 服务未运行")
            return False
        
        session_files = self.find_session_files()
        print(f"找到 {len(session_files)} 个session文件")
        
        if limit_files:
            session_files = session_files[:limit_files]
            print(f"限制处理前 {limit_files} 个文件")
        
        total_new = 0
        total_processed = 0
        
        for i, filepath in enumerate(session_files, 1):
            print(f"\n[{i}/{len(session_files)}] 处理文件: {os.path.basename(filepath)}")
            
            conversations = self.extract_conversations_from_session(filepath)
            print(f"  提取到 {len(conversations)} 个对话")
            
            if not conversations:
                continue
            
            # 向量化新对话
            new_count = 0
            for conv in conversations:
                conv_id = conv['id']
                
                # 检查是否已存在（基于ID）
                existing = next((c for c in self.vector_data['conversations'] 
                               if c.get('id') == conv_id), None)
                
                if existing:
                    continue  # 已存在，跳过
                
                # 获取向量
                embedding = self.get_embedding(conv['text'])
                if embedding:
                    conv['embedding'] = embedding
                    self.vector_data['conversations'].append(conv)
                    new_count += 1
                
                # 避免请求过快
                time.sleep(0.1)
            
            total_new += new_count
            total_processed += len(conversations)
            print(f"  新增 {new_count} 个向量化对话")
        
        print(f"\n处理完成!")
        print(f"总计: {total_processed} 个对话，新增 {total_new} 个向量")
        
        # 保存
        if total_new > 0:
            self.save_vector_store()
        
        return True
    
    def search(self, query, limit=10):
        """搜索对话"""
        if not self.vector_data['conversations']:
            print("向量存储为空")
            return []
        
        # 获取查询向量
        query_embedding = self.get_embedding(query)
        if not query_embedding:
            print("无法获取查询向量")
            return []
        
        # 计算相似度（简单余弦相似度）
        import numpy as np
        
        results = []
        for conv in self.vector_data['conversations']:
            if 'embedding' not in conv:
                continue
            
            # 计算余弦相似度
            vec1 = np.array(query_embedding)
            vec2 = np.array(conv['embedding'])
            
            similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
            
            results.append({
                'similarity': float(similarity),
                'text': conv['text'][:200] + '...',
                'role': conv['role'],
                'timestamp': conv['timestamp'],
                'file': conv['file']
            })
        
        # 按相似度排序
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results[:limit]

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Session文件向量化工具')
    parser.add_argument('action', choices=['vectorize', 'search', 'stats', 'test'],
                       help='执行的操作')
    parser.add_argument('--query', help='搜索查询')
    parser.add_argument('--limit', type=int, default=10, help='搜索结果数量')
    parser.add_argument('--files', type=int, help='限制处理的文件数量')
    
    args = parser.parse_args()
    
    vectorizer = SessionVectorizer()
    
    if args.action == 'vectorize':
        print("开始向量化session文件...")
        vectorizer.vectorize_all(limit_files=args.files)
    
    elif args.action == 'search':
        if not args.query:
            print("请提供查询参数 --query")
            return
        
        results = vectorizer.search(args.query, args.limit)
        print(f"\n搜索: '{args.query}'")
        print(f"找到 {len(results)} 个结果:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 相似度: {result['similarity']:.4f}")
            print(f"   角色: {result['role']}")
            print(f"   时间: {result['timestamp'][:19] if result['timestamp'] else '未知'}")
            print(f"   文件: {result['file']}")
            print(f"   内容: {result['text']}")
    
    elif args.action == 'stats':
        print(f"向量存储版本: {vectorizer.vector_data.get('version', '未知')}")
        print(f"总对话数: {len(vectorizer.vector_data['conversations'])}")
        print(f"创建时间: {vectorizer.vector_data.get('created_at', '未知')}")
        print(f"最后更新: {vectorizer.vector_data['metadata'].get('last_updated', '未知')}")
        
        # 统计角色分布
        roles = {}
        for conv in vectorizer.vector_data['conversations']:
            role = conv.get('role', 'unknown')
            roles[role] = roles.get(role, 0) + 1
        
        print("\n角色分布:")
        for role, count in roles.items():
            print(f"  {role}: {count}")
    
    elif args.action == 'test':
        # 测试提取功能
        test_file = "/root/.openclaw/agents/main/sessions/bce5d237-957a-4354-9c2e-caccdd8e7ae1.jsonl.reset.2026-03-25T07-26-57.244Z"
        print(f"测试提取文件: {os.path.basename(test_file)}")
        
        conversations = vectorizer.extract_conversations_from_session(test_file)
        print(f"提取到 {len(conversations)} 个对话")
        
        for i, conv in enumerate(conversations[:3], 1):
            print(f"\n{i}. [{conv['role']}] {conv['text'][:100]}...")

if __name__ == '__main__':
    main()