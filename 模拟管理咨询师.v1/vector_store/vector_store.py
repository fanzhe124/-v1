"""
向量数据库模块

基于ChromaDB实现的向量存储和检索系统，提供：
1. 语义搜索功能
2. 知识匹配和检索
3. 历史对话向量化存储
4. 高效的相似度计算
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

import chromadb
import numpy as np
from sentence_transformers import SentenceTransformer
from chromadb.config import Settings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStore:
    """向量数据库管理类"""

    def __init__(self, persist_directory: str = "./vector_store_data"):
        """
        初始化向量数据库

        Args:
            persist_directory: 向量数据库持久化目录
        """
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self.embedding_model = None
        self._initialize()

    def _initialize(self):
        """初始化向量数据库组件"""
        try:
            # 创建持久化目录
            os.makedirs(self.persist_directory, exist_ok=True)

            # 初始化ChromaDB客户端
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=False
                )
            )

            # 初始化嵌入模型（使用中文优化的模型）
            self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            logger.info("嵌入模型加载成功")

            # 获取或创建集合
            self.collection = self.client.get_or_create_collection(
                name="consulting_knowledge",
                metadata={"description": "管理咨询知识库"}
            )

            logger.info(f"向量数据库初始化成功，当前文档数量: {self.collection.count()}")

        except Exception as e:
            logger.error(f"向量数据库初始化失败: {str(e)}")
            raise

    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """
        添加文档到向量数据库

        Args:
            documents: 文档列表，每个文档包含id、content、metadata等字段

        Returns:
            文档ID列表
        """
        try:
            ids = []
            contents = []
            metadatas = []

            for doc in documents:
                doc_id = doc.get('id', f"doc_{datetime.now().timestamp()}")
                content = doc.get('content', '')
                metadata = doc.get('metadata', {})

                # 添加时间戳
                metadata['created_at'] = datetime.now().isoformat()

                ids.append(doc_id)
                contents.append(content)
                metadatas.append(metadata)

            # 生成嵌入向量
            embeddings = self.embedding_model.encode(contents).tolist()

            # 添加到集合
            self.collection.add(
                ids=ids,
                documents=contents,
                metadatas=metadatas,
                embeddings=embeddings
            )

            logger.info(f"成功添加 {len(documents)} 个文档到向量数据库")
            return ids

        except Exception as e:
            logger.error(f"添加文档失败: {str(e)}")
            raise

    def search(self, query: str, n_results: int = 5,
               where: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        语义搜索

        Args:
            query: 搜索查询
            n_results: 返回结果数量
            where: 元数据过滤条件

        Returns:
            搜索结果列表
        """
        try:
            # 生成查询向量
            query_embedding = self.embedding_model.encode([query]).tolist()

            # 执行搜索
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results,
                where=where,
                include=['documents', 'metadatas', 'distances']
            )

            # 格式化结果
            formatted_results = []
            for i in range(len(results['ids'][0])):
                result = {
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'similarity_score': 1 - results['distances'][0][i],  # 转换为相似度
                    'distance': results['distances'][0][i]
                }
                formatted_results.append(result)

            logger.info(f"搜索查询: '{query}'，返回 {len(formatted_results)} 个结果")
            return formatted_results

        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            raise

    def get_similar_documents(self, document_id: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        获取相似文档

        Args:
            document_id: 参考文档ID
            n_results: 返回结果数量

        Returns:
            相似文档列表
        """
        try:
            # 获取参考文档
            doc_results = self.collection.get(
                ids=[document_id],
                include=['documents', 'metadatas', 'embeddings']
            )

            if not doc_results['ids']:
                logger.warning(f"未找到文档ID: {document_id}")
                return []

            # 使用文档的嵌入向量进行搜索
            reference_embedding = doc_results['embeddings'][0]

            results = self.collection.query(
                query_embeddings=[reference_embedding],
                n_results=n_results + 1,  # +1 因为会包含自己
                include=['documents', 'metadatas', 'distances']
            )

            # 过滤掉自己并格式化结果
            formatted_results = []
            for i in range(len(results['ids'][0])):
                result_id = results['ids'][0][i]
                if result_id != document_id:  # 排除自己
                    result = {
                        'id': result_id,
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'similarity_score': 1 - results['distances'][0][i],
                        'distance': results['distances'][0][i]
                    }
                    formatted_results.append(result)

                if len(formatted_results) >= n_results:
                    break

            return formatted_results

        except Exception as e:
            logger.error(f"获取相似文档失败: {str(e)}")
            raise

    def update_document(self, document_id: str, content: str = None,
                       metadata: Dict = None) -> bool:
        """
        更新文档

        Args:
            document_id: 文档ID
            content: 新内容（可选）
            metadata: 新元数据（可选）

        Returns:
            是否更新成功
        """
        try:
            # 获取现有文档
            existing_docs = self.collection.get(ids=[document_id])

            if not existing_docs['ids']:
                logger.warning(f"未找到要更新的文档ID: {document_id}")
                return False

            # 准备更新数据
            new_content = content if content else existing_docs['documents'][0]
            new_metadata = metadata if metadata else existing_docs['metadatas'][0]

            # 更新时间戳
            new_metadata['updated_at'] = datetime.now().isoformat()

            # 生成新的嵌入向量
            new_embedding = self.embedding_model.encode([new_content]).tolist()

            # 更新集合
            self.collection.update(
                ids=[document_id],
                documents=[new_content],
                metadatas=[new_metadata],
                embeddings=[new_embedding]
            )

            logger.info(f"成功更新文档ID: {document_id}")
            return True

        except Exception as e:
            logger.error(f"更新文档失败: {str(e)}")
            return False

    def delete_document(self, document_id: str) -> bool:
        """
        删除文档

        Args:
            document_id: 文档ID

        Returns:
            是否删除成功
        """
        try:
            self.collection.delete(ids=[document_id])
            logger.info(f"成功删除文档ID: {document_id}")
            return True

        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            return False

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        获取集合统计信息

        Returns:
            统计信息字典
        """
        try:
            count = self.collection.count()

            return {
                'total_documents': count,
                'collection_name': self.collection.name,
                'persist_directory': self.persist_directory,
                'model_name': self.embedding_model._modules['0'].auto_model.name_or_path
            }

        except Exception as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            return {}

    def clear_collection(self) -> bool:
        """
        清空集合

        Returns:
            是否清空成功
        """
        try:
            # 删除现有集合
            self.client.delete_collection(name=self.collection.name)

            # 创建新集合
            self.collection = self.client.get_or_create_collection(
                name="consulting_knowledge",
                metadata={"description": "管理咨询知识库"}
            )

            logger.info("成功清空向量数据库集合")
            return True

        except Exception as e:
            logger.error(f"清空集合失败: {str(e)}")
            return False


class ConversationVectorizer:
    """对话向量化处理类"""

    def __init__(self, vector_store: VectorStore):
        """
        初始化对话向量化器

        Args:
            vector_store: 向量数据库实例
        """
        self.vector_store = vector_store

    def vectorize_conversation(self, conversation_data: Dict[str, Any]) -> List[str]:
        """
        向量化对话数据

        Args:
            conversation_data: 对话数据，包含messages等信息

        Returns:
            生成的文档ID列表
        """
        documents = []
        messages = conversation_data.get('messages', [])
        conversation_id = conversation_data.get('conversation_id', 'unknown')

        for i, message in enumerate(messages):
            role = message.get('role', 'unknown')
            content = message.get('content', '')

            if content.strip():
                doc = {
                    'id': f"{conversation_id}_msg_{i}",
                    'content': content,
                    'metadata': {
                        'conversation_id': conversation_id,
                        'message_index': i,
                        'role': role,
                        'type': 'conversation_message',
                        'timestamp': message.get('timestamp', datetime.now().isoformat())
                    }
                }
                documents.append(doc)

        # 向量化整个对话作为上下文
        full_conversation = "\n".join([
            f"{msg.get('role', 'unknown')}: {msg.get('content', '')}"
            for msg in messages if msg.get('content', '').strip()
        ])

        if full_conversation.strip():
            documents.append({
                'id': f"{conversation_id}_full",
                'content': full_conversation,
                'metadata': {
                    'conversation_id': conversation_id,
                    'type': 'full_conversation',
                    'message_count': len(messages),
                    'timestamp': conversation_data.get('timestamp', datetime.now().isoformat())
                }
            })

        return self.vector_store.add_documents(documents)

    def search_conversations(self, query: str, conversation_id: str = None,
                           n_results: int = 5) -> List[Dict[str, Any]]:
        """
        搜索历史对话

        Args:
            query: 搜索查询
            conversation_id: 特定对话ID（可选）
            n_results: 返回结果数量

        Returns:
            搜索结果列表
        """
        where_clause = {'type': 'conversation_message'}
        if conversation_id:
            where_clause['conversation_id'] = conversation_id

        return self.vector_store.search(
            query=query,
            n_results=n_results,
            where=where_clause
        )


def create_knowledge_base_entries() -> List[Dict[str, Any]]:
    """
    创建基础知识库条目

    Returns:
        知识库条目列表
    """
    base_knowledge = [
        {
            'id': 'pest_analysis',
            'content': 'PEST分析是战略管理工具，用于分析政治(Political)、经济(Economic)、社会(Social)、技术(Technological)四个外部环境因素。',
            'metadata': {
                'type': 'analysis_framework',
                'category': 'strategic_analysis',
                'tags': ['PEST', '战略分析', '外部环境']
            }
        },
        {
            'id': 'swot_analysis',
            'content': 'SWOT分析是评估优势(Strengths)、劣势(Weaknesses)、机会(Opportunities)、威胁(Threats)的战略规划工具。',
            'metadata': {
                'type': 'analysis_framework',
                'category': 'strategic_analysis',
                'tags': ['SWOT', '战略分析', '内外部环境']
            }
        },
        {
            'id': 'porter_five_forces',
            'content': '波特五力模型分析行业竞争结构，包括供应商议价能力、买方议价能力、新进入者威胁、替代品威胁、现有竞争者竞争程度。',
            'metadata': {
                'type': 'analysis_framework',
                'category': 'industry_analysis',
                'tags': ['波特五力', '竞争分析', '行业结构']
            }
        },
        {
            'id': 'mece_principle',
            'content': 'MECE原则是咨询思维的核心，要求分析框架相互独立(Mutually Exclusive)、完全穷尽(Collectively Exhaustive)。',
            'metadata': {
                'type': 'consulting_principle',
                'category': 'thinking_method',
                'tags': ['MECE', '咨询思维', '结构化分析']
            }
        }
    ]

    return base_knowledge


if __name__ == "__main__":
    # 测试向量数据库
    try:
        # 初始化向量数据库
        vs = VectorStore()

        # 添加基础知识
        base_docs = create_knowledge_base_entries()
        doc_ids = vs.add_documents(base_docs)
        print(f"添加了 {len(doc_ids)} 个基础文档")

        # 测试搜索
        search_results = vs.search("SWOT分析", n_results=3)
        print(f"搜索结果: {len(search_results)} 个")
        for result in search_results:
            print(f"- {result['id']}: {result['content'][:50]}... (相似度: {result['similarity_score']:.3f})")

        # 获取统计信息
        stats = vs.get_collection_stats()
        print(f"向量数据库统计: {stats}")

    except Exception as e:
        print(f"测试失败: {str(e)}")