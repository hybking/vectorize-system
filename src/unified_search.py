#!/usr/bin/env python3
"""
统一搜索工具 - 同时搜索新旧向量存储
"""

import sys
import json
import gzip
import re
from datetime import datetime

# 新旧向量存储路径
OLD_VECTOR_STORE = "/root/.openclaw/workspace/vector_store.json"
NEW_VECTOR_STORE = "/root/.openclaw/workspace/vector_store_v2.json.gz"

class UnifiedSearch:
    def __init__(self):
        self.old_data = self.load_old_store()
        self.new_data = self.load_new_store()
    
    def load_old_store(self):
        """加载旧向量存储"""
        try:
            with open(OLD_VECTOR_STORE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载旧向量存储失败: {e}")
            return {"conversations": []}
    
    def load_new_store(self):
        """加载新向量存储"""
        try:
            with gzip.open(NEW_VECTOR_STORE, 'rt', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载新向量存储失败: {e}")
            return {"conversations": []}
    
    def search_all(self, query, limit=20):
        """在所有存储中搜索"""
        query_lower = query.lower()
        all_results = []
        
        # 搜索旧存储
        print("搜索旧存储 (3月11日-19日)...")
        old_results = self.keyword_search_in_store(self.old_data, query_lower, "old")
        all_results.extend(old_results[:limit//2])
        
        # 搜索新存储
        print("搜索新存储 (3月20日-26日)...")
        new_results = self.keyword_search_in_store(self.new_data, query_lower, "new")
        all_results.extend(new_results[:limit//2])
        
        # 按时间排序（最新的在前）
        all_results.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return all_results[:limit]
    
    def keyword_search_in_store(self, store_data, query_lower, store_type):
        """在指定存储中关键词搜索"""
        results = []
        
        for conv in store_data.get('conversations', []):
            # 不同存储的字段结构可能不同
            if store_type == "old":
                text = conv.get('content', '').lower()
                role = conv.get('role', 'unknown')
                timestamp = conv.get('timestamp', '')
                source = conv.get('file', 'old_store')
            else:  # new store
                text = conv.get('text', '').lower()
                role = conv.get('role', 'unknown')
                timestamp = conv.get('timestamp', '')
                source = conv.get('file', 'new_store')
            
            if not text:
                continue
            
            # 计算匹配度
            score = 0
            
            # 完全匹配
            if query_lower in text:
                score += 2.0
            
            # 分词匹配
            query_words = query_lower.split()
            for word in query_words:
                if len(word) > 2 and word in text:
                    score += 0.5
            
            if score > 0:
                # 格式化时间
                if 'T' in timestamp:
                    date_part = timestamp.split('T')[0]
                    time_part = timestamp.split('T')[1][:8] if len(timestamp.split('T')[1]) >= 8 else ''
                    time_str = f"{date_part} {time_part}"
                else:
                    time_str = timestamp[:19]
                
                results.append({
                    'score': score,
                    'text': (conv.get('text') or conv.get('content', ''))[:300],
                    'role': role,
                    'time': time_str,
                    'source': store_type,
                    'file': source
                })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results
    
    def stats(self):
        """显示统一统计"""
        old_count = len(self.old_data.get('conversations', []))
        new_count = len(self.new_data.get('conversations', []))
        total = old_count + new_count
        
        print(f"=== 统一向量存储统计 ===")
        print(f"旧存储对话数: {old_count} (3月11日-19日)")
        print(f"新存储对话数: {new_count} (3月20日-26日)")
        print(f"总对话数: {total}")
        print(f"时间覆盖: 2026-03-11 至 2026-03-26")
        
        # 日期分布
        dates = {}
        for conv in self.old_data.get('conversations', []):
            ts = conv.get('timestamp', '')
            if 'T' in ts:
                date = ts.split('T')[0]
                dates[date] = dates.get(date, 0) + 1
        
        for conv in self.new_data.get('conversations', []):
            ts = conv.get('timestamp', '')
            if 'T' in ts:
                date = ts.split('T')[0]
                dates[date] = dates.get(date, 0) + 1
        
        print(f"\n日期分布:")
        for date, count in sorted(dates.items(), reverse=True)[:15]:
            print(f"  {date}: {count}")
        
        # 样本对话
        print(f"\n最新对话样本:")
        all_convs = []
        for conv in self.old_data.get('conversations', []):
            all_convs.append({
                'text': conv.get('content', '')[:100],
                'time': conv.get('timestamp', ''),
                'source': 'old'
            })
        
        for conv in self.new_data.get('conversations', []):
            all_convs.append({
                'text': conv.get('text', '')[:100],
                'time': conv.get('timestamp', ''),
                'source': 'new'
            })
        
        # 按时间排序取最新3个
        all_convs.sort(key=lambda x: x.get('time', ''), reverse=True)
        for i, conv in enumerate(all_convs[:3], 1):
            source = "旧" if conv['source'] == 'old' else "新"
            print(f"  {i}. [{source}] {conv['text']}...")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='统一搜索工具')
    parser.add_argument('query', nargs='?', help='搜索查询')
    parser.add_argument('--limit', type=int, default=15, help='结果数量')
    parser.add_argument('--stats', action='store_true', help='显示统计信息')
    
    args = parser.parse_args()
    
    searcher = UnifiedSearch()
    
    if args.stats:
        searcher.stats()
    elif args.query:
        results = searcher.search_all(args.query, args.limit)
        
        print(f"\n搜索: '{args.query}'")
        print(f"找到 {len(results)} 个相关对话:")
        
        for i, result in enumerate(results, 1):
            source = "旧(3月11-19日)" if result['source'] == 'old' else "新(3月20-26日)"
            print(f"\n{i}. 匹配度: {result['score']:.2f} [{source}]")
            print(f"   角色: {result['role']}")
            
            if result['time']:
                print(f"   时间: {result['time']}")
            
            if result.get('file'):
                print(f"   来源: {result['file']}")
            
            print(f"   内容: {result['text']}")
    else:
        parser.print_help()

if __name__ == '__main__':
    main()