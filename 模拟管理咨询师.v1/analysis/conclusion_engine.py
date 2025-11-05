"""
结论生成引擎模块

提供基于证据链的智能结论生成功能：
1. 证据链验证和评估
2. 多维度结论合成
3. 逻辑一致性检查
4. 结论可信度评估
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConfidenceLevel(Enum):
    """置信度级别"""
    VERY_HIGH = "very_high"    # 90%+
    HIGH = "high"              # 75-90%
    MEDIUM = "medium"          # 50-75%
    LOW = "low"                # 25-50%
    VERY_LOW = "very_low"      # <25%


class EvidenceType(Enum):
    """证据类型"""
    DATA_DRIVEN = "data_driven"          # 数据驱动
    EXPERT_OPINION = "expert_opinion"    # 专家意见
    CASE_STUDY = "case_study"            # 案例研究
    MARKET_RESEARCH = "market_research"  # 市场调研
    FINANCIAL_ANALYSIS = "financial_analysis"  # 财务分析
    COMPETITIVE_ANALYSIS = "competitive_analysis"  # 竞争分析


@dataclass
class Evidence:
    """证据类"""
    id: str
    content: str
    source: str
    type: EvidenceType
    confidence: float
    weight: float
    supporting_data: Dict[str, Any]
    timestamp: str


@dataclass
class Conclusion:
    """结论类"""
    id: str
    statement: str
    confidence_level: ConfidenceLevel
    supporting_evidence: List[Evidence]
    counter_evidence: List[Evidence]
    logical_basis: str
    implications: List[str]
    limitations: List[str]
    timestamp: str


class ConclusionEngine:
    """结论生成引擎"""

    def __init__(self):
        """初始化结论生成引擎"""
        self.evidence_weight_rules = self._initialize_evidence_weights()
        self.confidence_thresholds = self._initialize_confidence_thresholds()
        self.logical_patterns = self._initialize_logical_patterns()

    def _initialize_evidence_weights(self) -> Dict[EvidenceType, float]:
        """初始化证据权重规则"""
        return {
            EvidenceType.DATA_DRIVEN: 1.0,
            EvidenceType.FINANCIAL_ANALYSIS: 0.9,
            EvidenceType.MARKET_RESEARCH: 0.8,
            EvidenceType.CASE_STUDY: 0.7,
            EvidenceType.COMPETITIVE_ANALYSIS: 0.6,
            EvidenceType.EXPERT_OPINION: 0.5
        }

    def _initialize_confidence_thresholds(self) -> Dict[ConfidenceLevel, Tuple[float, float]]:
        """初始化置信度阈值"""
        return {
            ConfidenceLevel.VERY_HIGH: (0.90, 1.0),
            ConfidenceLevel.HIGH: (0.75, 0.90),
            ConfidenceLevel.MEDIUM: (0.50, 0.75),
            ConfidenceLevel.LOW: (0.25, 0.50),
            ConfidenceLevel.VERY_LOW: (0.0, 0.25)
        }

    def _initialize_logical_patterns(self) -> List[Dict[str, Any]]:
        """初始化逻辑模式"""
        return [
            {
                'name': 'causal_relationship',
                'pattern': r'因为.*所以.*',
                'weight': 0.9
            },
            {
                'name': 'correlation',
                'pattern': r'.*相关.*',
                'weight': 0.7
            },
            {
                'name': 'comparison',
                'pattern': r'.*比.*高|低|大|小.*',
                'weight': 0.6
            },
            {
                'name': 'trend',
                'pattern': r'.*趋势.*增长|下降|上升|减少.*',
                'weight': 0.8
            }
        ]

    def extract_evidence_from_conversation(self, conversation_data: Dict[str, Any]) -> List[Evidence]:
        """
        从对话中提取证据

        Args:
            conversation_data: 对话数据

        Returns:
            证据列表
        """
        try:
            evidence_list = []
            messages = conversation_data.get('messages', [])

            for i, message in enumerate(messages):
                content = message.get('content', '')
                role = message.get('role', '')

                if self._contains_evidence(content):
                    evidence = self._parse_evidence_from_message(
                        content, role, i, conversation_data
                    )
                    if evidence:
                        evidence_list.append(evidence)

            logger.info(f"从对话中提取了 {len(evidence_list)} 条证据")
            return evidence_list

        except Exception as e:
            logger.error(f"提取证据失败: {str(e)}")
            return []

    def _contains_evidence(self, content: str) -> bool:
        """检查内容是否包含证据"""
        evidence_indicators = [
            r'\d+%',  # 百分比
            r'\d+\.*\d*',  # 数字
            r'数据.*显示|表明|证明',
            r'根据.*分析|研究|调查',
            r'案例.*显示|表明',
            r'市场.*数据|调研|报告'
        ]

        for indicator in evidence_indicators:
            if re.search(indicator, content):
                return True

        return False

    def _parse_evidence_from_message(self, content: str, role: str,
                                   index: int, conversation_data: Dict[str, Any]) -> Optional[Evidence]:
        """从消息中解析证据"""
        try:
            # 确定证据类型
            evidence_type = self._determine_evidence_type(content, role)

            # 评估证据置信度
            confidence = self._assess_evidence_confidence(content, role)

            # 计算证据权重
            weight = self._calculate_evidence_weight(evidence_type, confidence)

            # 提取支持数据
            supporting_data = self._extract_supporting_data(content)

            evidence = Evidence(
                id=f"evidence_{conversation_data.get('conversation_id', 'unknown')}_{index}",
                content=content,
                source=f"{role}_{index}",
                type=evidence_type,
                confidence=confidence,
                weight=weight,
                supporting_data=supporting_data,
                timestamp=datetime.now().isoformat()
            )

            return evidence

        except Exception as e:
            logger.error(f"解析证据失败: {str(e)}")
            return None

    def _determine_evidence_type(self, content: str, role: str) -> EvidenceType:
        """确定证据类型"""
        content_lower = content.lower()

        if any(keyword in content_lower for keyword in ['财务', '收入', '利润', '成本', '投资']):
            return EvidenceType.FINANCIAL_ANALYSIS
        elif any(keyword in content_lower for keyword in ['市场', '调研', '用户', '客户']):
            return EvidenceType.MARKET_RESEARCH
        elif any(keyword in content_lower for keyword in ['竞争', '对手', '行业']):
            return EvidenceType.COMPETITIVE_ANALYSIS
        elif any(keyword in content_lower for keyword in ['案例', '经验', '实践']):
            return EvidenceType.CASE_STUDY
        elif role == 'Consultant' and '数据' in content_lower:
            return EvidenceType.DATA_DRIVEN
        else:
            return EvidenceType.EXPERT_OPINION

    def _assess_evidence_confidence(self, content: str, role: str) -> float:
        """评估证据置信度"""
        base_confidence = 0.5

        # 根据角色调整
        role_weights = {
            'Manager': 0.7,
            'Senier Consultant': 0.8,
            'Consultant': 0.6
        }
        base_confidence *= role_weights.get(role, 0.5)

        # 根据内容调整
        if re.search(r'\d+%|\d+\.*\d*', content):
            base_confidence += 0.2  # 包含数字

        if any(keyword in content for keyword in ['根据', '显示', '表明', '证明']):
            base_confidence += 0.1  # 明确的表述

        if any(keyword in content for keyword in ['估计', '可能', '大概', '约']):
            base_confidence -= 0.2  # 不确定表述

        return min(max(base_confidence, 0.1), 1.0)

    def _calculate_evidence_weight(self, evidence_type: EvidenceType, confidence: float) -> float:
        """计算证据权重"""
        type_weight = self.evidence_weight_rules.get(evidence_type, 0.5)
        return type_weight * confidence

    def _extract_supporting_data(self, content: str) -> Dict[str, Any]:
        """提取支持数据"""
        supporting_data = {}

        # 提取数字
        numbers = re.findall(r'\d+\.?\d*', content)
        if numbers:
            supporting_data['numbers'] = [float(num) for num in numbers]

        # 提取百分比
        percentages = re.findall(r'\d+\.?\d*%', content)
        if percentages:
            supporting_data['percentages'] = percentages

        # 提取关键词
        keywords = re.findall(r'(?:增长|下降|上升|减少|提高|降低)', content)
        if keywords:
            supporting_data['trend_keywords'] = keywords

        return supporting_data

    def generate_conclusions(self, evidence_list: List[Evidence],
                           context: Dict[str, Any]) -> List[Conclusion]:
        """
        生成结论

        Args:
            evidence_list: 证据列表
            context: 上下文信息

        Returns:
            结论列表
        """
        try:
            if not evidence_list:
                logger.warning("没有证据，无法生成结论")
                return []

            # 证据质量评估
            quality_assessed_evidence = self._assess_evidence_quality(evidence_list)

            # 证据分组
            evidence_groups = self._group_evidence_by_theme(quality_assessed_evidence)

            # 为每个主题组生成结论
            conclusions = []
            for theme, group_evidence in evidence_groups.items():
                conclusion = self._generate_conclusion_for_theme(
                    theme, group_evidence, context
                )
                if conclusion:
                    conclusions.append(conclusion)

            # 逻辑一致性检查
            validated_conclusions = self._validate_logical_consistency(conclusions)

            logger.info(f"生成了 {len(validated_conclusions)} 个结论")
            return validated_conclusions

        except Exception as e:
            logger.error(f"生成结论失败: {str(e)}")
            return []

    def _assess_evidence_quality(self, evidence_list: List[Evidence]) -> List[Evidence]:
        """评估证据质量"""
        quality_assessed = []

        for evidence in evidence_list:
            # 计算质量分数
            quality_score = (
                evidence.confidence * 0.4 +
                evidence.weight * 0.3 +
                len(evidence.supporting_data.get('numbers', [])) * 0.1 +
                len(evidence.content) * 0.01  # 内容长度
            )

            # 更新证据权重
            evidence.weight = min(quality_score, 1.0)
            quality_assessed.append(evidence)

        # 按质量排序
        quality_assessed.sort(key=lambda x: x.weight, reverse=True)

        return quality_assessed

    def _group_evidence_by_theme(self, evidence_list: List[Evidence]) -> Dict[str, List[Evidence]]:
        """按主题对证据进行分组"""
        groups = {}

        for evidence in evidence_list:
            # 简单的主题提取逻辑
            theme = self._extract_theme_from_evidence(evidence)

            if theme not in groups:
                groups[theme] = []
            groups[theme].append(evidence)

        return groups

    def _extract_theme_from_evidence(self, evidence: Evidence) -> str:
        """从证据中提取主题"""
        content_lower = evidence.content.lower()

        theme_keywords = {
            '市场分析': ['市场', '用户', '客户', '需求'],
            '财务分析': ['财务', '收入', '利润', '成本', '投资'],
            '竞争分析': ['竞争', '对手', '行业', '份额'],
            '运营分析': ['运营', '效率', '流程', '优化'],
            '战略分析': ['战略', '目标', '方向', '发展']
        }

        for theme, keywords in theme_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                return theme

        return '综合分析'

    def _generate_conclusion_for_theme(self, theme: str, evidence_list: List[Evidence],
                                     context: Dict[str, Any]) -> Optional[Conclusion]:
        """为特定主题生成结论"""
        try:
            if not evidence_list:
                return None

            # 计算综合置信度
            total_weight = sum(e.weight for e in evidence_list)
            weighted_confidence = sum(e.confidence * e.weight for e in evidence_list) / total_weight

            # 确定置信度级别
            confidence_level = self._determine_confidence_level(weighted_confidence)

            # 生成结论陈述
            conclusion_statement = self._generate_conclusion_statement(
                theme, evidence_list, context
            )

            # 识别反对证据
            counter_evidence = self._identify_counter_evidence(evidence_list)

            # 确定逻辑基础
            logical_basis = self._determine_logical_basis(evidence_list)

            # 推断影响和限制
            implications = self._infer_implications(conclusion_statement, evidence_list)
            limitations = self._identify_limitations(evidence_list)

            conclusion = Conclusion(
                id=f"conclusion_{theme}_{datetime.now().timestamp()}",
                statement=conclusion_statement,
                confidence_level=confidence_level,
                supporting_evidence=evidence_list,
                counter_evidence=counter_evidence,
                logical_basis=logical_basis,
                implications=implications,
                limitations=limitations,
                timestamp=datetime.now().isoformat()
            )

            return conclusion

        except Exception as e:
            logger.error(f"为主题生成结论失败: {str(e)}")
            return None

    def _determine_confidence_level(self, confidence_score: float) -> ConfidenceLevel:
        """确定置信度级别"""
        for level, (min_conf, max_conf) in self.confidence_thresholds.items():
            if min_conf <= confidence_score < max_conf:
                return level

        return ConfidenceLevel.VERY_LOW

    def _generate_conclusion_statement(self, theme: str, evidence_list: List[Evidence],
                                     context: Dict[str, Any]) -> str:
        """生成结论陈述"""
        try:
            # 获取关键证据
            key_evidence = evidence_list[0]  # 已经按质量排序

            # 提取关键数据和趋势
            key_data = []
            for evidence in evidence_list[:3]:  # 使用前3个最佳证据
                data = evidence.supporting_data
                if data.get('numbers'):
                    key_data.extend(data['numbers'][:2])  # 每个证据最多2个数字

            # 构建结论陈述
            if theme == '市场分析':
                if key_data:
                    return f"基于市场数据分析，{key_data[0]:.1f}%的相关指标显示出明显的市场趋势。"
                else:
                    return "市场分析表明当前存在显著的市场机会和挑战。"
            elif theme == '财务分析':
                if key_data:
                    return f"财务分析显示关键指标为{key_data[0]:.1f}，表明财务状况{self._get_performance_description(key_data[0])}。"
                else:
                    return "财务分析结果显示需要关注成本控制和收入增长。"
            elif theme == '竞争分析':
                return "竞争格局分析表明市场处于动态变化中，需要制定差异化策略。"
            else:
                return f"基于{theme}的综合评估，建议采取相应的战略调整措施。"

        except Exception as e:
            logger.error(f"生成结论陈述失败: {str(e)}")
            return f"基于{theme}的分析得出相关结论。"

    def _get_performance_description(self, value: float) -> str:
        """根据数值获取性能描述"""
        if value > 80:
            return "优秀"
        elif value > 60:
            return "良好"
        elif value > 40:
            return "一般"
        else:
            return "需要改进"

    def _identify_counter_evidence(self, evidence_list: List[Evidence]) -> List[Evidence]:
        """识别反对证据"""
        counter_evidence = []

        # 简单的反对证据识别逻辑
        for evidence in evidence_list:
            content_lower = evidence.content.lower()
            if any(keyword in content_lower for keyword in ['但是', '然而', '相反', '问题', '风险', '挑战']):
                counter_evidence.append(evidence)

        return counter_evidence

    def _determine_logical_basis(self, evidence_list: List[Evidence]) -> str:
        """确定逻辑基础"""
        logical_types = []

        for evidence in evidence_list:
            content = evidence.content
            for pattern in self.logical_patterns:
                if re.search(pattern['pattern'], content):
                    logical_types.append(pattern['name'])

        if logical_types:
            return f"基于{', '.join(set(logical_types))}的逻辑推理"
        else:
            return "基于归纳推理和专家判断"

    def _infer_implications(self, conclusion_statement: str,
                          evidence_list: List[Evidence]) -> List[str]:
        """推断影响"""
        implications = []

        # 基于结论类型推断影响
        if '市场' in conclusion_statement:
            implications.extend([
                "需要加强市场监测和竞争情报收集",
                "考虑调整市场进入或拓展策略"
            ])
        elif '财务' in conclusion_statement:
            implications.extend([
                "建议进行财务规划和预算调整",
                "考虑投资回报和风险控制措施"
            ])
        elif '竞争' in conclusion_statement:
            implications.extend([
                "需要制定差异化竞争策略",
                "关注竞争对手动态和市场变化"
            ])

        return implications[:3]  # 最多返回3个影响

    def _identify_limitations(self, evidence_list: List[Evidence]) -> List[str]:
        """识别限制"""
        limitations = []

        # 基于证据质量识别限制
        avg_confidence = sum(e.confidence for e in evidence_list) / len(evidence_list)
        if avg_confidence < 0.7:
            limitations.append("证据置信度相对较低，需要更多数据支撑")

        # 基于证据数量识别限制
        if len(evidence_list) < 3:
            limitations.append("支撑证据数量有限，结论可能存在偏差")

        # 基于证据类型识别限制
        evidence_types = set(e.type for e in evidence_list)
        if len(evidence_types) == 1 and EvidenceType.EXPERT_OPINION in evidence_types:
            limitations.append("主要基于专家意见，缺乏客观数据验证")

        return limitations

    def _validate_logical_consistency(self, conclusions: List[Conclusion]) -> List[Conclusion]:
        """验证逻辑一致性"""
        validated_conclusions = []

        for conclusion in conclusions:
            # 检查结论是否有足够的支持
            if conclusion.confidence_level in [ConfidenceLevel.VERY_LOW]:
                logger.warning(f"结论置信度过低，被过滤: {conclusion.statement}")
                continue

            # 检查反对证据的影响
            if conclusion.counter_evidence:
                counter_weight = sum(e.weight for e in conclusion.counter_evidence)
                supporting_weight = sum(e.weight for e in conclusion.supporting_evidence)

                if counter_weight > supporting_weight * 0.5:
                    logger.warning(f"反对证据权重过高，结论可靠性存疑: {conclusion.statement}")
                    # 降低置信度
                    conclusion.confidence_level = self._lower_confidence_level(conclusion.confidence_level)

            validated_conclusions.append(conclusion)

        return validated_conclusions

    def _lower_confidence_level(self, current_level: ConfidenceLevel) -> ConfidenceLevel:
        """降低置信度级别"""
        level_order = [
            ConfidenceLevel.VERY_HIGH,
            ConfidenceLevel.HIGH,
            ConfidenceLevel.MEDIUM,
            ConfidenceLevel.LOW,
            ConfidenceLevel.VERY_LOW
        ]

        current_index = level_order.index(current_level)
        if current_index < len(level_order) - 1:
            return level_order[current_index + 1]
        return current_level

    def format_conclusions_for_output(self, conclusions: List[Conclusion]) -> Dict[str, Any]:
        """
        格式化结论用于输出

        Args:
            conclusions: 结论列表

        Returns:
            格式化的结论数据
        """
        try:
            formatted_conclusions = []

            for conclusion in conclusions:
                formatted_conclusion = {
                    'statement': conclusion.statement,
                    'confidence_level': conclusion.confidence_level.value,
                    'confidence_score': self._calculate_overall_confidence_score(conclusion),
                    'supporting_points': [e.content for e in conclusion.supporting_evidence[:3]],
                    'logical_basis': conclusion.logical_basis,
                    'implications': conclusion.implications,
                    'limitations': conclusion.limitations,
                    'evidence_count': len(conclusion.supporting_evidence)
                }
                formatted_conclusions.append(formatted_conclusion)

            # 按置信度排序
            formatted_conclusions.sort(
                key=lambda x: x['confidence_score'],
                reverse=True
            )

            return {
                'conclusions': formatted_conclusions,
                'total_count': len(formatted_conclusions),
                'high_confidence_count': sum(
                    1 for c in formatted_conclusions
                    if c['confidence_level'] in ['very_high', 'high']
                ),
                'generated_at': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"格式化结论失败: {str(e)}")
            return {'conclusions': [], 'error': str(e)}

    def _calculate_overall_confidence_score(self, conclusion: Conclusion) -> float:
        """计算总体置信度分数"""
        supporting_confidence = sum(e.confidence * e.weight for e in conclusion.supporting_evidence)
        supporting_weight = sum(e.weight for e in conclusion.supporting_evidence)

        if supporting_weight == 0:
            return 0.0

        base_confidence = supporting_confidence / supporting_weight

        # 根据反对证据调整
        if conclusion.counter_evidence:
            counter_weight = sum(e.weight for e in conclusion.counter_evidence)
            penalty = counter_weight / (supporting_weight + counter_weight) * 0.3
            base_confidence *= (1 - penalty)

        return min(max(base_confidence, 0.0), 1.0)


if __name__ == "__main__":
    # 测试结论生成引擎
    try:
        engine = ConclusionEngine()

        # 模拟证据数据
        test_evidence = [
            Evidence(
                id="e1",
                content="市场调研显示，目标用户群体中有65%的受访者表示愿意尝试新产品",
                source="market_research",
                type=EvidenceType.MARKET_RESEARCH,
                confidence=0.8,
                weight=0.7,
                supporting_data={"numbers": [65], "percentages": ["65%"]},
                timestamp="2024-01-01T00:00:00"
            ),
            Evidence(
                id="e2",
                content="财务分析表明，新产品线的预期投资回报率为25%",
                source="financial_analysis",
                type=EvidenceType.FINANCIAL_ANALYSIS,
                confidence=0.9,
                weight=0.85,
                supporting_data={"numbers": [25], "percentages": ["25%"]},
                timestamp="2024-01-01T00:00:00"
            )
        ]

        # 生成结论
        conclusions = engine.generate_conclusions(test_evidence, {"project_type": "market_entry"})

        # 格式化输出
        formatted = engine.format_conclusions_for_output(conclusions)

        print(f"生成了 {formatted['total_count']} 个结论")
        for i, conclusion in enumerate(formatted['conclusions'], 1):
            print(f"\n结论 {i}:")
            print(f"陈述: {conclusion['statement']}")
            print(f"置信度: {conclusion['confidence_level']} ({conclusion['confidence_score']:.2f})")
            print(f"支持点数量: {conclusion['evidence_count']}")

    except Exception as e:
        print(f"测试失败: {str(e)}")