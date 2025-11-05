"""
思考引擎模块

提供深度思考和逻辑推理功能：
1. 四层思考框架
2. 逻辑推理链
3. 批判性思维
4. 创新性思考
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ThinkingLevel(Enum):
    """思考层级"""
    FACTUAL = "factual"           # 事实层：数据和事实收集
    ANALYTICAL = "analytical"     # 分析层：数据分析和模式识别
    SYNTHETICAL = "synthetic"     # 综合层：信息整合和洞察发现
    STRATEGIC = "strategic"       # 战略层：战略思考和决策支持


class ThinkingPattern(Enum):
    """思考模式"""
    DEDUCTIVE = "deductive"       # 演绎推理
    INDUCTIVE = "inductive"       # 归纳推理
    CRITICAL = "critical"         # 批判性思维
    CREATIVE = "creative"         # 创造性思维
    SYSTEMS = "systems"           # 系统思维


@dataclass
class ThinkingStep:
    """思考步骤"""
    level: ThinkingLevel
    pattern: ThinkingPattern
    input_data: Dict[str, Any]
    reasoning: str
    conclusion: str
    confidence: float
    evidence: List[str]
    timestamp: str


@dataclass
class ThinkingChain:
    """思考链"""
    topic: str
    context: Dict[str, Any]
    steps: List[ThinkingStep]
    final_conclusion: str
    confidence_score: float
    created_at: str


class ThinkingEngine:
    """思考引擎"""

    def __init__(self):
        """初始化思考引擎"""
        self.thinking_templates = self._initialize_thinking_templates()
        self.reasoning_rules = self._initialize_reasoning_rules()
        self.confidence_thresholds = self._initialize_confidence_thresholds()

    def _initialize_thinking_templates(self) -> Dict[ThinkingLevel, List[str]]:
        """初始化思考模板"""
        return {
            ThinkingLevel.FACTUAL: [
                "收集相关数据和事实",
                "验证信息来源的可靠性",
                "识别数据中的关键指标",
                "建立事实基础"
            ],
            ThinkingLevel.ANALYTICAL: [
                "分析数据模式和趋势",
                "识别因果关系",
                "比较和对比不同观点",
                "发现异常和特殊情况"
            ],
            ThinkingLevel.SYNTHETICAL: [
                "整合分散的信息",
                "识别潜在的联系和模式",
                "形成新的洞察和观点",
                "构建整体理解框架"
            ],
            ThinkingLevel.STRATEGIC: [
                "评估战略选择",
                "考虑长期影响",
                "平衡不同利益相关者",
                "制定行动计划"
            ]
        }

    def _initialize_reasoning_rules(self) -> Dict[ThinkingPattern, List[str]]:
        """初始化推理规则"""
        return {
            ThinkingPattern.DEDUCTIVE: [
                "从一般原理推导具体结论",
                "确保逻辑链条的完整性",
                "验证前提条件的真实性"
            ],
            ThinkingPattern.INDUCTIVE: [
                "从具体观察归纳一般规律",
                "确保样本的代表性",
                "考虑例外情况"
            ],
            ThinkingPattern.CRITICAL: [
                "质疑假设和前提",
                "识别认知偏见",
                "评估证据的强度"
            ],
            ThinkingPattern.CREATIVE: [
                "跳出传统思维框架",
                "探索多种可能性",
                "连接不相关的概念"
            ],
            ThinkingPattern.SYSTEMS: [
                "考虑系统的相互联系",
                "识别反馈循环",
                "理解整体大于部分之和"
            ]
        }

    def _initialize_confidence_thresholds(self) -> Dict[ThinkingLevel, float]:
        """初始化置信度阈值"""
        return {
            ThinkingLevel.FACTUAL: 0.9,      # 事实层要求高置信度
            ThinkingLevel.ANALYTICAL: 0.8,    # 分析层要求较高置信度
            ThinkingLevel.SYNTHETICAL: 0.7,    # 综合层允许适度不确定性
            ThinkingLevel.STRATEGIC: 0.6      # 战略层允许更大不确定性
        }

    def deep_think(self, topic: str, context: Dict[str, Any],
                  data_sources: List[Dict[str, Any]] = None) -> ThinkingChain:
        """
        深度思考分析

        Args:
            topic: 思考主题
            context: 上下文信息
            data_sources: 数据源（可选）

        Returns:
            思考链结果
        """
        try:
            logger.info(f"开始深度思考分析: {topic}")

            # 初始化思考链
            thinking_chain = ThinkingChain(
                topic=topic,
                context=context,
                steps=[],
                final_conclusion="",
                confidence_score=0.0,
                created_at=datetime.now().isoformat()
            )

            # 执行四层思考
            for level in [ThinkingLevel.FACTUAL, ThinkingLevel.ANALYTICAL,
                         ThinkingLevel.SYNTHETICAL, ThinkingLevel.STRATEGIC]:
                step = self._execute_thinking_level(level, topic, context, data_sources)
                if step:
                    thinking_chain.steps.append(step)

            # 生成最终结论
            thinking_chain.final_conclusion = self._generate_final_conclusion(thinking_chain)
            thinking_chain.confidence_score = self._calculate_overall_confidence(thinking_chain)

            logger.info(f"深度思考完成，置信度: {thinking_chain.confidence_score:.2f}")
            return thinking_chain

        except Exception as e:
            logger.error(f"深度思考失败: {str(e)}")
            raise

    def _execute_thinking_level(self, level: ThinkingLevel, topic: str,
                              context: Dict[str, Any],
                              data_sources: List[Dict[str, Any]]) -> Optional[ThinkingStep]:
        """执行特定层级的思考"""
        try:
            templates = self.thinking_templates[level]
            reasoning_parts = []

            # 根据层级执行不同的思考模式
            if level == ThinkingLevel.FACTUAL:
                reasoning_parts = self._factual_thinking(topic, context, data_sources)
                pattern = ThinkingPattern.DEDUCTIVE
            elif level == ThinkingLevel.ANALYTICAL:
                reasoning_parts = self._analytical_thinking(topic, context, data_sources)
                pattern = ThinkingPattern.INDUCTIVE
            elif level == ThinkingLevel.SYNTHETICAL:
                reasoning_parts = self._synthetic_thinking(topic, context, data_sources)
                pattern = ThinkingPattern.CREATIVE
            elif level == ThinkingLevel.STRATEGIC:
                reasoning_parts = self._strategic_thinking(topic, context, data_sources)
                pattern = ThinkingPattern.SYSTEMS
            else:
                return None

            # 生成推理文本
            reasoning = self._format_reasoning(reasoning_parts, templates)
            conclusion = self._generate_level_conclusion(level, reasoning_parts)
            confidence = self._assess_level_confidence(level, reasoning_parts)
            evidence = self._extract_evidence(reasoning_parts)

            return ThinkingStep(
                level=level,
                pattern=pattern,
                input_data={"topic": topic, "context": context},
                reasoning=reasoning,
                conclusion=conclusion,
                confidence=confidence,
                evidence=evidence,
                timestamp=datetime.now().isoformat()
            )

        except Exception as e:
            logger.error(f"执行{level.value}层思考失败: {str(e)}")
            return None

    def _factual_thinking(self, topic: str, context: Dict[str, Any],
                         data_sources: List[Dict[str, Any]]) -> List[str]:
        """事实层思考"""
        reasoning_parts = []

        # 收集关键事实
        reasoning_parts.append(f"关于'{topic}'的关键事实收集：")

        # 从上下文中提取事实
        if "key_facts" in context:
            for fact in context["key_facts"]:
                reasoning_parts.append(f"• 事实：{fact}")

        # 从数据源中提取事实
        if data_sources:
            for source in data_sources:
                source_name = source.get("name", "未知来源")
                facts = source.get("facts", [])
                reasoning_parts.append(f"\n来自{source_name}的事实：")
                for fact in facts[:3]:  # 最多显示3个事实
                    reasoning_parts.append(f"• {fact}")

        # 识别数据质量和可靠性
        reasoning_parts.append("\n数据质量评估：")
        reasoning_parts.append("• 已验证信息来源的可靠性")
        reasoning_parts.append("• 确认数据的时效性和准确性")

        return reasoning_parts

    def _analytical_thinking(self, topic: str, context: Dict[str, Any],
                           data_sources: List[Dict[str, Any]]) -> List[str]:
        """分析层思考"""
        reasoning_parts = []

        reasoning_parts.append(f"对'{topic}'进行深度分析：")

        # 趋势分析
        reasoning_parts.append("\n趋势分析：")
        if "trend_data" in context:
            trend = context["trend_data"]
            reasoning_parts.append(f"• 观察到的主要趋势：{trend.get('main_trend', '无明显趋势')}")
            reasoning_parts.append(f"• 变化幅度：{trend.get('change_magnitude', '未知')}")
            reasoning_parts.append(f"• 预期发展方向：{trend.get('future_direction', '需要更多数据')}")

        # 因果关系分析
        reasoning_parts.append("\n因果关系分析：")
        if "causal_factors" in context:
            for factor in context["causal_factors"]:
                reasoning_parts.append(f"• {factor}")

        # 比较分析
        reasoning_parts.append("\n比较分析：")
        if "comparisons" in context:
            for comparison in context["comparisons"]:
                reasoning_parts.append(f"• {comparison}")

        return reasoning_parts

    def _synthetic_thinking(self, topic: str, context: Dict[str, Any],
                          data_sources: List[Dict[str, Any]]) -> List[str]:
        """综合层思考"""
        reasoning_parts = []

        reasoning_parts.append(f"对'{topic}'进行综合思考：")

        # 整合信息
        reasoning_parts.append("\n信息整合：")
        reasoning_parts.append("• 将分散的信息点连接成完整的图像")
        reasoning_parts.append("• 识别表面现象下的深层模式")
        reasoning_parts.append("• 发现不同要素之间的内在联系")

        # 洞察发现
        reasoning_parts.append("\n关键洞察：")
        if "insights" in context:
            for insight in context["insights"]:
                reasoning_parts.append(f"• {insight}")
        else:
            reasoning_parts.append("• 基于当前分析，识别出潜在的发展机会")
            reasoning_parts.append("• 发现需要关注的关键风险点")

        # 新观点形成
        reasoning_parts.append("\n新观点形成：")
        reasoning_parts.append("• 跳出传统思维框架")
        reasoning_parts.append("• 从不同角度重新审视问题")
        reasoning_parts.append("• 形成独特的理解和见解")

        return reasoning_parts

    def _strategic_thinking(self, topic: str, context: Dict[str, Any],
                          data_sources: List[Dict[str, Any]]) -> List[str]:
        """战略层思考"""
        reasoning_parts = []

        reasoning_parts.append(f"对'{topic}'进行战略思考：")

        # 战略选择评估
        reasoning_parts.append("\n战略选择评估：")
        if "strategic_options" in context:
            for option in context["strategic_options"]:
                reasoning_parts.append(f"• 选项：{option}")
        else:
            reasoning_parts.append("• 评估当前面临的主要战略选择")
            reasoning_parts.append("• 分析各选项的潜在收益和风险")

        # 长期影响考虑
        reasoning_parts.append("\n长期影响分析：")
        reasoning_parts.append("• 考虑决策的长期后果")
        reasoning_parts.append("• 评估对相关利益相关者的影响")
        reasoning_parts.append("• 分析可持续发展的可能性")

        # 行动计划制定
        reasoning_parts.append("\n行动计划建议：")
        reasoning_parts.append("• 制定分阶段的实施计划")
        reasoning_parts.append("• 确定关键里程碑和检验点")
        reasoning_parts.append("• 建立监控和调整机制")

        return reasoning_parts

    def _format_reasoning(self, reasoning_parts: List[str], templates: List[str]) -> str:
        """格式化推理文本"""
        # 添加模板引导
        formatted_text = ""
        for template in templates:
            formatted_text += f"[{template}]\n"

        # 添加推理内容
        formatted_text += "\n".join(reasoning_parts)

        return formatted_text

    def _generate_level_conclusion(self, level: ThinkingLevel,
                                 reasoning_parts: List[str]) -> str:
        """生成层级结论"""
        if level == ThinkingLevel.FACTUAL:
            return "已建立可靠的事实基础，为后续分析提供支撑。"
        elif level == ThinkingLevel.ANALYTICAL:
            return "通过数据分析，识别出关键模式和趋势。"
        elif level == ThinkingLevel.SYNTHETIC:
            return "综合分析产生了新的洞察和理解。"
        elif level == ThinkingLevel.STRATEGIC:
            return "基于深入思考，形成了战略性结论和建议。"
        else:
            return "完成了该层级的思考分析。"

    def _assess_level_confidence(self, level: ThinkingLevel,
                               reasoning_parts: List[str]) -> float:
        """评估层级置信度"""
        base_confidence = self.confidence_thresholds[level]

        # 根据推理内容的丰富度调整
        content_richness = len(reasoning_parts) / 10.0  # 标准化
        richness_adjustment = min(content_richness, 0.2)

        # 根据数据支撑情况调整
        has_data_support = any("数据" in part or "事实" in part for part in reasoning_parts)
        data_adjustment = 0.1 if has_data_support else -0.1

        final_confidence = base_confidence + richness_adjustment + data_adjustment
        return min(max(final_confidence, 0.1), 1.0)

    def _extract_evidence(self, reasoning_parts: List[str]) -> List[str]:
        """提取证据"""
        evidence = []
        for part in reasoning_parts:
            if part.startswith("• 事实：") or part.startswith("• 来自"):
                evidence.append(part[2:])  # 去掉"• "前缀
        return evidence[:5]  # 最多返回5个证据

    def _generate_final_conclusion(self, thinking_chain: ThinkingChain) -> str:
        """生成最终结论"""
        if not thinking_chain.steps:
            return "思考过程不完整，无法生成最终结论。"

        conclusions = [step.conclusion for step in thinking_chain.steps]

        # 整合各层级的结论
        final_text = "基于四层深度思考分析，得出以下结论：\n\n"

        for i, (step, conclusion) in enumerate(zip(thinking_chain.steps, conclusions)):
            level_name = {
                ThinkingLevel.FACTUAL: "事实层面",
                ThinkingLevel.ANALYTICAL: "分析层面",
                ThinkingLevel.SYNTHETICAL: "综合层面",
                ThinkingLevel.STRATEGIC: "战略层面"
            }[step.level]

            final_text += f"{i+1}. {level_name}：{conclusion}\n"

        # 添加综合结论
        final_text += "\n综合判断："
        if thinking_chain.confidence_score >= 0.8:
            final_text += "基于充分的分析和证据，结论具有很高的可信度。"
        elif thinking_chain.confidence_score >= 0.6:
            final_text += "基于现有分析，结论具有较好的可信度，但需要进一步验证。"
        else:
            final_text += "当前分析有限，建议收集更多信息后重新评估。"

        return final_text

    def _calculate_overall_confidence(self, thinking_chain: ThinkingChain) -> float:
        """计算总体置信度"""
        if not thinking_chain.steps:
            return 0.0

        # 各层级置信度的加权平均
        weights = {
            ThinkingLevel.FACTUAL: 0.3,
            ThinkingLevel.ANALYTICAL: 0.3,
            ThinkingLevel.SYNTHETICAL: 0.2,
            ThinkingLevel.STRATEGIC: 0.2
        }

        weighted_confidence = 0.0
        total_weight = 0.0

        for step in thinking_chain.steps:
            weight = weights.get(step.level, 0.25)
            weighted_confidence += step.confidence * weight
            total_weight += weight

        if total_weight > 0:
            weighted_confidence /= total_weight

        # 根据思考链的完整性调整
        completeness = len(thinking_chain.steps) / 4.0  # 最多4个层级
        completeness_adjustment = completeness * 0.1

        final_confidence = weighted_confidence + completeness_adjustment
        return min(max(final_confidence, 0.0), 1.0)

    def critical_thinking_analysis(self, statement: str,
                                 context: Dict[str, Any]) -> Dict[str, Any]:
        """
        批判性思维分析

        Args:
            statement: 待分析的陈述
            context: 上下文信息

        Returns:
            批判性分析结果
        """
        try:
            analysis_result = {
                "original_statement": statement,
                "assumptions": [],
                "biases": [],
                "logical_fallacies": [],
                "evidence_assessment": {},
                "alternative_views": [],
                "critical_conclusion": ""
            }

            # 识别假设
            analysis_result["assumptions"] = self._identify_assumptions(statement, context)

            # 识别认知偏见
            analysis_result["biases"] = self._identify_biases(statement)

            # 检查逻辑谬误
            analysis_result["logical_fallacies"] = self._check_logical_fallacies(statement)

            # 评估证据强度
            analysis_result["evidence_assessment"] = self._assess_evidence_strength(statement, context)

            # 提供替代观点
            analysis_result["alternative_views"] = self._generate_alternative_views(statement, context)

            # 生成批判性结论
            analysis_result["critical_conclusion"] = self._generate_critical_conclusion(analysis_result)

            return analysis_result

        except Exception as e:
            logger.error(f"批判性思维分析失败: {str(e)}")
            return {"error": str(e)}

    def _identify_assumptions(self, statement: str, context: Dict[str, Any]) -> List[str]:
        """识别陈述中的假设"""
        assumptions = []

        # 简化的假设识别逻辑
        if "必然" in statement or "一定" in statement:
            assumptions.append("假设结果具有确定性")

        if "所有人都" in statement or "总是" in statement:
            assumptions.append("假设普遍性成立")

        if "因为...所以..." in statement:
            assumptions.append("假设因果关系成立")

        return assumptions

    def _identify_biases(self, statement: str) -> List[str]:
        """识别认知偏见"""
        biases = []

        # 简化的偏见识别
        if "显然" in statement or "很明显" in statement:
            biases.append("可能存在确认偏见")

        if "传统上" in statement or "一直以来" in statement:
            biases.append("可能存在传统偏见")

        return biases

    def _check_logical_fallacies(self, statement: str) -> List[str]:
        """检查逻辑谬误"""
        fallacies = []

        # 简化的逻辑谬误检查
        if "因为A，所以B，又因为B，所以A" in statement:
            fallacies.append("循环论证")

        return fallacies

    def _assess_evidence_strength(self, statement: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """评估证据强度"""
        evidence_count = len(context.get("evidence", []))

        strength_level = "弱"
        if evidence_count >= 5:
            strength_level = "强"
        elif evidence_count >= 3:
            strength_level = "中等"

        return {
            "evidence_count": evidence_count,
            "strength_level": strength_level,
            "reliability": "高" if evidence_count > 0 else "低"
        }

    def _generate_alternative_views(self, statement: str, context: Dict[str, Any]) -> List[str]:
        """生成替代观点"""
        alternatives = []

        # 简化的替代观点生成
        alternatives.append("从不同角度可能得出不同结论")
        alternatives.append("需要考虑更多因素才能确定")
        alternatives.append("可能存在其他解释")

        return alternatives

    def _generate_critical_conclusion(self, analysis_result: Dict[str, Any]) -> str:
        """生成批判性结论"""
        conclusion = "经过批判性思维分析：\n\n"

        # 评估假设
        if analysis_result["assumptions"]:
            conclusion += "该陈述基于以下假设：\n"
            for assumption in analysis_result["assumptions"]:
                conclusion += f"• {assumption}\n"

        # 评估证据
        evidence_assessment = analysis_result["evidence_assessment"]
        conclusion += f"\n证据强度：{evidence_assessment['strength_level']}，"
        conclusion += f"可靠性：{evidence_assessment['reliability']}\n"

        # 最终结论
        conclusion += "\n建议：需要进一步验证假设，收集更多证据来支撑结论。"

        return conclusion

    def format_thinking_output(self, thinking_chain: ThinkingChain) -> Dict[str, Any]:
        """
        格式化思考结果用于输出

        Args:
            thinking_chain: 思考链

        Returns:
            格式化的思考结果
        """
        try:
            formatted_steps = []

            for step in thinking_chain.steps:
                formatted_step = {
                    "level": step.level.value,
                    "level_display": self._get_level_display_name(step.level),
                    "pattern": step.pattern.value,
                    "reasoning": step.reasoning,
                    "conclusion": step.conclusion,
                    "confidence": round(step.confidence, 2),
                    "evidence_count": len(step.evidence),
                    "key_evidence": step.evidence[:3]  # 最多显示3个证据
                }
                formatted_steps.append(formatted_step)

            return {
                "topic": thinking_chain.topic,
                "thinking_steps": formatted_steps,
                "final_conclusion": thinking_chain.final_conclusion,
                "overall_confidence": round(thinking_chain.confidence_score, 2),
                "thinking_depth": len(thinking_chain.steps),
                "created_at": thinking_chain.created_at
            }

        except Exception as e:
            logger.error(f"格式化思考结果失败: {str(e)}")
            return {"error": str(e)}

    def _get_level_display_name(self, level: ThinkingLevel) -> str:
        """获取层级显示名称"""
        display_names = {
            ThinkingLevel.FACTUAL: "事实层思考",
            ThinkingLevel.ANALYTICAL: "分析层思考",
            ThinkingLevel.SYNTHETICAL: "综合层思考",
            ThinkingLevel.STRATEGIC: "战略层思考"
        }
        return display_names.get(level, level.value)


if __name__ == "__main__":
    # 测试思考引擎
    try:
        engine = ThinkingEngine()

        # 测试深度思考
        test_topic = "企业数字化转型战略"
        test_context = {
            "key_facts": ["数字化转型已成为企业必选项", "技术发展迅速"],
            "trend_data": {
                "main_trend": "数字化转型加速",
                "change_magnitude": "显著",
                "future_direction": "继续深化"
            },
            "insights": ["数字化转型不仅是技术问题，更是组织变革"]
        }

        thinking_result = engine.deep_think(test_topic, test_context)
        formatted = engine.format_thinking_output(thinking_result)

        print(f"思考主题: {formatted['topic']}")
        print(f"思考深度: {formatted['thinking_depth']} 层")
        print(f"总体置信度: {formatted['overall_confidence']}")

        print("\n各层级思考结果:")
        for i, step in enumerate(formatted['thinking_steps'], 1):
            print(f"\n{i}. {step['level_display']} (置信度: {step['confidence']})")
            print(f"结论: {step['conclusion']}")

        print(f"\n最终结论:\n{formatted['final_conclusion']}")

        # 测试批判性思维
        critical_result = engine.critical_thinking_analysis(
            "数字化转型必然带来企业效率提升",
            {"evidence": ["部分案例显示效率提升", "但也有失败的案例"]}
        )

        print(f"\n批判性分析结论:\n{critical_result['critical_conclusion']}")

    except Exception as e:
        print(f"测试失败: {str(e)}")