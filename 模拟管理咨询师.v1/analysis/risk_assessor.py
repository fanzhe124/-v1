"""
风险评估器模块

提供智能风险识别、评估和预警功能：
1. 多维度风险识别
2. 风险概率和影响评估
3. 风险等级分级
4. 风险应对建议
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


class RiskCategory(Enum):
    """风险类别"""
    MARKET_RISK = "market_risk"              # 市场风险
    FINANCIAL_RISK = "financial_risk"        # 财务风险
    OPERATIONAL_RISK = "operational_risk"    # 运营风险
    STRATEGIC_RISK = "strategic_risk"        # 战略风险
    COMPLIANCE_RISK = "compliance_risk"      # 合规风险
    TECHNOLOGY_RISK = "technology_risk"      # 技术风险
    REPUTATION_RISK = "reputation_risk"      # 声誉风险


class RiskLevel(Enum):
    """风险等级"""
    CRITICAL = "critical"    # 严重风险 (8-10分)
    HIGH = "high"           # 高风险 (6-8分)
    MEDIUM = "medium"       # 中等风险 (4-6分)
    LOW = "low"             # 低风险 (2-4分)
    MINIMAL = "minimal"     # 极低风险 (0-2分)


class ProbabilityLevel(Enum):
    """发生概率"""
    VERY_HIGH = "very_high"    # 很高 (>70%)
    HIGH = "high"              # 高 (50-70%)
    MEDIUM = "medium"          # 中等 (30-50%)
    LOW = "low"                # 低 (10-30%)
    VERY_LOW = "very_low"      # 很低 (<10%)


class ImpactLevel(Enum):
    """影响程度"""
    CRITICAL = "critical"    # 严重影响
    HIGH = "high"           # 高影响
    MEDIUM = "medium"       # 中等影响
    LOW = "low"             # 低影响
    MINIMAL = "minimal"     # 极低影响


@dataclass
class Risk:
    """风险类"""
    id: str
    name: str
    description: str
    category: RiskCategory
    probability: ProbabilityLevel
    impact: ImpactLevel
    risk_score: float
    triggers: List[str]
    consequences: List[str]
    mitigation_strategies: List[str]
    owner: str
    timeline: str
    detected_at: str


@dataclass
class RiskAssessment:
    """风险评估结果"""
    assessment_id: str
    project_context: Dict[str, Any]
    identified_risks: List[Risk]
    risk_summary: Dict[str, Any]
    recommendations: List[str]
    assessment_date: str
    assessor: str


class RiskAssessor:
    """风险评估器"""

    def __init__(self):
        """初始化风险评估器"""
        self.risk_keywords = self._initialize_risk_keywords()
        self.industry_risk_patterns = self._initialize_industry_patterns()
        self.risk_scoring_rules = self._initialize_scoring_rules()

    def _initialize_risk_keywords(self) -> Dict[RiskCategory, List[str]]:
        """初始化风险关键词"""
        return {
            RiskCategory.MARKET_RISK: [
                '市场变化', '需求下降', '竞争加剧', '客户流失', '价格战',
                '市场份额', '客户满意度', '品牌认知', '渠道风险'
            ],
            RiskCategory.FINANCIAL_RISK: [
                '现金流', '资金链', '成本控制', '盈利能力', '投资回报',
                '财务风险', '汇率波动', '利率变化', '融资困难', '应收账款'
            ],
            RiskCategory.OPERATIONAL_RISK: [
                '供应链', '生产中断', '质量控制', '人员流失', '流程问题',
                '运营效率', '产能瓶颈', '库存管理', '交付延迟', '安全事故'
            ],
            RiskCategory.STRATEGIC_RISK: [
                '战略失误', '方向错误', '决策风险', '并购风险', '扩张风险',
                '定位模糊', '核心竞争力', '商业模式', '创新能力', '转型风险'
            ],
            RiskCategory.COMPLIANCE_RISK: [
                '法律法规', '监管风险', '合规要求', '政策变化', '环保要求',
                '劳动法规', '税务风险', '知识产权', '数据安全', '行业标准'
            ],
            RiskCategory.TECHNOLOGY_RISK: [
                '技术风险', '系统故障', '数据泄露', '网络安全', '技术落后',
                '系统升级', '技术依赖', '研发风险', '专利风险', '数字化风险'
            ],
            RiskCategory.REPUTATION_RISK: [
                '声誉风险', '公关危机', '品牌形象', '负面新闻', '客户投诉',
                '社交媒体', '员工口碑', '合作伙伴', '社会责任', '道德风险'
            ]
        }

    def _initialize_industry_patterns(self) -> Dict[str, Dict[RiskCategory, List[str]]]:
        """初始化行业风险模式"""
        return {
            '科技互联网': {
                RiskCategory.TECHNOLOGY_RISK: ['技术迭代快', '数据安全', '系统稳定性'],
                RiskCategory.MARKET_RISK: ['用户获取成本高', '竞争激烈', '政策监管'],
                RiskCategory.FINANCIAL_RISK: ['烧钱风险', '盈利模式不清晰', '融资环境']
            },
            '制造业': {
                RiskCategory.OPERATIONAL_RISK: ['供应链中断', '质量管控', '环保合规'],
                RiskCategory.MARKET_RISK: ['需求波动', '价格竞争', '出口风险'],
                RiskCategory.FINANCIAL_RISK: ['原材料成本', '设备投资', '现金流']
            },
            '金融服务业': {
                RiskCategory.COMPLIANCE_RISK: ['监管要求严格', '合规成本高', '政策变化'],
                RiskCategory.TECHNOLOGY_RISK: ['系统安全', '数字化转型', '金融科技'],
                RiskCategory.REPUTATION_RISK: ['信任危机', '客户投诉', '品牌声誉']
            },
            '消费品': {
                RiskCategory.MARKET_RISK: ['消费者偏好变化', '品牌竞争', '渠道变革'],
                RiskCategory.OPERATIONAL_RISK: ['库存管理', '供应链效率', '质量控制'],
                RiskCategory.REPUTATION_RISK: ['食品安全', '品牌形象', '客户体验']
            }
        }

    def _initialize_scoring_rules(self) -> Dict[Tuple[ProbabilityLevel, ImpactLevel], float]:
        """初始化风险评分规则"""
        rules = {}

        # 概率 x 影响 = 风险评分 (0-10)
        probability_scores = {
            ProbabilityLevel.VERY_HIGH: 0.9,
            ProbabilityLevel.HIGH: 0.7,
            ProbabilityLevel.MEDIUM: 0.5,
            ProbabilityLevel.LOW: 0.3,
            ProbabilityLevel.VERY_LOW: 0.1
        }

        impact_scores = {
            ImpactLevel.CRITICAL: 1.0,
            ImpactLevel.HIGH: 0.8,
            ImpactLevel.MEDIUM: 0.6,
            ImpactLevel.LOW: 0.4,
            ImpactLevel.MINIMAL: 0.2
        }

        for prob, prob_score in probability_scores.items():
            for impact, impact_score in impact_scores.items():
                risk_score = prob_score * impact_score * 10  # 转换为0-10分制
                rules[(prob, impact)] = min(risk_score, 10.0)

        return rules

    def assess_project_risks(self, project_context: Dict[str, Any],
                           conversation_data: Dict[str, Any] = None) -> RiskAssessment:
        """
        评估项目风险

        Args:
            project_context: 项目上下文信息
            conversation_data: 对话数据（可选）

        Returns:
            风险评估结果
        """
        try:
            # 识别风险
            identified_risks = []

            # 从项目上下文识别风险
            context_risks = self._identify_risks_from_context(project_context)
            identified_risks.extend(context_risks)

            # 从对话数据识别风险
            if conversation_data:
                conversation_risks = self._identify_risks_from_conversation(conversation_data)
                identified_risks.extend(conversation_risks)

            # 基于行业模式识别风险
            industry = project_context.get('industry', '通用')
            industry_risks = self._identify_industry_specific_risks(industry, project_context)
            identified_risks.extend(industry_risks)

            # 去重和合并风险
            unique_risks = self._deduplicate_risks(identified_risks)

            # 生成风险摘要
            risk_summary = self._generate_risk_summary(unique_risks)

            # 生成建议
            recommendations = self._generate_risk_recommendations(unique_risks, project_context)

            assessment = RiskAssessment(
                assessment_id=f"risk_assessment_{datetime.now().timestamp()}",
                project_context=project_context,
                identified_risks=unique_risks,
                risk_summary=risk_summary,
                recommendations=recommendations,
                assessment_date=datetime.now().isoformat(),
                assessor="RiskAssessor_AI"
            )

            logger.info(f"完成了风险评估，识别了 {len(unique_risks)} 个风险")
            return assessment

        except Exception as e:
            logger.error(f"风险评估失败: {str(e)}")
            raise

    def _identify_risks_from_context(self, project_context: Dict[str, Any]) -> List[Risk]:
        """从项目上下文识别风险"""
        risks = []

        # 分析项目类型相关风险
        project_type = project_context.get('project_type', '').lower()
        if '市场' in project_type or '营销' in project_type:
            risks.extend(self._create_market_risks(project_context))
        elif '财务' in project_type or '投资' in project_type:
            risks.extend(self._create_financial_risks(project_context))
        elif '运营' in project_type or '流程' in project_type:
            risks.extend(self._create_operational_risks(project_context))
        elif '战略' in project_type or '规划' in project_type:
            risks.extend(self._create_strategic_risks(project_context))

        # 分析项目规模相关风险
        project_scale = project_context.get('scale', '')
        if '大型' in project_scale or '复杂' in project_scale:
            risks.append(self._create_complexity_risk(project_context))

        # 分析时间压力相关风险
        timeline = project_context.get('timeline', '')
        if '紧急' in timeline or '紧张' in timeline:
            risks.append(self._create_timeline_risk(project_context))

        return risks

    def _identify_risks_from_conversation(self, conversation_data: Dict[str, Any]) -> List[Risk]:
        """从对话数据识别风险"""
        risks = []
        messages = conversation_data.get('messages', [])

        for i, message in enumerate(messages):
            content = message.get('content', '').lower()
            role = message.get('role', '')

            # 搜索风险关键词
            for category, keywords in self.risk_keywords.items():
                for keyword in keywords:
                    if keyword in content:
                        risk = self._create_risk_from_keyword(
                            keyword, category, content, role, i
                        )
                        if risk:
                            risks.append(risk)

        return risks

    def _identify_industry_specific_risks(self, industry: str,
                                        project_context: Dict[str, Any]) -> List[Risk]:
        """识别行业特定风险"""
        risks = []

        # 获取行业风险模式
        industry_patterns = self.industry_risk_patterns.get(industry, {})

        for category, risk_descriptions in industry_patterns.items():
            for description in risk_descriptions:
                risk = self._create_industry_risk(
                    description, category, project_context
                )
                risks.append(risk)

        # 如果没有找到特定行业模式，添加通用风险
        if not industry_patterns:
            generic_risks = self._create_generic_risks(project_context)
            risks.extend(generic_risks)

        return risks

    def _create_market_risks(self, project_context: Dict[str, Any]) -> List[Risk]:
        """创建市场风险"""
        return [
            Risk(
                id="market_demand_risk",
                name="市场需求变化风险",
                description="目标市场需求可能发生变化，影响项目预期收益",
                category=RiskCategory.MARKET_RISK,
                probability=ProbabilityLevel.MEDIUM,
                impact=ImpactLevel.HIGH,
                risk_score=7.0,
                triggers=["消费者偏好变化", "经济环境变化", "替代产品出现"],
                consequences=["市场份额下降", "收入减少", "竞争优势丧失"],
                mitigation_strategies=["持续市场监测", "产品创新", "多元化策略"],
                owner="市场部门",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            ),
            Risk(
                id="competition_risk",
                name="竞争加剧风险",
                description="竞争对手可能采取激烈措施，影响市场地位",
                category=RiskCategory.MARKET_RISK,
                probability=ProbabilityLevel.HIGH,
                impact=ImpactLevel.MEDIUM,
                risk_score=6.0,
                triggers=["新竞争者进入", "价格战", "竞争对手创新"],
                consequences=["价格压力增加", "客户流失", "利润率下降"],
                mitigation_strategies=["差异化竞争", "客户忠诚度建设", "成本控制"],
                owner="战略部门",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            )
        ]

    def _create_financial_risks(self, project_context: Dict[str, Any]) -> List[Risk]:
        """创建财务风险"""
        return [
            Risk(
                id="cash_flow_risk",
                name="现金流风险",
                description="项目可能面临现金流紧张，影响正常运营",
                category=RiskCategory.FINANCIAL_RISK,
                probability=ProbabilityLevel.MEDIUM,
                impact=ImpactLevel.HIGH,
                risk_score=7.0,
                triggers=["收入延迟", "成本超支", "融资困难"],
                consequences=["运营中断", "项目延期", "信誉受损"],
                mitigation_strategies=["现金流预测", "融资渠道准备", "成本控制"],
                owner="财务部门",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            )
        ]

    def _create_operational_risks(self, project_context: Dict[str, Any]) -> List[Risk]:
        """创建运营风险"""
        return [
            Risk(
                id="supply_chain_risk",
                name="供应链中断风险",
                description="供应链可能出现问题，影响生产和交付",
                category=RiskCategory.OPERATIONAL_RISK,
                probability=ProbabilityLevel.MEDIUM,
                impact=ImpactLevel.HIGH,
                risk_score=7.0,
                triggers=["供应商问题", "物流中断", "原材料短缺"],
                consequences=["生产停滞", "交付延迟", "成本增加"],
                mitigation_strategies=["供应商多元化", "库存策略", "应急预案"],
                owner="运营部门",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            )
        ]

    def _create_strategic_risks(self, project_context: Dict[str, Any]) -> List[Risk]:
        """创建战略风险"""
        return [
            Risk(
                id="strategy_misalignment_risk",
                name="战略执行偏差风险",
                description="项目执行可能偏离战略目标，影响长期发展",
                category=RiskCategory.STRATEGIC_RISK,
                probability=ProbabilityLevel.MEDIUM,
                impact=ImpactLevel.CRITICAL,
                risk_score=8.0,
                triggers=["市场环境变化", "内部执行问题", "资源分配不当"],
                consequences=["战略目标无法实现", "资源浪费", "竞争优势丧失"],
                mitigation_strategies=["定期战略回顾", "绩效监控", "灵活调整机制"],
                owner="高层管理",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            )
        ]

    def _create_complexity_risk(self, project_context: Dict[str, Any]) -> Risk:
        """创建复杂性风险"""
        return Risk(
            id="project_complexity_risk",
            name="项目复杂性风险",
            description="项目规模大、复杂度高，可能导致管理和执行困难",
            category=RiskCategory.OPERATIONAL_RISK,
            probability=ProbabilityLevel.HIGH,
            impact=ImpactLevel.HIGH,
            risk_score=8.0,
            triggers=["协调困难", "沟通不畅", "资源冲突"],
            consequences=["项目延期", "成本超支", "质量下降"],
            mitigation_strategies=["分阶段实施", "强化项目管理", "明确责任分工"],
            owner="项目经理",
            timeline="项目全程",
            detected_at=datetime.now().isoformat()
        )

    def _create_timeline_risk(self, project_context: Dict[str, Any]) -> Risk:
        """创建时间风险"""
        return Risk(
            id="timeline_pressure_risk",
            name="时间压力风险",
            description="项目时间紧迫，可能导致质量下降或成本增加",
            category=RiskCategory.OPERATIONAL_RISK,
            probability=ProbabilityLevel.HIGH,
            impact=ImpactLevel.MEDIUM,
            risk_score=6.0,
            triggers=["进度延误", "资源不足", "质量问题"],
            consequences=["项目延期", "成本增加", "质量下降"],
            mitigation_strategies=["合理规划", "资源优先分配", "质量监控"],
            owner="项目经理",
            timeline="项目全程",
            detected_at=datetime.now().isoformat()
        )

    def _create_risk_from_keyword(self, keyword: str, category: RiskCategory,
                                content: str, role: str, index: int) -> Optional[Risk]:
        """从关键词创建风险"""
        try:
            # 根据关键词和类别推断风险详情
            risk_details = self._infer_risk_details(keyword, category, content)

            return Risk(
                id=f"risk_{category.value}_{index}",
                name=risk_details['name'],
                description=risk_details['description'],
                category=category,
                probability=risk_details['probability'],
                impact=risk_details['impact'],
                risk_score=risk_details['risk_score'],
                triggers=risk_details['triggers'],
                consequences=risk_details['consequences'],
                mitigation_strategies=risk_details['mitigation_strategies'],
                owner=role,
                timeline="待评估",
                detected_at=datetime.now().isoformat()
            )

        except Exception as e:
            logger.error(f"从关键词创建风险失败: {str(e)}")
            return None

    def _infer_risk_details(self, keyword: str, category: RiskCategory,
                          content: str) -> Dict[str, Any]:
        """推断风险详情"""
        # 基础风险详情模板
        base_details = {
            'name': f"{keyword}相关风险",
            'description': f"检测到与{keyword}相关的潜在风险",
            'probability': ProbabilityLevel.MEDIUM,
            'impact': ImpactLevel.MEDIUM,
            'risk_score': 5.0,
            'triggers': [keyword],
            'consequences': [f"{keyword}可能导致负面影响"],
            'mitigation_strategies': [f"监控{keyword}相关指标"]
        }

        # 根据类别调整详情
        category_adjustments = {
            RiskCategory.MARKET_RISK: {
                'probability': ProbabilityLevel.MEDIUM,
                'impact': ImpactLevel.HIGH,
                'risk_score': 6.0,
                'consequences': ["市场份额下降", "收入减少", "客户流失"],
                'mitigation_strategies': ["市场监测", "客户调研", "竞争分析"]
            },
            RiskCategory.FINANCIAL_RISK: {
                'probability': ProbabilityLevel.MEDIUM,
                'impact': ImpactLevel.HIGH,
                'risk_score': 7.0,
                'consequences': ["现金流问题", "利润下降", "财务损失"],
                'mitigation_strategies': ["财务监控", "成本控制", "融资准备"]
            },
            RiskCategory.OPERATIONAL_RISK: {
                'probability': ProbabilityLevel.HIGH,
                'impact': ImpactLevel.MEDIUM,
                'risk_score': 6.0,
                'consequences': ["运营中断", "效率下降", "质量问题"],
                'mitigation_strategies': ["流程优化", "质量控制", "应急预案"]
            },
            RiskCategory.STRATEGIC_RISK: {
                'probability': ProbabilityLevel.MEDIUM,
                'impact': ImpactLevel.CRITICAL,
                'risk_score': 8.0,
                'consequences': ["战略目标无法实现", "竞争优势丧失", "长期影响"],
                'mitigation_strategies': ["战略回顾", "环境扫描", "灵活调整"]
            }
        }

        # 应用类别调整
        if category in category_adjustments:
            base_details.update(category_adjustments[category])

        # 根据内容关键词调整
        if any(word in content for word in ['高', '严重', '关键']):
            base_details['impact'] = ImpactLevel.HIGH
            base_details['risk_score'] += 1.0

        if any(word in content for word in ['可能', '潜在', '风险']):
            base_details['probability'] = ProbabilityLevel.MEDIUM

        # 重新计算风险评分
        prob_score = {
            ProbabilityLevel.VERY_HIGH: 0.9,
            ProbabilityLevel.HIGH: 0.7,
            ProbabilityLevel.MEDIUM: 0.5,
            ProbabilityLevel.LOW: 0.3,
            ProbabilityLevel.VERY_LOW: 0.1
        }[base_details['probability']]

        impact_score = {
            ImpactLevel.CRITICAL: 1.0,
            ImpactLevel.HIGH: 0.8,
            ImpactLevel.MEDIUM: 0.6,
            ImpactLevel.LOW: 0.4,
            ImpactLevel.MINIMAL: 0.2
        }[base_details['impact']]

        base_details['risk_score'] = prob_score * impact_score * 10

        return base_details

    def _create_industry_risk(self, description: str, category: RiskCategory,
                            project_context: Dict[str, Any]) -> Risk:
        """创建行业风险"""
        return Risk(
            id=f"industry_risk_{category.value}_{datetime.now().timestamp()}",
            name=f"{category.value} - {description}",
            description=f"行业特有的{description}风险",
            category=category,
            probability=ProbabilityLevel.MEDIUM,
            impact=ImpactLevel.MEDIUM,
            risk_score=5.0,
            triggers=[description],
            consequences=[f"{description}可能影响项目成功"],
            mitigation_strategies=[f"制定{description}应对策略"],
            owner="行业专家",
            timeline="项目全程",
            detected_at=datetime.now().isoformat()
        )

    def _create_generic_risks(self, project_context: Dict[str, Any]) -> List[Risk]:
        """创建通用风险"""
        return [
            Risk(
                id="generic_execution_risk",
                name="执行风险",
                description="项目执行过程中可能遇到的各种问题和挑战",
                category=RiskCategory.OPERATIONAL_RISK,
                probability=ProbabilityLevel.MEDIUM,
                impact=ImpactLevel.MEDIUM,
                risk_score=5.0,
                triggers=["资源不足", "协调问题", "技术难题"],
                consequences=["项目延期", "成本超支", "质量下降"],
                mitigation_strategies=["强化项目管理", "资源准备", "风险监控"],
                owner="项目经理",
                timeline="项目全程",
                detected_at=datetime.now().isoformat()
            )
        ]

    def _deduplicate_risks(self, risks: List[Risk]) -> List[Risk]:
        """去重和合并风险"""
        unique_risks = []
        seen_names = set()

        for risk in risks:
            # 简单的去重逻辑：基于风险名称
            if risk.name not in seen_names:
                unique_risks.append(risk)
                seen_names.add(risk.name)
            else:
                # 如果已存在相同名称的风险，合并信息
                existing_risk = next(r for r in unique_risks if r.name == risk.name)
                self._merge_risk_info(existing_risk, risk)

        return unique_risks

    def _merge_risk_info(self, existing_risk: Risk, new_risk: Risk):
        """合并风险信息"""
        # 合并触发因素
        existing_risk.triggers.extend([t for t in new_risk.triggers if t not in existing_risk.triggers])

        # 合并后果
        existing_risk.consequences.extend([c for c in new_risk.consequences if c not in existing_risk.consequences])

        # 合并缓解策略
        existing_risk.mitigation_strategies.extend([s for s in new_risk.mitigation_strategies if s not in existing_risk.mitigation_strategies])

        # 更新风险评分（取较高值）
        if new_risk.risk_score > existing_risk.risk_score:
            existing_risk.probability = new_risk.probability
            existing_risk.impact = new_risk.impact
            existing_risk.risk_score = new_risk.risk_score

    def _generate_risk_summary(self, risks: List[Risk]) -> Dict[str, Any]:
        """生成风险摘要"""
        total_risks = len(risks)

        # 按类别统计
        category_count = {}
        for risk in risks:
            category = risk.category.value
            category_count[category] = category_count.get(category, 0) + 1

        # 按风险等级统计
        level_count = {}
        for risk in risks:
            level = self._get_risk_level(risk.risk_score).value
            level_count[level] = level_count.get(level, 0) + 1

        # 计算平均风险评分
        avg_risk_score = sum(r.risk_score for r in risks) / total_risks if total_risks > 0 else 0

        # 识别前5个最高风险
        top_risks = sorted(risks, key=lambda x: x.risk_score, reverse=True)[:5]

        return {
            'total_risks': total_risks,
            'average_risk_score': round(avg_risk_score, 2),
            'category_distribution': category_count,
            'risk_level_distribution': level_count,
            'top_risks': [
                {
                    'name': risk.name,
                    'category': risk.category.value,
                    'risk_score': risk.risk_score,
                    'level': self._get_risk_level(risk.risk_score).value
                }
                for risk in top_risks
            ]
        }

    def _get_risk_level(self, risk_score: float) -> RiskLevel:
        """根据评分获取风险等级"""
        if risk_score >= 8:
            return RiskLevel.CRITICAL
        elif risk_score >= 6:
            return RiskLevel.HIGH
        elif risk_score >= 4:
            return RiskLevel.MEDIUM
        elif risk_score >= 2:
            return RiskLevel.LOW
        else:
            return RiskLevel.MINIMAL

    def _generate_risk_recommendations(self, risks: List[Risk],
                                     project_context: Dict[str, Any]) -> List[str]:
        """生成风险建议"""
        recommendations = []

        # 基于高风险等级的建议
        high_risks = [r for r in risks if r.risk_score >= 7]
        if high_risks:
            recommendations.append(f"重点关注{len(high_risks)}个高风险项，制定详细应对计划")

        # 基于风险类别的建议
        category_counts = {}
        for risk in risks:
            category = risk.category.value
            category_counts[category] = category_counts.get(category, 0) + 1

        if category_counts:
            top_category = max(category_counts, key=category_counts.get)
            recommendations.append(f"加强{top_category}方面的风险管控措施")

        # 通用建议
        recommendations.extend([
            "建立风险监控机制，定期评估风险状态",
            "制定应急预案，确保风险发生时能够快速响应",
            "加强团队风险意识培训",
            "建立风险报告制度，及时上报风险变化"
        ])

        return recommendations[:6]  # 返回前6个建议

    def format_risk_assessment_for_output(self, assessment: RiskAssessment) -> Dict[str, Any]:
        """
        格式化风险评估用于输出

        Args:
            assessment: 风险评估结果

        Returns:
            格式化的风险评估数据
        """
        try:
            formatted_risks = []

            for risk in assessment.identified_risks:
                formatted_risk = {
                    'id': risk.id,
                    'name': risk.name,
                    'description': risk.description,
                    'category': risk.category.value,
                    'category_display': self._get_category_display_name(risk.category),
                    'probability': risk.probability.value,
                    'probability_display': self._get_probability_display_name(risk.probability),
                    'impact': risk.impact.value,
                    'impact_display': self._get_impact_display_name(risk.impact),
                    'risk_score': round(risk.risk_score, 1),
                    'risk_level': self._get_risk_level(risk.risk_score).value,
                    'risk_level_display': self._get_risk_level_display_name(self._get_risk_level(risk.risk_score)),
                    'triggers': risk.triggers,
                    'consequences': risk.consequences,
                    'mitigation_strategies': risk.mitigation_strategies,
                    'owner': risk.owner,
                    'timeline': risk.timeline
                }
                formatted_risks.append(formatted_risk)

            # 按风险评分排序
            formatted_risks.sort(key=lambda x: x['risk_score'], reverse=True)

            return {
                'assessment_id': assessment.assessment_id,
                'project_context': assessment.project_context,
                'risks': formatted_risks,
                'summary': assessment.risk_summary,
                'recommendations': assessment.recommendations,
                'assessment_date': assessment.assessment_date,
                'assessor': assessment.assessor,
                'risk_overview': {
                    'total_count': len(formatted_risks),
                    'critical_count': len([r for r in formatted_risks if r['risk_level'] == 'critical']),
                    'high_count': len([r for r in formatted_risks if r['risk_level'] == 'high']),
                    'medium_count': len([r for r in formatted_risks if r['risk_level'] == 'medium']),
                    'low_count': len([r for r in formatted_risks if r['risk_level'] in ['low', 'minimal']])
                }
            }

        except Exception as e:
            logger.error(f"格式化风险评估失败: {str(e)}")
            return {'error': str(e)}

    def _get_category_display_name(self, category: RiskCategory) -> str:
        """获取类别显示名称"""
        display_names = {
            RiskCategory.MARKET_RISK: "市场风险",
            RiskCategory.FINANCIAL_RISK: "财务风险",
            RiskCategory.OPERATIONAL_RISK: "运营风险",
            RiskCategory.STRATEGIC_RISK: "战略风险",
            RiskCategory.COMPLIANCE_RISK: "合规风险",
            RiskCategory.TECHNOLOGY_RISK: "技术风险",
            RiskCategory.REPUTATION_RISK: "声誉风险"
        }
        return display_names.get(category, category.value)

    def _get_probability_display_name(self, probability: ProbabilityLevel) -> str:
        """获取概率显示名称"""
        display_names = {
            ProbabilityLevel.VERY_HIGH: "很高",
            ProbabilityLevel.HIGH: "高",
            ProbabilityLevel.MEDIUM: "中等",
            ProbabilityLevel.LOW: "低",
            ProbabilityLevel.VERY_LOW: "很低"
        }
        return display_names.get(probability, probability.value)

    def _get_impact_display_name(self, impact: ImpactLevel) -> str:
        """获取影响显示名称"""
        display_names = {
            ImpactLevel.CRITICAL: "严重",
            ImpactLevel.HIGH: "高",
            ImpactLevel.MEDIUM: "中等",
            ImpactLevel.LOW: "低",
            ImpactLevel.MINIMAL: "极低"
        }
        return display_names.get(impact, impact.value)

    def _get_risk_level_display_name(self, level: RiskLevel) -> str:
        """获取风险等级显示名称"""
        display_names = {
            RiskLevel.CRITICAL: "严重风险",
            RiskLevel.HIGH: "高风险",
            RiskLevel.MEDIUM: "中等风险",
            RiskLevel.LOW: "低风险",
            RiskLevel.MINIMAL: "极低风险"
        }
        return display_names.get(level, level.value)


if __name__ == "__main__":
    # 测试风险评估器
    try:
        assessor = RiskAssessor()

        # 模拟项目上下文
        test_context = {
            'project_type': '市场进入',
            'industry': '科技互联网',
            'scale': '大型',
            'timeline': '紧张',
            'description': '新产品进入市场的战略分析'
        }

        # 模拟对话数据
        test_conversation = {
            'conversation_id': 'test_001',
            'messages': [
                {
                    'role': 'Manager',
                    'content': '这个项目需要关注市场竞争风险和现金流问题'
                },
                {
                    'role': 'Consultant',
                    'content': '根据市场调研，客户需求存在不确定性，可能影响产品定位'
                }
            ]
        }

        # 进行风险评估
        assessment = assessor.assess_project_risks(test_context, test_conversation)

        # 格式化输出
        formatted = assessor.format_risk_assessment_for_output(assessment)

        print(f"风险评估完成，识别了 {formatted['risk_overview']['total_count']} 个风险")
        print(f"严重风险: {formatted['risk_overview']['critical_count']} 个")
        print(f"高风险: {formatted['risk_overview']['high_count']} 个")

        print("\n前3个最高风险:")
        for i, risk in enumerate(formatted['risks'][:3], 1):
            print(f"{i}. {risk['name']} ({risk['risk_level_display']}) - 评分: {risk['risk_score']}")

        print("\n建议:")
        for rec in formatted['recommendations']:
            print(f"- {rec}")

    except Exception as e:
        print(f"测试失败: {str(e)}")