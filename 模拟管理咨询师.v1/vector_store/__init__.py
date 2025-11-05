"""
向量数据库模块

提供基于向量的知识存储和检索功能，支持：
- 语义搜索
- 知识匹配
- 历史对话检索
"""

__version__ = "1.0.0"
__author__ = "Management Consulting Agent System"

# 为了避免相对导入问题，暂时注释掉
# from .vector_store import VectorStore

__all__ = ['VectorStore']