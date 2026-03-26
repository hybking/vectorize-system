#!/usr/bin/env python3
"""
基本功能测试
"""

import unittest
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

class TestVectorizeSystem(unittest.TestCase):
    def test_import(self):
        """测试模块导入"""
        try:
            from session_vectorizer import SessionVectorizer
            from unified_search import UnifiedSearch
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"导入失败: {e}")
    
    def test_clean_text(self):
        """测试文本清理"""
        from session_vectorizer import SessionVectorizer
        vectorizer = SessionVectorizer()
        
        test_text = "Conversation info...\n实际对话内容\n```代码块```"
        cleaned = vectorizer.clean_text(test_text)
        
        self.assertNotIn("Conversation info", cleaned)
        self.assertNotIn("```", cleaned)
        self.assertIn("实际对话内容", cleaned)
    
    def test_search_structure(self):
        """测试搜索结构"""
        from unified_search import UnifiedSearch
        searcher = UnifiedSearch()
        
        # 测试搜索方法存在
        self.assertTrue(hasattr(searcher, 'search_all'))
        self.assertTrue(callable(searcher.search_all))

if __name__ == '__main__':
    unittest.main()
