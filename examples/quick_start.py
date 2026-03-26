#!/usr/bin/env python3
"""
快速开始示例
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from session_vectorizer import SessionVectorizer
from unified_search import UnifiedSearch

def main():
    print("=== 对话记录向量化系统快速开始 ===")
    
    # 1. 初始化向量化器
    print("1. 初始化向量化器...")
    vectorizer = SessionVectorizer()
    
    # 2. 检查Ollama服务
    print("2. 检查Ollama服务...")
    if vectorizer.check_ollama():
        print("   ✅ Ollama服务正常")
    else:
        print("   ❌ Ollama服务异常")
        return
    
    # 3. 向量化示例文件
    print("3. 向量化示例文件...")
    # 这里可以添加示例文件处理逻辑
    
    # 4. 搜索示例
    print("4. 搜索示例...")
    searcher = UnifiedSearch()
    results = searcher.search_all("测试", limit=3)
    
    print(f"   找到 {len(results)} 个结果")
    for i, result in enumerate(results, 1):
        print(f"   {i}. {result['text'][:50]}...")
    
    print("\n✅ 快速开始完成!")

if __name__ == "__main__":
    main()
