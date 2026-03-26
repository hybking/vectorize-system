#!/usr/bin/env python3
"""
简化版对话搜索工具
不依赖numpy，使用关键词匹配
"""

import sys
import json
import gzip
import re
from datetime import datetime

VECTOR_STORE = "/root/.openclaw/workspace/vector_store_v2.json.gz"

class SimpleSessionSearch:
    def __init__(self):
        self.vector_data = self.load_vector_store()
    
    def load_vector_store(self):
        """加载向量存储"""
        try:
            with gzip.open(VECTOR_STORE, 'rt', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载向量存储失败: {e}")
            return {"conversations": []}
    
    def keyword_search(self, query, limit=10):
        """关键词搜索"""
        query_lower = query.lower()
        results = []
        
        for conv in self.vector_data.get('conversations', []):
            text = conv.get('text', '').lower()
            role = conv.get('role', 'unknown')
            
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
                # 提取时间信息
                timestamp = conv.get('timestamp', '')
                if 'T' in timestamp:
                    date_part = timestamp.split('T')[0]
                    time_part = timestamp.split('T')[1][:8] if len(timestamp.split('T')[1]) >= 8 else ''
                    time_str = f"{date_part} {time_part}"
                else:
                    time_str = timestamp[:19]
                
                results.append({
                    'score': score,
                    'text': conv.get('text', '')[:300],
                    'role': role,
                    'time': time_str,
                    'file': conv.get('file', ''),
                    'line': conv.get('line', 0)
                })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results[:limit]
    
    def search_by_date(self, date_str, limit=20):
        """按日期搜索"""
        results = []
        target_date = date_str[:10]  # 取YYYY-MM-DD
        
        for conv in self.vector_data.get('conversations', []):
            timestamp = conv.get('timestamp', '')
            if target_date in timestamp:
                results.append({
                    'date': timestamp[:10],
                    'text': conv.get('text', '')[:200],
                    'role': conv.get('role', 'unknown'),
                    'file': conv.get('file', '')
                })
        
        return results[:limit]
    
    def stats(self):
        """显示统计信息"""
        convs = self.vector_data.get('conversations', [])
        total = len(convs)
        
        if total == 0:
            print("向量存储为空")
            return
        
        # 角色分布
        roles = {}
        dates = {}
        
        for conv in convs:
            role = conv.get('role', 'unknown')
            roles[role] = roles.get(role, 0) + 1
            
            # 提取日期
            timestamp = conv.get('timestamp', '')
            if 'T' in timestamp:
                date = timestamp.split('T')[0]
                dates[date] = dates.get(date, 0) + 1
        
        print(f"=== 向量存储统计 ===")
        print(f"版本: {self.vector_data.get('version', '未知')}")
        print(f"总对话数: {total}")
        print(f"创建时间: {self.vector_data.get('created_at', '未知')}")
        print(f"最后更新: {self.vector_data.get('metadata', {}).get('last_updated', '未知')}")
        
        print(f"\n角色分布:")
        for role, count in sorted(roles.items(), key=lambda x: x[1], reverse=True):
            percentage = count / total * 100
            print(f"  {role}: {count} ({percentage:.1f}%)")
        
        print(f"\n日期分布:")
        for date, count in sorted(dates.items(), reverse=True)[:10]:  # 最近10天
            print(f"  {date}: {count}")
        
        # 显示样本对话
        print(f"\n样本对话 (最近3个):")
        for i, conv in enumerate(convs[-3:], 1):
            text = conv.get('text', '')[:100]
            role = conv.get('role', 'unknown')
            print(f"  {i}. [{role}] {text}...")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='简化版对话搜索工具')
    parser.add_argument('query', nargs='?', help='搜索查询')
    parser.add_argument('--limit', type=int, default=10, help='结果数量')
    parser.add_argument('--date', help='按日期搜索 (YYYY-MM-DD)')
    parser.add_argument('--stats', action='store_true', help='显示统计信息')
    
    args = parser.parse_args()
    
    searcher = SimpleSessionSearch()
    
    if args.stats:
        searcher.stats()
    elif args.date:
        results = searcher.search_by_date(args.date, args.limit)
        print(f"\n日期: {args.date}")
        print(f"找到 {len(results)} 个对话:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 文件: {result['file']}")
            print(f"   角色: {result['role']}")
            print(f"   内容: {result['text']}")
    elif args.query:
        results = searcher.keyword_search(args.query, args.limit)
        
        print(f"\n搜索: '{args.query}'")
        print(f"找到 {len(results)} 个相关对话:")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. 匹配度: {result['score']:.2f}")
            print(f"   角色: {result['role']}")
            
            if result['time']:
                print(f"   时间: {result['time']}")
            
            print(f"   文件: {result['file']}")
            if result.get('line'):
                print(f"   行号: {result['line']}")
            
            print(f"   内容: {result['text']}")
    else:
        parser.print_help()

if __name__ == '__main__':
    main()