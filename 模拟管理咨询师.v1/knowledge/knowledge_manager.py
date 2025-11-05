"""
知识管理器模块

提供智能知识检索、方案规划和知识推荐功能：
1. 基于历史案例的智能推荐
2. 多维度知识检索
3. 方案规划辅助
4. 知识关联分析
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import re

from vector_store.vector_store import VectorStore, ConversationVectorizer

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KnowledgeManager:
    """知识管理器类"""

    def __init__(self, vector_store_dir: str = "./vector_store_data"):
        """
        初始化知识管理器

        Args:
            vector_store_dir: 向量数据库目录
        """
        self.vector_store = VectorStore(vector_store_dir)
        self.conversation_vectorizer = ConversationVectorizer(self.vector_store)
        self.knowledge_base_path = "./knowledge/base_knowledge.json"
        self._initialize_knowledge_base()

    def _initialize_knowledge_base(self):
        """初始化知识库"""
        try:
            # 加载或创建基础知识库
            if os.path.exists(self.knowledge_base_path):
                self._load_knowledge_base()
            else:
                self._create_base_knowledge()

        except Exception as e:
            logger.error(f"知识库初始化失败: {str(e)}")

    def _load_knowledge_base(self):
        """加载现有知识库"""
        try:
            with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                knowledge_data = json.load(f)

            # 检查是否需要重新加载到向量数据库
            stats = self.vector_store.get_collection_stats()
            if stats.get('total_documents', 0) == 0:
                # 重新加载到向量数据库
                documents = []
                for item in knowledge_data.get('knowledge_items', []):
                    documents.append({
                        'id': item['id'],
                        'content': item['content'],
                        'metadata': item['metadata']
                    })

                if documents:
                    self.vector_store.add_documents(documents)
                    logger.info(f"重新加载了 {len(documents)} 个知识条目到向量数据库")

        except Exception as e:
            logger.error(f"加载知识库失败: {str(e)}")
            self._create_base_knowledge()

    def _create_base_knowledge(self):
        """创建基础知识库"""
        try:
            base_knowledge = {
                'version': '1.0.0',
                'created_at': datetime.now().isoformat(),
                'knowledge_items': self._get_base_knowledge_items()
            }

            # 保存到文件
            os.makedirs(os.path.dirname(self.knowledge_base_path), exist_ok=True)
            with open(self.knowledge_base_path, 'w', encoding='utf-8') as f:
                json.dump(base_knowledge, f, ensure_ascii=False, indent=2)

            # 加载到向量数据库
            documents = []
            for item in base_knowledge['knowledge_items']:
                documents.append({
                    'id': item['id'],
                    'content': item['content'],
                    'metadata': item['metadata']
                })

            if documents:
                self.vector_store.add_documents(documents)
                logger.info(f"创建了包含 {len(documents)} 个条目的基础知识库")

        except Exception as e:
            logger.error(f"创建基础知识库失败: {str(e)}")

    def _get_base_knowledge_items(self) -> List[Dict[str, Any]]:
        """获取基础知识条目"""
        return [
            # 分析框架
            {
                'id': 'analysis_framework_pest',
                'content': '''PEST分析框架是战略环境分析的重要工具，从四个维度评估外部环境：
政治(Political)：政府政策、政治稳定性、贸易政策、税收政策、劳动法规
经济(Economic)：经济增长率、利率、汇率、通货膨胀率、可支配收入水平
社会(Social)：人口结构、文化趋势、生活方式变化、教育水平、消费者态度
技术(Technological)：技术创新、研发活动、自动化、技术设施、技术变革速度

应用方法：收集各维度相关数据，分析关键趋势，评估对企业的机会和威胁。''',
                'metadata': {
                    'type': 'analysis_framework',
                    'category': 'environmental_analysis',
                    'tags': ['PEST', '战略分析', '外部环境', '宏观环境'],
                    'complexity': 'medium',
                    'application_area': ['战略规划', '市场进入', '投资决策']
                }
            },
            {
                'id': 'analysis_framework_swot',
                'content': '''SWOT分析是评估组织内外部环境的经典工具：
优势(Strengths)：内部核心竞争力、资源优势、技术优势、品牌优势、团队能力
劣势(Weaknesses)：资源限制、能力短板、技术落后、品牌弱势、管理问题
机会(Opportunities)：市场趋势、政策利好、技术发展、竞争变化、客户需求变化
威胁(Threats)：竞争加剧、政策变化、技术威胁、市场萎缩、成本上升

分析要点：客观评估、具体化、可量化、与业务目标结合、制定行动计划。''',
                'metadata': {
                    'type': 'analysis_framework',
                    'category': 'situational_analysis',
                    'tags': ['SWOT', '内外部分析', '战略评估', '优劣势分析'],
                    'complexity': 'low',
                    'application_area': ['战略规划', '业务评估', '竞争分析']
                }
            },
            {
                'id': 'analysis_framework_porter_five',
                'content': '''波特五力模型分析行业竞争结构和吸引力：
供应商议价能力：供应商集中度、转换成本、前向一体化威胁、产品差异化
买方议价能力：买方集中度、产品标准化、转换成本、后向一体化威胁
新进入者威胁：进入壁垒、规模经济、品牌忠诚度、政府政策、资本需求
替代品威胁：替代品性能、替代品价格、客户转换成本
现有竞争者竞争：竞争者数量、行业增长、产品差异化、退出壁垒

应用：评估行业吸引力、制定竞争策略、识别投资机会。''',
                'metadata': {
                    'type': 'analysis_framework',
                    'category': 'industry_analysis',
                    'tags': ['波特五力', '竞争分析', '行业结构', '竞争策略'],
                    'complexity': 'medium',
                    'application_area': ['行业分析', '竞争策略', '投资评估']
                }
            },
            {
                'id': 'analysis_framework_bcg_matrix',
                'content': '''BCG矩阵分析产品组合和业务单元：
明星(Stars)：高增长率、高市场份额，需要大量投资保持领导地位
现金牛(Cash Cows)：低增长率、高市场份额，产生现金流支持其他业务
问号(Question Marks)：高增长率、低市场份额，需要大量投资或考虑退出
瘦狗(Dogs)：低增长率、低市场份额，考虑收割或退出

策略建议：平衡投资组合、现金流管理、资源优化配置。''',
                'metadata': {
                    'type': 'analysis_framework',
                    'category': 'portfolio_analysis',
                    'tags': ['BCG矩阵', '产品组合', '业务分析', '资源配置'],
                    'complexity': 'medium',
                    'application_area': ['产品管理', '业务组合', '资源配置']
                }
            },

            # 管理咨询工具
            {
                'id': 'consulting_tool_mece',
                'content': '''MECE原则是咨询思维的核心方法论：
相互独立(Mutually Exclusive)：各部分之间没有重叠，每个问题只属于一个分类
完全穷尽(Collectively Exhaustive)：所有部分加起来完整覆盖整个问题

应用步骤：
1. 明确问题边界和目标
2. 进行初步分类和分解
3. 检查相互独立性
4. 验证完全穷尽性
5. 优化和调整框架

常见结构：时间序列、地理分布、客户群体、产品线、业务流程、组织架构。''',
                'metadata': {
                    'type': 'consulting_tool',
                    'category': 'thinking_method',
                    'tags': ['MECE', '结构化思维', '问题分解', '咨询方法'],
                    'complexity': 'medium',
                    'application_area': ['问题分析', '框架设计', '解决方案']
                }
            },
            {
                'id': 'consulting_tool_hypothesis_driven',
                'content': '''假设驱动法是咨询项目解决问题的核心方法：
1. 定义问题：明确要解决的核心问题
2. 提出假设：基于经验和初步分析提出可能答案
3. 分解假设：将大假设分解为可验证的小假设
4. 设计分析：为每个小假设设计验证方法
5. 收集数据：收集相关数据验证假设
6. 得出结论：基于分析结果验证或推翻假设
7. 制定建议：基于验证结果制定具体行动建议

关键要点：假设可验证、分析有逻辑、数据有支撑、结论有依据。''',
                'metadata': {
                    'type': 'consulting_tool',
                    'category': 'problem_solving',
                    'tags': ['假设驱动', '问题解决', '分析方法', '验证逻辑'],
                    'complexity': 'high',
                    'application_area': ['问题诊断', '战略分析', '解决方案']
                }
            },

            # 行业知识
            {
                'id': 'industry_tech_trends_2024',
                'content': '''2024年科技行业关键趋势：
人工智能：大模型应用爆发、多模态AI、AI Agent智能体、边缘AI计算
云计算：多云战略、边缘计算、云原生应用、成本优化
数字化转型：企业数字化、工业互联网、智慧城市、数字政府
新兴技术：量子计算、区块链应用、元宇宙、Web3.0

投资热点：AI基础设施、企业服务软件、垂直行业解决方案、网络安全。''',
                'metadata': {
                    'type': 'industry_knowledge',
                    'category': 'technology',
                    'tags': ['科技趋势', 'AI', '云计算', '数字化转型'],
                    'complexity': 'medium',
                    'application_area': ['行业分析', '投资评估', '技术规划'],
                    'updated_at': '2024-01-01'
                }
            },
            {
                'id': 'industry_consumer_trends_2024',
                'content': '''2024年消费品行业趋势：
消费升级：品质化、个性化、体验化、绿色消费
渠道变革：直播电商、社交电商、DTC模式、全渠道融合
品牌建设：国潮崛起、IP营销、私域运营、内容营销
数字化转型：智慧零售、供应链数字化、精准营销、数据驱动

细分赛道：健康食品、美妆护肤、运动户外、智能家居。''',
                'metadata': {
                    'type': 'industry_knowledge',
                    'category': 'consumer',
                    'tags': ['消费趋势', '品牌建设', '渠道变革', '数字化转型'],
                    'complexity': 'medium',
                    'application_area': ['品牌策略', '市场分析', '产品规划'],
                    'updated_at': '2024-01-01'
                }
            },

            # 财务分析
            {
                'id': 'financial_analysis_ratios',
                'content': '''关键财务比率分析：
盈利能力：毛利率、营业利润率、净利率、ROE、ROA、ROIC
偿债能力：流动比率、速动比率、资产负债率、利息保障倍数
运营效率：应收账款周转率、存货周转率、总资产周转率
成长能力：营收增长率、净利润增长率、总资产增长率
市场表现：P/E、P/B、P/S、EV/EBITDA

分析方法：同业对比、历史趋势、预算对比、标杆分析。''',
                'metadata': {
                    'type': 'financial_tool',
                    'category': 'ratio_analysis',
                    'tags': ['财务比率', '财务分析', '业绩评估', '投资分析'],
                    'complexity': 'medium',
                    'application_area': ['财务分析', '投资评估', '业绩管理']
                }
            },
            {
                'id': 'financial_valuation_methods',
                'content': '''企业估值方法：
相对估值法：P/E倍数法、P/B倍数法、EV/EBITDA倍数法、PEG倍数法
绝对估值法：DCF现金流折现法、DDM股利折现法、资产基础法
特殊情况：清算价值法、重置成本法、分拆加总法

DCF关键参数：现金流预测、折现率(WACC)、终值计算、敏感性分析
应用场景：并购交易、投资决策、股权激励、上市估值。''',
                'metadata': {
                    'type': 'financial_tool',
                    'category': 'valuation',
                    'tags': ['企业估值', 'DCF', '相对估值', '投资决策'],
                    'complexity': 'high',
                    'application_area': ['并购估值', '投资分析', '股权设计']
                }
            }
        ]

    def search_knowledge(self, query: str, categories: List[str] = None,
                        tags: List[str] = None, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        搜索知识库

        Args:
            query: 搜索查询
            categories: 知识类别过滤
            tags: 标签过滤
            n_results: 返回结果数量

        Returns:
            搜索结果列表
        """
        try:
            # 构建过滤条件
            where_clause = {}
            if categories:
                where_clause['category'] = {'$in': categories}
            if tags:
                # 这里简化处理，实际可能需要更复杂的标签匹配逻辑
                where_clause['tags'] = {'$in': tags}

            # 执行搜索
            results = self.vector_store.search(
                query=query,
                n_results=n_results,
                where=where_clause if where_clause else None
            )

            # 后处理：按相关性和匹配度排序
            processed_results = self._process_search_results(results, query)

            return processed_results

        except Exception as e:
            logger.error(f"知识搜索失败: {str(e)}")
            return []

    def _process_search_results(self, results: List[Dict[str, Any]],
                              query: str) -> List[Dict[str, Any]]:
        """
        处理搜索结果，进行二次排序和过滤

        Args:
            results: 原始搜索结果
            query: 原始查询

        Returns:
            处理后的结果列表
        """
        processed_results = []

        for result in results:
            metadata = result.get('metadata', {})

            # 计算综合评分
            similarity_score = result.get('similarity_score', 0)
            complexity_bonus = self._calculate_complexity_bonus(
                metadata.get('complexity', 'medium'), query
            )

            # 检查查询关键词匹配度
            keyword_match_score = self._calculate_keyword_match_score(
                result.get('content', ''), query
            )

            # 综合评分
            final_score = (similarity_score * 0.6 +
                          complexity_bonus * 0.2 +
                          keyword_match_score * 0.2)

            processed_result = {
                **result,
                'final_score': final_score,
                'complexity': metadata.get('complexity', 'medium'),
                'application_area': metadata.get('application_area', []),
                'tags': metadata.get('tags', [])
            }

            processed_results.append(processed_result)

        # 按综合评分排序
        processed_results.sort(key=lambda x: x['final_score'], reverse=True)

        return processed_results

    def _calculate_complexity_bonus(self, complexity: str, query: str) -> float:
        """根据复杂度计算加分"""
        complexity_scores = {
            'low': 0.05,
            'medium': 0.1,
            'high': 0.15
        }

        # 检查查询是否包含复杂概念
        complex_keywords = ['深度', '详细', '复杂', '全面', '系统性']
        has_complex_query = any(keyword in query for keyword in complex_keywords)

        base_score = complexity_scores.get(complexity, 0.1)
        return base_score * 1.5 if has_complex_query else base_score

    def _calculate_keyword_match_score(self, content: str, query: str) -> float:
        """计算关键词匹配分数"""
        content_lower = content.lower()
        query_lower = query.lower()

        # 提取查询中的关键词
        query_words = re.findall(r'\w+', query_lower)

        if not query_words:
            return 0.0

        match_count = sum(1 for word in query_words if word in content_lower)
        match_ratio = match_count / len(query_words)

        return min(match_ratio, 1.0)

    def get_framework_recommendations(self, problem_type: str) -> List[Dict[str, Any]]:
        """
        根据问题类型推荐分析框架

        Args:
            problem_type: 问题类型（战略分析、市场研究、财务分析等）

        Returns:
            推荐的框架列表
        """
        try:
            # 问题类型到框架的映射
            framework_mappings = {
                '战略分析': ['PEST分析', 'SWOT分析', '波特五力模型', 'BCG矩阵'],
                '市场研究': ['市场细分', '竞争对手分析', '客户分析', '渠道分析'],
                '财务分析': ['财务比率分析', '现金流分析', '估值模型', '成本分析'],
                '运营优化': ['流程优化', '效率分析', '成本控制', '质量改进'],
                '组织管理': ['组织设计', '绩效管理', '人才发展', '文化变革'],
                '数字化转型': ['数字化评估', '技术选型', '实施路径', '变革管理']
            }

            frameworks = framework_mappings.get(problem_type, [])
            recommendations = []

            for framework in frameworks:
                # 搜索相关框架
                results = self.search_knowledge(framework, n_results=2)
                if results:
                    recommendations.extend(results)

            return recommendations[:5]  # 返回前5个推荐

        except Exception as e:
            logger.error(f"获取框架推荐失败: {str(e)}")
            return []

    def get_similar_cases(self, case_description: str, n_cases: int = 3) -> List[Dict[str, Any]]:
        """
        获取相似案例

        Args:
            case_description: 案例描述
            n_cases: 返回案例数量

        Returns:
            相似案例列表
        """
        try:
            # 搜索相似内容
            results = self.search_knowledge(case_description, n_results=n_cases * 2)

            # 过滤出案例类型的内容
            similar_cases = []
            for result in results:
                metadata = result.get('metadata', {})
                if metadata.get('type') in ['case_study', 'industry_knowledge', 'best_practice']:
                    similar_cases.append(result)

                    if len(similar_cases) >= n_cases:
                        break

            return similar_cases

        except Exception as e:
            logger.error(f"获取相似案例失败: {str(e)}")
            return []

    def add_knowledge_item(self, content: str, metadata: Dict[str, Any]) -> str:
        """
        添加新的知识条目

        Args:
            content: 知识内容
            metadata: 元数据

        Returns:
            新条目的ID
        """
        try:
            # 生成唯一ID
            item_id = f"knowledge_{datetime.now().timestamp()}"

            # 添加标准元数据
            standard_metadata = {
                'type': 'user_knowledge',
                'created_at': datetime.now().isoformat(),
                'category': metadata.get('category', 'general'),
                'tags': metadata.get('tags', []),
                'complexity': metadata.get('complexity', 'medium'),
                'application_area': metadata.get('application_area', [])
            }

            # 合并元数据
            final_metadata = {**standard_metadata, **metadata}

            # 创建文档
            document = {
                'id': item_id,
                'content': content,
                'metadata': final_metadata
            }

            # 添加到向量数据库
            doc_ids = self.vector_store.add_documents([document])

            logger.info(f"成功添加知识条目: {item_id}")
            return item_id

        except Exception as e:
            logger.error(f"添加知识条目失败: {str(e)}")
            raise

    def get_knowledge_stats(self) -> Dict[str, Any]:
        """
        获取知识库统计信息

        Returns:
            统计信息字典
        """
        try:
            # 获取向量数据库统计
            vector_stats = self.vector_store.get_collection_stats()

            # 加载知识库文件统计
            file_stats = {}
            if os.path.exists(self.knowledge_base_path):
                with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                    knowledge_data = json.load(f)

                items = knowledge_data.get('knowledge_items', [])
                categories = {}
                for item in items:
                    category = item.get('metadata', {}).get('category', 'unknown')
                    categories[category] = categories.get(category, 0) + 1

                file_stats = {
                    'total_items': len(items),
                    'categories': categories,
                    'last_updated': knowledge_data.get('created_at', 'unknown')
                }

            return {
                'vector_database': vector_stats,
                'knowledge_file': file_stats,
                'manager_version': '1.0.0'
            }

        except Exception as e:
            logger.error(f"获取知识库统计失败: {str(e)}")
            return {}


if __name__ == "__main__":
    # 测试知识管理器
    try:
        km = KnowledgeManager()

        # 测试搜索
        results = km.search_knowledge("SWOT分析", n_results=3)
        print(f"搜索到 {len(results)} 个结果")

        for result in results:
            print(f"- {result['id']}: {result['content'][:50]}... (评分: {result['final_score']:.3f})")

        # 测试框架推荐
        frameworks = km.get_framework_recommendations("战略分析")
        print(f"\n推荐框架: {len(frameworks)} 个")

        # 获取统计信息
        stats = km.get_knowledge_stats()
        print(f"\n知识库统计: {stats}")

    except Exception as e:
        print(f"测试失败: {str(e)}")