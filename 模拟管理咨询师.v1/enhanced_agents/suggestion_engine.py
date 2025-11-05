"""
建议引擎模块

提供智能建议生成功能：
1. 主动建议生成
2. 多维度建议评估
3. 实施路径规划
4. 建议优先级排序
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SuggestionType(Enum):
    """建议类型"""
    STRATEGIC = "strategic"           # 战略建议
    OPERATIONAL = "operational"       # 运营建议
    FINANCIAL = "financial"          # 财务建议
    MARKETING = "marketing"          # 营销建议
    ORGANIZATIONAL = "organizational" # 组织建议
    TECHNOLOGY = "technology"        # 技术建议


class SuggestionUrgency(Enum):
    """建议紧急程度"""
    CRITICAL = "critical"    # 紧急
    HIGH = "high"           # 高
    MEDIUM = "medium"       # 中等
    LOW = "low"             # 低


class ImplementationComplexity(Enum):
    """实施复杂度"""
    SIMPLE = "simple"       # 简单
    MODERATE = "moderate"   # 中等
    COMPLEX = "complex"     # 复杂
    VERY_COMPLEX = "very_complex"  # 非常复杂


@dataclass
class Suggestion:
    """建议类"""
    id: str
    title: str
    description: str
    type: SuggestionType
    urgency: SuggestionUrgency
    complexity: ImplementationComplexity
    expected_impact: str
    implementation_steps: List[str]
    required_resources: List[str]
    risks: List[str]
    success_metrics: List[str]
    confidence_score: float
    created_at: str


@dataclass
class SuggestionPackage:
    """建议包"""
    title: str
    context_summary: str
    suggestions: List[Suggestion]
    implementation_roadmap: Dict[str, Any]
    overall_assessment: str
    created_at: str


class SuggestionEngine:
    """建议引擎"""

    def __init__(self):
        """初始化建议引擎"""
        self.suggestion_templates = self._initialize_suggestion_templates()
        self.impact_assessment_rules = self._initialize_impact_rules()
        self.implementation_guidelines = self._initialize_implementation_guidelines()

    def _initialize_suggestion_templates(self) -> Dict[SuggestionType, List[Dict[str, Any]]]:
        """初始化建议模板"""
        return {
            SuggestionType.STRATEGIC: [
                {
                    "pattern": "市场进入策略",
                    "template": "基于市场分析，建议采取{strategy_type}进入策略，重点关注{key_focus}领域",
                    "complexity": ImplementationComplexity.COMPLEX
                },
                {
                    "pattern": "竞争定位",
                    "template": "建议重新定位为{positioning}，通过{differentiation_method}实现差异化",
                    "complexity": ImplementationComplexity.MODERATE
                }
            ],
            SuggestionType.OPERATIONAL: [
                {
                    "pattern": "流程优化",
                    "template": "优化{process_name}流程，预计可提升效率{efficiency_gain}%",
                    "complexity": ImplementationComplexity.MODERATE
                },
                {
                    "pattern": "成本控制",
                    "template": "实施{cost_control_method}，预计可降低成本{cost_reduction}%",
                    "complexity": ImplementationComplexity.SIMPLE
                }
            ],
            SuggestionType.FINANCIAL: [
                {
                    "pattern": "资金管理",
                    "template": "建议采用{funding_strategy}策略，优化{financial_aspect}",
                    "complexity": ImplementationComplexity.MODERATE
                }
            ],
            SuggestionType.MARKETING: [
                {
                    "pattern": "营销策略",
                    "template": "制定{marketing_strategy}，重点投入{channel}渠道",
                    "complexity": ImplementationComplexity.MODERATE
                }
            ],
            SuggestionType.ORGANIZATIONAL: [
                {
                    "pattern": "组织架构",
                    "template": "调整{org_structure}，建立{management_system}管理体系",
                    "complexity": ImplementationComplexity.COMPLEX
                }
            ],
            SuggestionType.TECHNOLOGY: [
                {
                    "pattern": "技术升级",
                    "template": "实施{tech_upgrade}，提升{capability}能力",
                    "complexity": ImplementationComplexity.VERY_COMPLEX
                }
            ]
        }

    def _initialize_impact_rules(self) -> Dict[str, Dict[str, Any]]:
        """初始化影响评估规则"""
        return {
            "market_growth": {
                "high_impact": ">20%市场份额增长",
                "medium_impact": "10-20%市场份额增长",
                "low_impact": "<10%市场份额增长"
            },
            "cost_reduction": {
                "high_impact": ">15%成本降低",
                "medium_impact": "5-15%成本降低",
                "low_impact": "<5%成本降低"
            },
            "efficiency_improvement": {
                "high_impact": ">30%效率提升",
                "medium_impact": "10-30%效率提升",
                "low_impact": "<10%效率提升"
            }
        }

    def _initialize_implementation_guidelines(self) -> Dict[ImplementationComplexity, Dict[str, Any]]:
        """初始化实施指导方针"""
        return {
            ImplementationComplexity.SIMPLE: {
                "timeline": "1-3个月",
                "team_size": "2-5人",
                "budget_level": "低",
                "risk_level": "低"
            },
            ImplementationComplexity.MODERATE: {
                "timeline": "3-6个月",
                "team_size": "5-15人",
                "budget_level": "中等",
                "risk_level": "中等"
            },
            ImplementationComplexity.COMPLEX: {
                "timeline": "6-12个月",
                "team_size": "15-50人",
                "budget_level": "高",
                "risk_level": "高"
            },
            ImplementationComplexity.VERY_COMPLEX: {
                "timeline": "12个月以上",
                "team_size": "50人以上",
                "budget_level": "很高",
                "risk_level": "很高"
            }
        }

    def generate_suggestions(self, analysis_context: Dict[str, Any],
                           risk_assessment: Dict[str, Any] = None,
                           market_data: Dict[str, Any] = None) -> SuggestionPackage:
        """
        生成智能建议

        Args:
            analysis_context: 分析上下文
            risk_assessment: 风险评估结果（可选）
            market_data: 市场数据（可选）

        Returns:
            建议包
        """
        try:
            logger.info("开始生成智能建议")

            # 分析当前状况
            situation_analysis = self._analyze_situation(analysis_context, risk_assessment, market_data)

            # 生成各类型建议
            suggestions = []
            suggestions.extend(self._generate_strategic_suggestions(situation_analysis))
            suggestions.extend(self._generate_operational_suggestions(situation_analysis))
            suggestions.extend(self._generate_financial_suggestions(situation_analysis))
            suggestions.extend(self._generate_marketing_suggestions(situation_analysis))
            suggestions.extend(self._generate_organizational_suggestions(situation_analysis))

            # 评估和排序建议
            prioritized_suggestions = self._prioritize_suggestions(suggestions)

            # 生成实施路线图
            roadmap = self._generate_implementation_roadmap(prioritized_suggestions)

            # 生成总体评估
            overall_assessment = self._generate_overall_assessment(prioritized_suggestions, situation_analysis)

            suggestion_package = SuggestionPackage(
                title=f"基于分析的智能建议包",
                context_summary=self._generate_context_summary(situation_analysis),
                suggestions=prioritized_suggestions,
                implementation_roadmap=roadmap,
                overall_assessment=overall_assessment,
                created_at=datetime.now().isoformat()
            )

            logger.info(f"成功生成{len(prioritized_suggestions)}条建议")
            return suggestion_package

        except Exception as e:
            logger.error(f"建议生成失败: {str(e)}")
            raise

    def _analyze_situation(self, analysis_context: Dict[str, Any],
                         risk_assessment: Dict[str, Any] = None,
                         market_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """分析当前状况"""
        situation = {
            "current_state": analysis_context.get("current_state", "稳定"),
            "key_challenges": analysis_context.get("challenges", []),
            "opportunities": analysis_context.get("opportunities", []),
            "constraints": analysis_context.get("constraints", []),
            "business_stage": analysis_context.get("business_stage", "成长期"),
            "industry_trends": market_data.get("trends", []) if market_data else [],
            "risk_profile": risk_assessment.get("risk_level", "中等") if risk_assessment else "中等"
        }

        return situation

    def _generate_strategic_suggestions(self, situation: Dict[str, Any]) -> List[Suggestion]:
        """生成战略建议"""
        suggestions = []

        # 基于业务阶段生成建议
        business_stage = situation["business_stage"]

        if business_stage == "初创期":
            suggestions.append(self._create_suggestion(
                title="聚焦核心业务战略",
                description="建议在初创期聚焦核心业务，建立差异化竞争优势，避免资源过度分散",
                type=SuggestionType.STRATEGIC,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="提升市场生存概率，建立品牌认知度",
                implementation_steps=[
                    "明确核心价值主张",
                    "聚焦目标客户群体",
                    "建立最小可行产品",
                    "快速迭代优化"
                ],
                required_resources=["核心团队", "种子资金", "市场调研"],
                risks=["资源不足", "市场接受度低", "竞争激烈"],
                success_metrics=["用户增长率", "客户留存率", "市场份额"]
            ))

        elif business_stage == "成长期":
            suggestions.append(self._create_suggestion(
                title="规模化扩张战略",
                description="在成长期应加快规模化扩张，同时确保服务质量和运营效率",
                type=SuggestionType.STRATEGIC,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.COMPLEX,
                expected_impact="实现市场份额快速增长，建立规模效应",
                implementation_steps=[
                    "优化运营流程",
                    "扩大产能或服务能力",
                    "建立标准化体系",
                    "拓展市场渠道"
                ],
                required_resources=["运营资金", "人才团队", "技术平台"],
                risks=["管理复杂度增加", "质量控制挑战", "资金压力"],
                success_metrics=["收入增长率", "市场份额", "客户满意度"]
            ))

        # 基于挑战生成建议
        for challenge in situation["key_challenges"]:
            if "竞争" in challenge:
                suggestions.append(self._create_suggestion(
                    title="差异化竞争策略",
                    description="面对激烈竞争，建议通过产品创新、服务升级或商业模式创新实现差异化",
                    type=SuggestionType.STRATEGIC,
                    urgency=SuggestionUrgency.CRITICAL,
                    complexity=ImplementationComplexity.COMPLEX,
                    expected_impact="建立可持续竞争优势，提升盈利能力",
                    implementation_steps=[
                        "深入分析竞争对手",
                        "识别差异化机会",
                        "开发独特价值主张",
                        "建立竞争壁垒"
                    ],
                    required_resources=["研发投入", "市场分析", "品牌建设"],
                    risks=["创新失败风险", "市场接受度", "投资回报周期长"],
                    success_metrics=["竞争优势指标", "客户满意度", "市场份额增长"]
                ))

        return suggestions

    def _generate_operational_suggestions(self, situation: Dict[str, Any]) -> List[Suggestion]:
        """生成运营建议"""
        suggestions = []

        # 基于风险状况生成运营建议
        if situation["risk_profile"] in ["高", "很高"]:
            suggestions.append(self._create_suggestion(
                title="运营风险管控",
                description="建立完善的运营风险管控体系，识别和预防潜在运营风险",
                type=SuggestionType.OPERATIONAL,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="降低运营风险，提升业务稳定性",
                implementation_steps=[
                    "建立风险识别机制",
                    "制定应急预案",
                    "定期风险评估",
                    "建立监控体系"
                ],
                required_resources=["风险管理团队", "监控系统", "应急预案"],
                risks=["实施成本", "执行难度"],
                success_metrics=["风险事件数量", "响应时间", "业务连续性"]
            ))

        # 基于约束条件生成效率提升建议
        if any("效率" in constraint or "成本" in constraint for constraint in situation["constraints"]):
            suggestions.append(self._create_suggestion(
                title="运营效率优化",
                description="通过流程数字化、自动化和标准化提升运营效率，降低运营成本",
                type=SuggestionType.OPERATIONAL,
                urgency=SuggestionUrgency.MEDIUM,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="运营效率提升20-30%，成本降低10-15%",
                implementation_steps=[
                    "流程梳理和分析",
                    "数字化工具部署",
                    "员工培训",
                    "绩效监控"
                ],
                required_resources=["技术平台", "培训预算", "变革管理"],
                risks=["变革阻力", "技术实施风险", "员工适应性"],
                success_metrics=["人均效率", "成本降低率", "流程周期时间"]
            ))

        return suggestions

    def _generate_financial_suggestions(self, situation: Dict[str, Any]) -> List[Suggestion]:
        """生成财务建议"""
        suggestions = []

        # 基于业务阶段生成财务建议
        business_stage = situation["business_stage"]

        if business_stage == "初创期":
            suggestions.append(self._create_suggestion(
                title="现金流管理优化",
                description="初创期应重点关注现金流管理，确保资金链安全，建立稳健的财务基础",
                type=SuggestionType.FINANCIAL,
                urgency=SuggestionUrgency.CRITICAL,
                complexity=ImplementationComplexity.SIMPLE,
                expected_impact="确保现金流安全，支持业务持续发展",
                implementation_steps=[
                    "建立现金流预测模型",
                    "优化收款周期",
                    "控制成本支出",
                    "建立融资渠道"
                ],
                required_resources=["财务系统", "银行关系", "财务顾问"],
                risks=["融资困难", "收入不及预期", "成本超支"],
                success_metrics=["现金流周转天数", "资金充足率", "融资成功率"]
            ))

        elif business_stage == "成长期":
            suggestions.append(self._create_suggestion(
                title="财务结构优化",
                description="成长期需要优化财务结构，平衡债务和股权比例，为快速发展提供资金支持",
                type=SuggestionType.FINANCIAL,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="优化资本结构，降低财务成本，支持业务扩张",
                implementation_steps=[
                    "财务状况分析",
                    "融资方案设计",
                    "投资者关系建立",
                    "财务体系建设"
                ],
                required_resources=["财务顾问", "法律顾问", "投行关系"],
                risks=["市场环境变化", "估值压力", "监管要求"],
                success_metrics=["资本成本", "资产负债率", "融资成功率"]
            ))

        return suggestions

    def _generate_marketing_suggestions(self, situation: Dict[str, Any]) -> List[Suggestion]:
        """生成营销建议"""
        suggestions = []

        # 基于机会生成营销建议
        if situation["opportunities"]:
            suggestions.append(self._create_suggestion(
                title="市场机会把握",
                description="识别并把握市场机会，通过精准营销策略快速占领市场",
                type=SuggestionType.MARKETING,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="快速提升市场份额，建立品牌认知",
                implementation_steps=[
                    "机会评估和筛选",
                    "目标市场定位",
                    "营销策略制定",
                    "执行和监控"
                ],
                required_resources=["营销团队", "营销预算", "市场数据"],
                risks=["市场变化", "竞争反应", "执行效果"],
                success_metrics=["市场占有率", "品牌认知度", "获客成本"]
            ))

        # 基于行业趋势生成营销建议
        if situation["industry_trends"]:
            suggestions.append(self._create_suggestion(
                title="趋势营销策略",
                description="结合行业趋势，制定前瞻性的营销策略，抢占市场先机",
                type=SuggestionType.MARKETING,
                urgency=SuggestionUrgency.MEDIUM,
                complexity=ImplementationComplexity.MODERATE,
                expected_impact="建立市场领先地位，提升品牌影响力",
                implementation_steps=[
                    "趋势深度分析",
                    "营销创新策略",
                    "品牌升级",
                    "渠道优化"
                ],
                required_resources=["营销团队", "创意资源", "技术平台"],
                risks=["趋势判断错误", "投资回报风险", "执行复杂性"],
                success_metrics=["品牌影响力", "市场反应", "销售增长"]
            ))

        return suggestions

    def _generate_organizational_suggestions(self, situation: Dict[str, Any]) -> List[Suggestion]:
        """生成组织建议"""
        suggestions = []

        # 基于业务阶段生成组织建议
        business_stage = situation["business_stage"]

        if business_stage == "成长期":
            suggestions.append(self._create_suggestion(
                title="组织能力建设",
                description="成长期需要建立与之匹配的组织能力，支撑业务快速发展",
                type=SuggestionType.ORGANIZATIONAL,
                urgency=SuggestionUrgency.HIGH,
                complexity=ImplementationComplexity.COMPLEX,
                expected_impact="建立高效组织体系，支撑业务规模化发展",
                implementation_steps=[
                    "组织架构优化",
                    "人才引进和培养",
                    "管理体系建设",
                    "企业文化塑造"
                ],
                required_resources=["人力资源", "管理咨询", "培训预算"],
                risks=["人才流失", "文化冲突", "管理复杂度"],
                success_metrics=["组织效能", "人才保留率", "员工满意度"]
            ))

        return suggestions

    def _create_suggestion(self, title: str, description: str, type: SuggestionType,
                         urgency: SuggestionUrgency, complexity: ImplementationComplexity,
                         expected_impact: str, implementation_steps: List[str],
                         required_resources: List[str], risks: List[str],
                         success_metrics: List[str]) -> Suggestion:
        """创建建议对象"""
        return Suggestion(
            id=f"suggestion_{datetime.now().timestamp()}_{hash(title)}",
            title=title,
            description=description,
            type=type,
            urgency=urgency,
            complexity=complexity,
            expected_impact=expected_impact,
            implementation_steps=implementation_steps,
            required_resources=required_resources,
            risks=risks,
            success_metrics=success_metrics,
            confidence_score=self._calculate_suggestion_confidence(type, urgency, complexity),
            created_at=datetime.now().isoformat()
        )

    def _calculate_suggestion_confidence(self, suggestion_type: SuggestionType,
                                       urgency: SuggestionUrgency,
                                       complexity: ImplementationComplexity) -> float:
        """计算建议置信度"""
        base_confidence = 0.7

        # 根据类型调整
        type_weights = {
            SuggestionType.STRATEGIC: 0.8,
            SuggestionType.OPERATIONAL: 0.9,
            SuggestionType.FINANCIAL: 0.85,
            SuggestionType.MARKETING: 0.8,
            SuggestionType.ORGANIZATIONAL: 0.75,
            SuggestionType.TECHNOLOGY: 0.7
        }

        # 根据紧急程度调整
        urgency_weights = {
            SuggestionUrgency.CRITICAL: 0.9,
            SuggestionUrgency.HIGH: 0.85,
            SuggestionUrgency.MEDIUM: 0.8,
            SuggestionUrgency.LOW: 0.7
        }

        # 根据复杂度调整
        complexity_weights = {
            ImplementationComplexity.SIMPLE: 0.9,
            ImplementationComplexity.MODERATE: 0.85,
            ImplementationComplexity.COMPLEX: 0.8,
            ImplementationComplexity.VERY_COMPLEX: 0.7
        }

        confidence = (base_confidence *
                     type_weights.get(suggestion_type, 0.8) *
                     urgency_weights.get(urgency, 0.8) *
                     complexity_weights.get(complexity, 0.8))

        return min(confidence, 1.0)

    def _prioritize_suggestions(self, suggestions: List[Suggestion]) -> List[Suggestion]:
        """对建议进行优先级排序"""
        # 计算优先级分数
        for suggestion in suggestions:
            urgency_score = {
                SuggestionUrgency.CRITICAL: 4,
                SuggestionUrgency.HIGH: 3,
                SuggestionUrgency.MEDIUM: 2,
                SuggestionUrgency.LOW: 1
            }[suggestion.urgency]

            impact_score = len(suggestion.success_metrics) * 0.2  # 基于成功指标数量
            complexity_penalty = {
                ImplementationComplexity.SIMPLE: 0,
                ImplementationComplexity.MODERATE: 0.1,
                ImplementationComplexity.COMPLEX: 0.2,
                ImplementationComplexity.VERY_COMPLEX: 0.3
            }[suggestion.complexity]

            suggestion.priority_score = urgency_score + impact_score - complexity_penalty + suggestion.confidence_score

        # 按优先级排序
        return sorted(suggestions, key=lambda x: x.priority_score, reverse=True)

    def _generate_implementation_roadmap(self, suggestions: List[Suggestion]) -> Dict[str, Any]:
        """生成实施路线图"""
        roadmap = {
            "immediate_actions": [],
            "short_term_goals": [],
            "medium_term_initiatives": [],
            "long_term_strategy": [],
            "resource_requirements": {},
            "risk_mitigation": []
        }

        # 按紧急程度和复杂度分类
        for suggestion in suggestions:
            if suggestion.urgency == SuggestionUrgency.CRITICAL:
                if suggestion.complexity in [ImplementationComplexity.SIMPLE, ImplementationComplexity.MODERATE]:
                    roadmap["immediate_actions"].append({
                        "title": suggestion.title,
                        "timeline": "1个月内",
                        "description": suggestion.description[:100] + "..."
                    })
                else:
                    roadmap["short_term_goals"].append({
                        "title": suggestion.title,
                        "timeline": "3-6个月",
                        "description": suggestion.description[:100] + "..."
                    })
            elif suggestion.urgency == SuggestionUrgency.HIGH:
                roadmap["short_term_goals"].append({
                    "title": suggestion.title,
                    "timeline": "3-6个月",
                    "description": suggestion.description[:100] + "..."
                })
            elif suggestion.urgency == SuggestionUrgency.MEDIUM:
                roadmap["medium_term_initiatives"].append({
                    "title": suggestion.title,
                    "timeline": "6-12个月",
                    "description": suggestion.description[:100] + "..."
                })
            else:
                roadmap["long_term_strategy"].append({
                    "title": suggestion.title,
                    "timeline": "12个月以上",
                    "description": suggestion.description[:100] + "..."
                })

        # 汇总资源需求
        all_resources = set()
        for suggestion in suggestions:
            all_resources.update(suggestion.required_resources)

        roadmap["resource_requirements"] = {
            "human_resources": list(filter(lambda x: "团队" in x or "人才" in x, all_resources)),
            "financial_resources": list(filter(lambda x: "资金" in x or "预算" in x, all_resources)),
            "technology_resources": list(filter(lambda x: "技术" in x or "平台" in x, all_resources)),
            "other_resources": list(filter(lambda x: not any(keyword in x for keyword in ["团队", "人才", "资金", "预算", "技术", "平台"]), all_resources))
        }

        # 汇总风险缓解措施
        all_risks = set()
        for suggestion in suggestions:
            all_risks.update(suggestion.risks)

        roadmap["risk_mitigation"] = list(all_risks)[:5]  # 最多显示5个风险

        return roadmap

    def _generate_overall_assessment(self, suggestions: List[Suggestion],
                                   situation: Dict[str, Any]) -> str:
        """生成总体评估"""
        assessment = f"基于对当前状况的深入分析，我们生成了{len(suggestions)}条建议。\n\n"

        # 分析主要建议类型
        suggestion_types = {}
        for suggestion in suggestions:
            type_name = suggestion.type.value
            suggestion_types[type_name] = suggestion_types.get(type_name, 0) + 1

        if suggestion_types:
            assessment += "主要建议方向：\n"
            for type_name, count in sorted(suggestion_types.items(), key=lambda x: x[1], reverse=True):
                assessment += f"• {type_name}：{count}条建议\n"

        # 分析紧急程度
        urgency_distribution = {}
        for suggestion in suggestions:
            urgency_name = suggestion.urgency.value
            urgency_distribution[urgency_name] = urgency_distribution.get(urgency_name, 0) + 1

        critical_count = urgency_distribution.get("critical", 0)
        if critical_count > 0:
            assessment += f"\n⚠️  有{critical_count}项紧急建议需要立即关注。\n"

        # 总体建议
        assessment += "\n总体建议：\n"
        assessment += "建议按照实施路线图的优先级顺序执行，优先处理紧急且重要的建议。\n"
        assessment += "在实施过程中，应定期评估进展并根据实际情况调整策略。\n"

        return assessment

    def _generate_context_summary(self, situation: Dict[str, Any]) -> str:
        """生成上下文摘要"""
        summary = f"当前业务阶段：{situation['business_stage']}\n"
        summary += f"风险状况：{situation['risk_profile']}\n"

        if situation["key_challenges"]:
            summary += f"\n主要挑战：\n"
            for challenge in situation["key_challenges"][:3]:  # 最多显示3个
                summary += f"• {challenge}\n"

        if situation["opportunities"]:
            summary += f"\n主要机会：\n"
            for opportunity in situation["opportunities"][:3]:  # 最多显示3个
                summary += f"• {opportunity}\n"

        return summary

    def format_suggestions_for_output(self, suggestion_package: SuggestionPackage) -> Dict[str, Any]:
        """
        格式化建议用于输出

        Args:
            suggestion_package: 建议包

        Returns:
            格式化的建议数据
        """
        try:
            formatted_suggestions = []

            for suggestion in suggestion_package.suggestions:
                formatted_suggestion = {
                    "id": suggestion.id,
                    "title": suggestion.title,
                    "description": suggestion.description,
                    "type": suggestion.type.value,
                    "type_display": self._get_type_display_name(suggestion.type),
                    "urgency": suggestion.urgency.value,
                    "urgency_display": self._get_urgency_display_name(suggestion.urgency),
                    "complexity": suggestion.complexity.value,
                    "complexity_display": self._get_complexity_display_name(suggestion.complexity),
                    "expected_impact": suggestion.expected_impact,
                    "implementation_steps": suggestion.implementation_steps,
                    "required_resources": suggestion.required_resources,
                    "risks": suggestion.risks,
                    "success_metrics": suggestion.success_metrics,
                    "confidence_score": round(suggestion.confidence_score, 2),
                    "priority_score": getattr(suggestion, 'priority_score', 0.0)
                }
                formatted_suggestions.append(formatted_suggestion)

            return {
                "package_title": suggestion_package.title,
                "context_summary": suggestion_package.context_summary,
                "suggestions": formatted_suggestions,
                "implementation_roadmap": suggestion_package.implementation_roadmap,
                "overall_assessment": suggestion_package.overall_assessment,
                "summary": {
                    "total_suggestions": len(formatted_suggestions),
                    "critical_suggestions": len([s for s in formatted_suggestions if s["urgency"] == "critical"]),
                    "high_priority_suggestions": len([s for s in formatted_suggestions if s["urgency"] in ["critical", "high"]]),
                    "average_confidence": round(sum(s["confidence_score"] for s in formatted_suggestions) / len(formatted_suggestions), 2) if formatted_suggestions else 0.0
                },
                "created_at": suggestion_package.created_at
            }

        except Exception as e:
            logger.error(f"格式化建议失败: {str(e)}")
            return {"error": str(e)}

    def _get_type_display_name(self, suggestion_type: SuggestionType) -> str:
        """获取建议类型显示名称"""
        display_names = {
            SuggestionType.STRATEGIC: "战略建议",
            SuggestionType.OPERATIONAL: "运营建议",
            SuggestionType.FINANCIAL: "财务建议",
            SuggestionType.MARKETING: "营销建议",
            SuggestionType.ORGANIZATIONAL: "组织建议",
            SuggestionType.TECHNOLOGY: "技术建议"
        }
        return display_names.get(suggestion_type, suggestion_type.value)

    def _get_urgency_display_name(self, urgency: SuggestionUrgency) -> str:
        """获取紧急程度显示名称"""
        display_names = {
            SuggestionUrgency.CRITICAL: "紧急",
            SuggestionUrgency.HIGH: "高",
            SuggestionUrgency.MEDIUM: "中等",
            SuggestionUrgency.LOW: "低"
        }
        return display_names.get(urgency, urgency.value)

    def _get_complexity_display_name(self, complexity: ImplementationComplexity) -> str:
        """获取复杂度显示名称"""
        display_names = {
            ImplementationComplexity.SIMPLE: "简单",
            ImplementationComplexity.MODERATE: "中等",
            ImplementationComplexity.COMPLEX: "复杂",
            ImplementationComplexity.VERY_COMPLEX: "非常复杂"
        }
        return display_names.get(complexity, complexity.value)


if __name__ == "__main__":
    # 测试建议引擎
    try:
        engine = SuggestionEngine()

        # 模拟分析上下文
        test_context = {
            "current_state": "快速发展",
            "challenges": ["市场竞争激烈", "人才短缺", "资金压力"],
            "opportunities": ["市场需求增长", "政策支持", "技术进步"],
            "constraints": ["运营效率待提升", "成本控制压力"],
            "business_stage": "成长期"
        }

        # 模拟风险评估
        test_risk_assessment = {
            "risk_level": "中等",
            "key_risks": ["市场风险", "运营风险"]
        }

        # 模拟市场数据
        test_market_data = {
            "trends": ["数字化转型加速", "消费者需求变化", "监管政策调整"]
        }

        # 生成建议
        suggestion_package = engine.generate_suggestions(test_context, test_risk_assessment, test_market_data)
        formatted = engine.format_suggestions_for_output(suggestion_package)

        print(f"建议包标题: {formatted['package_title']}")
        print(f"建议总数: {formatted['summary']['total_suggestions']}")
        print(f"紧急建议数: {formatted['summary']['critical_suggestions']}")
        print(f"平均置信度: {formatted['summary']['average_confidence']}")

        print("\n前3个高优先级建议:")
        for i, suggestion in enumerate(formatted['suggestions'][:3], 1):
            print(f"\n{i}. {suggestion['title']} ({suggestion['urgency_display']}, {suggestion['type_display']})")
            print(f"   描述: {suggestion['description']}")
            print(f"   预期影响: {suggestion['expected_impact']}")
            print(f"   置信度: {suggestion['confidence_score']}")

        print(f"\n总体评估:\n{formatted['overall_assessment']}")

    except Exception as e:
        print(f"测试失败: {str(e)}")