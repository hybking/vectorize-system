#!/usr/bin/env python3
"""
智能向量化脚本
按时间过滤，避免重复处理
"""

import sys
import os
from datetime import datetime
from session_vectorizer import SessionVectorizer

def get_files_after_date(target_date_str):
    """获取指定日期之后的文件"""
    target_date = datetime.strptime(target_date_str, "%Y-%m-%d")
    
    session_files = []
    sessions_dir = "/root/.openclaw/agents/main/sessions"
    
    for filename in os.listdir(sessions_dir):
        if not filename.endswith('.jsonl') and '.jsonl.' not in filename:
            continue
        
        if 'lock' in filename or 'deleted' in filename:
            continue
        
        filepath = os.path.join(sessions_dir, filename)
        
        # 获取文件修改时间
        mtime = os.path.getmtime(filepath)
        file_date = datetime.fromtimestamp(mtime)
        
        # 检查是否在目标日期之后
        if file_date >= target_date:
            session_files.append(filepath)
    
    # 按时间排序（最新的先处理）
    session_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    return session_files

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='智能向量化脚本')
    parser.add_argument('--after-date', default='2026-03-19',
                       help='只处理此日期之后的文件 (默认: 2026-03-19)')
    parser.add_argument('--limit', type=int, help='限制文件数量')
    parser.add_argument('--dry-run', action='store_true', help='只显示，不执行')
    
    args = parser.parse_args()
    
    print(f"=== 智能向量化 ===")
    print(f"目标: 处理 {args.after_date} 之后的文件")
    
    # 获取文件列表
    target_files = get_files_after_date(args.after_date)
    
    print(f"找到 {len(target_files)} 个文件:")
    for i, f in enumerate(target_files[:10], 1):
        mtime = os.path.getmtime(f)
        date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        size_kb = os.path.getsize(f) / 1024
        print(f"  {i}. {date_str}  {size_kb:.1f}KB  {os.path.basename(f)}")
    
    if len(target_files) > 10:
        print(f"  ... 还有 {len(target_files)-10} 个文件")
    
    if args.limit:
        target_files = target_files[:args.limit]
        print(f"\n限制处理前 {args.limit} 个文件")
    
    if args.dry_run:
        print("\n干运行模式，不执行向量化")
        return
    
    # 执行向量化
    print(f"\n开始向量化 {len(target_files)} 个文件...")
    
    vectorizer = SessionVectorizer()
    
    if not vectorizer.check_ollama():
        print("错误: Ollama 服务未运行")
        return
    
    total_new = 0
    total_processed = 0
    
    for i, filepath in enumerate(target_files, 1):
        print(f"\n[{i}/{len(target_files)}] 处理: {os.path.basename(filepath)}")
        
        # 检查文件是否已处理
        file_hash = vectorizer.get_file_hash(filepath)
        if file_hash in vectorizer.processed_files:
            print(f"  文件已处理过，跳过")
            continue
        
        conversations = vectorizer.extract_conversations_from_session(filepath)
        print(f"  提取到 {len(conversations)} 个对话")
        
        if not conversations:
            continue
        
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
            
            # 避免请求过快
            import time
            time.sleep(0.1)
        
        total_new += new_count
        total_processed += len(conversations)
        print(f"  新增 {new_count} 个向量化对话")
    
    print(f"\n处理完成!")
    print(f"总计: {total_processed} 个对话，新增 {total_new} 个向量")
    
    # 保存
    if total_new > 0:
        print("\n保存向量存储...")
        if vectorizer.save_vector_store():
            print("保存成功!")
            
            # 显示统计
            print(f"\n当前统计:")
            print(f"总对话数: {len(vectorizer.vector_data['conversations'])}")
            
            # 角色分布
            roles = {}
            for conv in vectorizer.vector_data['conversations']:
                role = conv.get('role', 'unknown')
                roles[role] = roles.get(role, 0) + 1
            
            print(f"角色分布:")
            for role, count in roles.items():
                print(f"  {role}: {count}")
        else:
            print("保存失败")

if __name__ == '__main__':
    main()