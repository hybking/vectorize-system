#!/usr/bin/env python3
"""
实时向量化工具
用于手动触发或关键对话的实时处理
"""

import sys
import os
from session_vectorizer import SessionVectorizer

def process_latest_file():
    """处理最新的session文件"""
    vectorizer = SessionVectorizer()
    
    if not vectorizer.check_ollama():
        print("错误: Ollama 服务未运行")
        return False
    
    # 查找最新的session文件
    sessions_dir = "/root/.openclaw/agents/main/sessions"
    latest_file = None
    latest_time = 0
    
    for filename in os.listdir(sessions_dir):
        if not (filename.endswith('.jsonl') or '.jsonl.' in filename):
            continue
        if 'lock' in filename or 'deleted' in filename:
            continue
        
        filepath = os.path.join(sessions_dir, filename)
        mtime = os.path.getmtime(filepath)
        
        if mtime > latest_time:
            latest_time = mtime
            latest_file = filepath
    
    if not latest_file:
        print("未找到session文件")
        return False
    
    # 检查是否已处理
    file_hash = vectorizer.get_file_hash(latest_file)
    if file_hash in vectorizer.processed_files:
        print(f"文件已处理过: {os.path.basename(latest_file)}")
        return True
    
    print(f"处理最新文件: {os.path.basename(latest_file)}")
    print(f"修改时间: {os.path.getmtime(latest_file)}")
    
    # 处理文件
    conversations = vectorizer.extract_conversations_from_session(latest_file)
    print(f"提取到 {len(conversations)} 个对话")
    
    if not conversations:
        return True
    
    # 向量化
    new_count = 0
    for conv in conversations:
        conv_id = conv['id']
        
        # 检查是否已存在
        existing = next((c for c in vectorizer.vector_data['conversations'] 
                       if c.get('id') == conv_id), None)
        
        if existing:
            continue
        
        # 获取向量
        embedding = vectorizer.get_embedding(conv['text'])
        if embedding:
            conv['embedding'] = embedding
            vectorizer.vector_data['conversations'].append(conv)
            new_count += 1
        
        # 实时处理可以更快
        import time
        time.sleep(0.05)  # 50ms间隔
    
    print(f"新增 {new_count} 个向量化对话")
    
    # 保存
    if new_count > 0:
        if vectorizer.save_vector_store():
            print("保存成功!")
            print(f"总对话数: {len(vectorizer.vector_data['conversations'])}")
            return True
        else:
            print("保存失败")
            return False
    
    return True

def search_with_realtime(query, limit=10):
    """搜索时如果找不到，自动触发实时处理"""
    from simple_session_search import SimpleSessionSearch
    
    # 先搜索现有数据
    searcher = SimpleSessionSearch()
    results = searcher.keyword_search(query, limit)
    
    if len(results) >= limit // 2:  # 找到足够结果
        print(f"找到 {len(results)} 个相关对话")
        return results
    
    # 结果不足，尝试实时处理最新文件
    print(f"只找到 {len(results)} 个结果，尝试实时处理最新对话...")
    
    if process_latest_file():
        # 重新搜索
        searcher = SimpleSessionSearch()
        new_results = searcher.keyword_search(query, limit)
        
        if len(new_results) > len(results):
            print(f"实时处理后找到 {len(new_results)} 个结果")
            return new_results
        else:
            print("实时处理未增加相关结果")
            return results
    else:
        print("实时处理失败")
        return results

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='实时向量化工具')
    parser.add_argument('action', choices=['process', 'search', 'stats'],
                       help='执行的操作')
    parser.add_argument('--query', help='搜索查询')
    parser.add_argument('--limit', type=int, default=10, help='结果数量')
    
    args = parser.parse_args()
    
    if args.action == 'process':
        process_latest_file()
    
    elif args.action == 'search':
        if not args.query:
            print("请提供查询参数 --query")
            return
        
        results = search_with_realtime(args.query, args.limit)
        
        print(f"\n搜索: '{args.query}'")
        print(f"找到 {len(results)} 个相关对话:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 匹配度: {result['score']:.2f}")
            print(f"   角色: {result['role']}")
            
            if result['time']:
                print(f"   时间: {result['time']}")
            
            print(f"   内容: {result['text']}")
    
    elif args.action == 'stats':
        from simple_session_search import SimpleSessionSearch
        searcher = SimpleSessionSearch()
        searcher.stats()

if __name__ == '__main__':
    main()