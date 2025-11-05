#!/usr/bin/env python3
"""
问题复杂度评估和验证系统
"""

import re
from typing import Dict, List, Tuple
from glm_client import GLMClient

class QuestionValidator:
    """问题复杂度评估和验证器"""

    def __init__(self):
        self.glm_client = GLMClient()

    def assess_question_complexity(self, question: str) -> Dict:
        """评估问题复杂度"""
        # 基础复杂度指标
        complexity_score = 0
        factors = []

        # 1. 问题长度
        if len(question) > 100:
            complexity_score += 1
            factors.append("问题较长")
        if len(question) > 200:
            complexity_score += 1
            factors.append("问题很长")

        # 2. 是否包含多个子问题
        question_count = len(re.findall(r'[？?]', question))
        if question_count > 1:
            complexity_score += question_count - 1
            factors.append(f"包含{question_count}个子问题")

        # 3. 是否涉及多个维度
        dimensions = []
        dimension_keywords = {
            "市场": ["市场", "行业", "竞争", "需求", "趋势"],
            "财务": ["财务", "成本", "收入", "利润", "投资", "预算"],
            "运营": ["运营", "流程", "效率", "管理", "组织"],
            "技术": ["技术", "系统", "平台", "数字化", "IT"],
            "战略": ["战略", "规划", "发展", "目标", "愿景"],
            "人力资源": ["人力", "人员", "团队", "招聘", "培训"]
        }

        for dimension, keywords in dimension_keywords.items():
            if any(keyword in question for keyword in keywords):
                dimensions.append(dimension)

        if len(dimensions) > 2:
            complexity_score += len(dimensions) - 2
            factors.append(f"涉及{len(dimensions)}个维度: {', '.join(dimensions)}")

        # 4. 是否要求比较分析
        if any(word in question for word in ["比较", "对比", "优劣势", "差异"]):
            complexity_score += 1
            factors.append("需要比较分析")

        # 5. 是否要求预测或规划
        if any(word in question for word in ["预测", "规划", "未来", "趋势", "前景"]):
            complexity_score += 1
            factors.append("需要预测分析")

        # 6. 是否涉及数据分析
        if any(word in question for word in ["数据", "分析", "统计", "量化"]):
            complexity_score += 1
            factors.append("需要数据分析")

        # 确定复杂度等级
        if complexity_score <= 2:
            complexity_level = "简单"
            recommended_rounds = 1
        elif complexity_score <= 5:
            complexity_level = "中等"
            recommended_rounds = 2
        else:
            complexity_level = "复杂"
            recommended_rounds = 3

        return {
            "complexity_score": complexity_score,
            "complexity_level": complexity_level,
            "factors": factors,
            "dimensions": dimensions,
            "recommended_rounds": recommended_rounds,
            "question_length": len(question),
            "sub_questions": question_count
        }

    def generate_validation_questions(self, original_question: str, complexity_info: Dict) -> List[str]:
        """生成验证问题以确保分析的全面性"""
        validation_questions = []

        # 基于维度生成验证问题
        dimensions = complexity_info.get("dimensions", [])

        if "市场" in dimensions:
            validation_questions.append("市场规模和增长趋势如何？")
            validation_questions.append("主要竞争对手有哪些？")

        if "财务" in dimensions:
            validation_questions.append("成本结构和盈利模式是什么？")
            validation_questions.append("投资回报率预期如何？")

        if "运营" in dimensions:
            validation_questions.append("关键运营流程是什么？")
            validation_questions.append("如何提升运营效率？")

        if "技术" in dimensions:
            validation_questions.append("技术实现难度如何？")
            validation_questions.append("需要哪些技术资源？")

        if "战略" in dimensions:
            validation_questions.append("长期发展战略是什么？")
            validation_questions.append("如何应对市场变化？")

        if "人力资源" in dimensions:
            validation_questions.append("需要什么技能的团队？")
            validation_questions.append("如何组织团队结构？")

        # 基于复杂度因素生成验证问题
        factors = complexity_info.get("factors", [])

        if "需要比较分析" in factors:
            validation_questions.append("各选项的优劣势对比如何？")
            validation_questions.append("选择标准是什么？")

        if "需要预测分析" in factors:
            validation_questions.append("未来3-5年的发展趋势？")
            validation_questions.append("主要风险因素有哪些？")

        if "需要数据分析" in factors:
            validation_questions.append("关键数据指标有哪些？")
            validation_questions.append("数据来源可靠性如何？")

        # 如果没有特定维度，添加通用验证问题
        if not validation_questions:
            validation_questions = [
                "这个问题的核心目标是什么？",
                "成功的关键因素是什么？",
                "主要风险点在哪里？"
            ]

        # 限制验证问题数量
        return validation_questions[:5]

    def enhance_analysis_framework(self, question: str, complexity_info: Dict) -> str:
        """增强分析框架建议"""
        framework_suggestions = []

        dimensions = complexity_info.get("dimensions", [])
        complexity_level = complexity_info.get("complexity_level", "中等")

        # 基础框架建议
        if complexity_level == "复杂":
            framework_suggestions.append("建议采用系统性分析框架，确保各维度覆盖全面")
            framework_suggestions.append("需要进行多轮验证和交叉检查")

        # 维度特定建议
        dimension_frameworks = {
            "市场": ["市场规模分析", "竞争格局分析", "客户需求分析"],
            "财务": ["成本效益分析", "投资回报分析", "现金流分析"],
            "运营": ["流程优化分析", "效率提升分析", "资源配置分析"],
            "技术": ["技术可行性分析", "技术风险评估", "技术路线规划"],
            "战略": ["SWOT分析", "战略匹配度分析", "实施路径规划"],
            "人力资源": ["团队能力分析", "组织结构分析", "人才需求分析"]
        }

        for dimension in dimensions:
            if dimension in dimension_frameworks:
                framework_suggestions.extend(dimension_frameworks[dimension])

        # 通用分析框架
        common_frameworks = [
            "问题定义与边界确定",
            "现状分析与问题诊断",
            "方案设计与评估",
            "风险评估与缓解措施",
            "实施计划与时间表"
        ]

        framework_suggestions.extend(common_frameworks)

        # 去重并格式化
        unique_frameworks = list(set(framework_suggestions))

        return "\n".join([f"• {framework}" for framework in unique_frameworks[:8]])

    def should_use_enhanced_mode(self, complexity_info: Dict) -> bool:
        """判断是否应该使用增强分析模式"""
        return (
            complexity_info.get("complexity_score", 0) >= 4 or
            complexity_info.get("complexity_level") == "复杂" or
            len(complexity_info.get("dimensions", [])) >= 3
        )

    def generate_enhanced_prompts(self, original_question: str, complexity_info: Dict) -> Dict[str, str]:
        """为增强模式生成特定的提示词"""
        enhanced_prompts = {}

        dimensions = complexity_info.get("dimensions", [])
        validation_questions = self.generate_validation_questions(original_question, complexity_info)
        framework = self.enhance_analysis_framework(original_question, complexity_info)

        # Manager增强提示词
        manager_prompt = f"""你是项目经理，需要对复杂问题进行深度分析。

原始问题：{original_question}

问题复杂度：{complexity_info.get('complexity_level', '中等')}
涉及维度：{', '.join(dimensions) if dimensions else '综合分析'}

请特别注意：
1. 问题的系统性思考和全面性
2. 各维度之间的关联性和影响
3. 关键成功因素的定义和识别
4. 分析框架的整体设计和验证

分析框架建议：
{framework}

请以【框架设计】开头回答，确保分析的系统性。"""

        # Senior Consultant增强提示词
        senior_prompt = f"""你是高级顾问，需要对复杂问题进行结构化深度分析。

原始问题：{original_question}

验证问题清单：
{chr(10).join([f"{i+1}. {q}" for i, q in enumerate(validation_questions)])}

请特别注意：
1. 使用专业的分析框架和模型
2. 确保逻辑的严密性和完整性
3. 提供数据支撑和理论依据
4. 识别潜在的风险和机会

请以【深度分析】开头回答，确保分析的专业性。"""

        # Consultant增强提示词
        consultant_prompt = f"""你是咨询师，需要对复杂问题提供具体的实施建议和验证。

原始问题：{original_question}

请重点关注：
1. 具体的执行步骤和操作细节
2. 关键数据指标的收集和分析
3. 实施过程中的风险点识别
4. 可操作性的验证和测试方法

验证要点：
{chr(10).join([f"• 验证{q}" for q in validation_questions[:3]])}

请以【实施验证】开头回答，确保建议的可操作性。"""

        enhanced_prompts = {
            "manager": manager_prompt,
            "senior_consultant": senior_prompt,
            "consultant": consultant_prompt
        }

        return enhanced_prompts