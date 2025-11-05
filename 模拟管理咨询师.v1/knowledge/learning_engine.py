"""
学习引擎模块

提供本地知识库学习能力：
1. 本地文件学习
2. 知识提取和存储
3. 学习记忆管理
4. 自动文件格式处理
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional, Set
from datetime import datetime
import pandas as pd
import docx
import PyPDF2

from ..vector_store.vector_store import VectorStore

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LearningEngine:
    """学习引擎"""

    def __init__(self, vector_store: VectorStore, knowledge_dir: str = "./knowledge"):
        """
        初始化学习引擎

        Args:
            vector_store: 向量数据库实例
            knowledge_dir: 知识库目录
        """
        self.vector_store = vector_store
        self.knowledge_dir = knowledge_dir
        self.supported_formats = {'.txt', '.pdf', '.docx', '.xlsx', '.csv', '.json', '.md'}
        self.learning_memory = {}
        self._initialize_memory()

    def _initialize_memory(self):
        """初始化学习记忆"""
        memory_file = os.path.join(self.knowledge_dir, "learning_memory.json")
        if os.path.exists(memory_file):
            try:
                with open(memory_file, 'r', encoding='utf-8') as f:
                    self.learning_memory = json.load(f)
            except Exception as e:
                logger.error(f"加载学习记忆失败: {str(e)}")
                self.learning_memory = {}

    def _save_memory(self):
        """保存学习记忆"""
        memory_file = os.path.join(self.knowledge_dir, "learning_memory.json")
        try:
            with open(memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.learning_memory, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存学习记忆失败: {str(e)}")

    def learn_from_local_files(self) -> Dict[str, Any]:
        """
        从本地文件学习

        Returns:
            学习结果
        """
        try:
            logger.info("开始从本地文件学习")

            learned_files = []
            total_documents = 0

            # 遍历知识库目录
            for root, dirs, files in os.walk(self.knowledge_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    file_ext = os.path.splitext(file)[1].lower()

                    if file_ext in self.supported_formats:
                        try:
                            # 跳过系统文件
                            if file.startswith('.') or file == 'learning_memory.json':
                                continue

                            # 检查是否已学习过
                            file_mtime = os.path.getmtime(file_path)
                            memory_key = os.path.relpath(file_path, self.knowledge_dir)

                            if memory_key in self.learning_memory:
                                if file_mtime <= self.learning_memory[memory_key].get('last_modified', 0):
                                    logger.debug(f"文件未更新，跳过: {file_path}")
                                    continue

                            # 学习文件
                            documents = self._learn_single_file(file_path, file_ext)
                            if documents:
                                # 添加到向量数据库
                                doc_ids = self.vector_store.add_documents(documents)
                                total_documents += len(doc_ids)

                                # 更新学习记忆
                                self.learning_memory[memory_key] = {
                                    'file_path': file_path,
                                    'file_type': file_ext,
                                    'last_modified': file_mtime,
                                    'document_count': len(documents),
                                    'learned_at': datetime.now().isoformat(),
                                    'doc_ids': doc_ids
                                }

                                learned_files.append({
                                    'file_path': file_path,
                                    'file_type': file_ext,
                                    'document_count': len(doc_ids)
                                })

                                logger.info(f"学习完成: {file_path} ({len(documents)}个文档)")

                        except Exception as e:
                            logger.error(f"学习文件失败 {file_path}: {str(e)}")
                            continue

            # 保存学习记忆
            self._save_memory()

            result = {
                'success': True,
                'learned_files': learned_files,
                'total_files_learned': len(learned_files),
                'total_documents_added': total_documents,
                'learning_timestamp': datetime.now().isoformat()
            }

            logger.info(f"学习完成: {len(learned_files)}个文件, {total_documents}个文档")
            return result

        except Exception as e:
            logger.error(f"从本地文件学习失败: {str(e)}")
            return {'success': False, 'error': str(e)}

    def _learn_single_file(self, file_path: str, file_ext: str) -> List[Dict[str, Any]]:
        """学习单个文件"""
        try:
            if file_ext == '.txt':
                return self._learn_text_file(file_path)
            elif file_ext == '.pdf':
                return self._learn_pdf_file(file_path)
            elif file_ext == '.docx':
                return self._learn_docx_file(file_path)
            elif file_ext == '.xlsx' or file_ext == '.csv':
                return self._learn_spreadsheet_file(file_path, file_ext)
            elif file_ext == '.json':
                return self._learn_json_file(file_path)
            elif file_ext == '.md':
                return self._learn_markdown_file(file_path)
            else:
                logger.warning(f"不支持的文件格式: {file_ext}")
                return []

        except Exception as e:
            logger.error(f"学习文件失败 {file_path}: {str(e)}")
            return []

    def _learn_text_file(self, file_path: str) -> List[Dict[str, Any]]:
        """学习文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            return self._split_content_to_documents(content, file_path, 'text')

        except Exception as e:
            logger.error(f"读取文本文件失败 {file_path}: {str(e)}")
            return []

    def _learn_pdf_file(self, file_path: str) -> List[Dict[str, Any]]:
        """学习PDF文件"""
        try:
            documents = []
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            documents.append({
                                'id': f"{file_path}_page_{page_num}",
                                'content': text,
                                'metadata': {
                                    'source_file': file_path,
                                    'file_type': 'pdf',
                                    'page_number': page_num,
                                    'content_type': 'document_page'
                                }
                            })
                    except Exception as e:
                        logger.warning(f"提取PDF页面失败 {page_num}: {str(e)}")
                        continue

            return documents

        except Exception as e:
            logger.error(f"读取PDF文件失败 {file_path}: {str(e)}")
            return []

    def _learn_docx_file(self, file_path: str) -> List[Dict[str, Any]]:
        """学习Word文档"""
        try:
            doc = docx.Document(file_path)
            content = '\n'.join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])

            return self._split_content_to_documents(content, file_path, 'docx')

        except Exception as e:
            logger.error(f"读取Word文档失败 {file_path}: {str(e)}")
            return []

    def _learn_spreadsheet_file(self, file_path: str, file_ext: str) -> List[Dict[str, Any]]:
        """学习表格文件"""
        try:
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)

            documents = []

            # 表格概览
            overview = f"表格文件概览:\n"
            overview += f"文件: {os.path.basename(file_path)}\n"
            overview += f"行数: {len(df)}\n"
            overview += f"列数: {len(df.columns)}\n"
            overview += f"列名: {', '.join(df.columns.tolist())}\n"

            if not df.empty:
                overview += f"\n数据预览:\n{df.head().to_string()}\n"

                # 数值列统计
                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    overview += f"\n数值列统计:\n{df[numeric_cols].describe().to_string()}\n"

            documents.append({
                'id': f"{file_path}_overview",
                'content': overview,
                'metadata': {
                    'source_file': file_path,
                    'file_type': file_ext,
                    'content_type': 'spreadsheet_overview'
                }
            })

            return documents

        except Exception as e:
            logger.error(f"读取表格文件失败 {file_path}: {str(e)}")
            return []

    def _learn_json_file(self, file_path: str) -> List[Dict[str, Any]]:
        """学习JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 将JSON转换为文本
            content = json.dumps(data, ensure_ascii=False, indent=2)

            return self._split_content_to_documents(content, file_path, 'json')

        except Exception as e:
            logger.error(f"读取JSON文件失败 {file_path}: {str(e)}")
            return []

    def _learn_markdown_file(self, file_path: str) -> List[Dict[str, Any]]:
        """学习Markdown文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            return self._split_content_to_documents(content, file_path, 'markdown')

        except Exception as e:
            logger.error(f"读取Markdown文件失败 {file_path}: {str(e)}")
            return []

    def _split_content_to_documents(self, content: str, file_path: str, file_type: str) -> List[Dict[str, Any]]:
        """将内容分割为文档"""
        documents = []

        # 清理内容
        content = content.strip()
        if not content:
            return documents

        # 如果内容较短，作为一个文档
        if len(content) < 2000:
            documents.append({
                'id': f"{file_path}_full",
                'content': content,
                'metadata': {
                    'source_file': file_path,
                    'file_type': file_type,
                    'content_type': 'full_document'
                }
            })
        else:
            # 按段落分割
            paragraphs = content.split('\n\n')
            current_chunk = ""

            for i, paragraph in enumerate(paragraphs):
                paragraph = paragraph.strip()
                if not paragraph:
                    continue

                if len(current_chunk + paragraph) < 1500:
                    current_chunk += paragraph + "\n\n"
                else:
                    if current_chunk:
                        documents.append({
                            'id': f"{file_path}_chunk_{len(documents)}",
                            'content': current_chunk.strip(),
                            'metadata': {
                                'source_file': file_path,
                                'file_type': file_type,
                                'content_type': 'document_chunk',
                                'chunk_index': len(documents)
                            }
                        })
                    current_chunk = paragraph + "\n\n"

            # 添加最后一个chunk
            if current_chunk:
                documents.append({
                    'id': f"{file_path}_final_chunk",
                    'content': current_chunk.strip(),
                    'metadata': {
                        'source_file': file_path,
                        'file_type': file_type,
                        'content_type': 'document_chunk',
                        'chunk_index': len(documents)
                    }
                })

        return documents

    def get_learning_status(self) -> Dict[str, Any]:
        """获取学习状态"""
        try:
            total_files = 0
            total_documents = 0
            file_type_stats = {}

            for memory_key, memory_data in self.learning_memory.items():
                total_files += 1
                total_documents += memory_data.get('document_count', 0)

                file_type = memory_data.get('file_type', 'unknown')
                file_type_stats[file_type] = file_type_stats.get(file_type, 0) + 1

            return {
                'total_files_learned': total_files,
                'total_documents_stored': total_documents,
                'file_type_distribution': file_type_stats,
                'last_learning': max([data.get('learned_at', '') for data in self.learning_memory.values()]) if self.learning_memory else None,
                'knowledge_directory': self.knowledge_dir,
                'supported_formats': list(self.supported_formats)
            }

        except Exception as e:
            logger.error(f"获取学习状态失败: {str(e)}")
            return {'error': str(e)}

    def search_learned_content(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        搜索已学习的内容

        Args:
            query: 搜索查询
            n_results: 返回结果数量

        Returns:
            搜索结果
        """
        try:
            # 使用向量数据库搜索
            search_results = self.vector_store.search(query, n_results=n_results)

            # 过滤出学习文件的内容
            learned_results = []
            for result in search_results:
                metadata = result.get('metadata', {})
                if 'source_file' in metadata:
                    learned_results.append(result)

            return learned_results

        except Exception as e:
            logger.error(f"搜索学习内容失败: {str(e)}")
            return []

    def forget_file(self, file_path: str) -> bool:
        """
        忘记已学习的文件

        Args:
            file_path: 文件路径

        Returns:
            是否成功
        """
        try:
            memory_key = os.path.relpath(file_path, self.knowledge_dir)

            if memory_key not in self.learning_memory:
                logger.warning(f"文件未在学习记忆中: {file_path}")
                return False

            # 从向量数据库删除文档
            memory_data = self.learning_memory[memory_key]
            doc_ids = memory_data.get('doc_ids', [])

            for doc_id in doc_ids:
                try:
                    self.vector_store.delete_document(doc_id)
                except Exception as e:
                    logger.warning(f"删除文档失败 {doc_id}: {str(e)}")

            # 从学习记忆中删除
            del self.learning_memory[memory_key]
            self._save_memory()

            logger.info(f"已忘记文件: {file_path}")
            return True

        except Exception as e:
            logger.error(f"忘记文件失败 {file_path}: {str(e)}")
            return False

    def relearn_all(self) -> Dict[str, Any]:
        """重新学习所有文件"""
        try:
            logger.info("开始重新学习所有文件")

            # 清空学习记忆
            self.learning_memory = {}

            # 重新学习
            result = self.learn_from_local_files()

            if result.get('success'):
                result['operation'] = 'relearn_all'
                result['message'] = '重新学习完成'

            return result

        except Exception as e:
            logger.error(f"重新学习失败: {str(e)}")
            return {'success': False, 'error': str(e), 'operation': 'relearn_all'}


if __name__ == "__main__":
    # 测试学习引擎
    try:
        from vector_store.vector_store import VectorStore

        # 初始化
        vector_store = VectorStore()
        learning_engine = LearningEngine(vector_store)

        # 测试学习
        result = learning_engine.learn_from_local_files()
        print(f"学习结果: {result}")

        # 测试搜索
        search_results = learning_engine.search_learned_content("测试", n_results=3)
        print(f"搜索到 {len(search_results)} 个结果")

        # 获取学习状态
        status = learning_engine.get_learning_status()
        print(f"学习状态: {status}")

    except Exception as e:
        print(f"测试失败: {str(e)}")