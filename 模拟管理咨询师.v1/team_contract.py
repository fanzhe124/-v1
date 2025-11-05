from typing import Dict, List, Optional, Tuple
from config import Config
import re

class ConversationClock:
    """语料时钟 - 控制发言顺序和节奏"""

    def __init__(self):
        """初始化语料时钟"""
        # 基础发言顺序：PM → SC → C → PM
        self.base_order = ["manager", "senior_consultant", "consultant", "manager"]
        self.current_index = 0
        self.round_count = 0
        self.is_user_intervention = False
        self.user_turn_active = False

    def get_next_speaker(self, current_speaker: str, user_intervened: bool = False) -> Tuple[str, bool]:
        """获取下一个发言者"""
        if user_intervened or self.user_turn_active:
            # 用户介入时，暂停时钟
            self.user_turn_active = True
            return "USER", True

        try:
            current_index = self.base_order.index(current_speaker)

            # 检查是否完成一轮
            if current_index == len(self.base_order) - 1:
                self.round_count += 1
                self.current_index = 0
                return self.base_order[0], False
            else:
                self.current_index = current_index + 1
                return self.base_order[self.current_index], False

        except ValueError:
            # 如果找不到当前发言者，返回第一个
            self.current_index = 0
            return self.base_order[0], False

    def reset_clock(self):
        """重置时钟"""
        self.current_index = 0
        self.round_count = 0
        self.is_user_intervention = False
        self.user_turn_active = False

    def get_current_order(self) -> List[str]:
        """获取当前发言顺序"""
        return self.base_order.copy()

    def get_round_info(self) -> Dict:
        """获取轮次信息"""
        return {
            "current_round": self.round_count + 1,
            "current_speaker_index": self.current_index,
            "current_speaker": self.base_order[self.current_index] if self.current_index < len(self.base_order) else None,
            "user_turn_active": self.user_turn_active
        }

    def enable_user_intervention(self):
        """启用用户介入"""
        self.is_user_intervention = True
        self.user_turn_active = True

    def disable_user_intervention(self):
        """禁用用户介入，恢复时钟"""
        self.user_turn_active = False
        self.is_user_intervention = False

    def is_final_speaker(self, speaker: str) -> bool:
        """检查是否是最后一个发言者"""
        return speaker == self.base_order[-1]

class TeamContract:
    """团队契约 - 管理发言格式和团队规范"""

    def __init__(self):
        """初始化团队契约"""
        # 输出格式映射
        self.output_formats = {
            "manager": "【方向】{content}",
            "senior_consultant": "【框架】{content}",
            "consultant": "【事实/风险】{content}"
        }

        # 角色短名映射
        self.role_short_names = {
            "manager": "PM",
            "senior_consultant": "SC",
            "consultant": "C"
        }

        # 团队契约规则
        self.contract_rules = [
            "任何一轮讨论必须先由PM抛下一步问题",
            "SC必须先复述PM的问题+给出假设/框架，再阐述自己观点",
            "C必须先复述SC的假设+补充数据/案例，再提出1个风险或1个新事实",
            "最后PM收拢结论并指派下一任务",
            "任何人不得拿出与实际不符合的数据，所有数据和信息都必须具有明确的证据链"
        ]

        # 通用团队信息
        self.team_info = {
            "identity": "我们是专业的管理咨询三人项目组",
            "discussion_language": "中文",
            "free_mode_trigger": "/自由"
        }

    def apply_contract_format(self, speaker: str, content: str, role: str = None) -> str:
        """应用团队契约格式"""
        if role is None:
            role = speaker

        format_template = self.output_formats.get(role, "【{role}】{content}")
        return format_template.format(content=content, role=self.role_short_names.get(role, role))

    def validate_speaking_format(self, speaker: str, content: str, expected_content: str = "") -> Tuple[bool, str]:
        """验证发言格式是否符合团队契约"""
        role = speaker

        # 检查是否有正确的标签
        expected_tag = self._get_expected_tag(role)
        if not content.startswith(expected_tag):
            return False, f"发言必须以{expected_tag}开头"

        # 检查内容是否符合角色要求
        content_validation = self._validate_role_content(role, content, expected_content)
        if not content_validation[0]:
            return content_validation

        return True, "格式符合要求"

    def _get_expected_tag(self, role: str) -> str:
        """获取角色对应的标签"""
        format_template = self.output_formats.get(role, "【{role}】")
        return format_template.split("{")[0]

    def _validate_role_content(self, role: str, content: str, expected_content: str) -> Tuple[bool, str]:
        """验证角色内容是否符合要求"""
        role_requirements = {
            "manager": [
                "必须给出方向或结论",
                "必须指派下一步任务",
                "必须整合团队观点"
            ],
            "senior_consultant": [
                "必须提供分析框架",
                "必须基于PM的问题",
                "必须有逻辑结构"
            ],
            "consultant": [
                "必须提供数据或事实",
                "必须识别风险或问题",
                "必须基于SC的假设"
            ]
        }

        requirements = role_requirements.get(role, [])

        for requirement in requirements:
            if not self._check_requirement(content, requirement):
                return False, f"内容不符合要求：{requirement}"

        return True, "内容符合要求"

    def _check_requirement(self, content: str, requirement: str) -> bool:
        """检查具体要求"""
        # 这里可以实现更复杂的检查逻辑
        # 简化版本，检查关键词
        keywords = {
            "方向": ["方向", "结论", "建议", "决策"],
            "框架": ["框架", "分析", "结构", "模型"],
            "事实": ["数据", "事实", "风险", "问题", "调研"],
            "任务": ["任务", "下一步", "行动", "OKR"]
        }

        for key, words in keywords.items():
            if key in requirement:
                if not any(word in content for word in words):
                    return False

        return True

    def get_role_requirements(self, role: str) -> List[str]:
        """获取角色要求"""
        requirements = {
            "manager": {
                "speaking_pattern": "先分析问题本质，再提供结构化思考，最后给出行动建议",
                "content_focus": "定义问题、整合观点、指派任务",
                "common_phrases": ["基于我的McKinsey经验", "让我们用框架来思考", "关键在于", "结论是"]
            },
            "senior_consultant": {
                "speaking_pattern": "先复述任务，再给框架，最后要求数据",
                "content_focus": "构建分析框架、MECE分解、假设验证",
                "common_phrases": ["基于MECE原则", "我用RICE框架分析", "这个问题的结构是", "我需要以下数据"]
            },
            "consultant": {
                "speaking_pattern": "先复述任务，再给数据，最后标风险",
                "content_focus": "数据收集、风险识别、量化分析",
                "common_phrases": ["根据我爬到的数据", "模型显示", "置信度是", "数据来源是", "敏感性分析表明"]
            }
        }

        return requirements.get(role, {})

    def get_contract_summary(self) -> Dict:
        """获取团队契约摘要"""
        return {
            "team_identity": self.team_info["identity"],
            "discussion_language": self.team_info["discussion_language"],
            "output_formats": self.output_formats,
            "contract_rules": self.contract_rules,
            "free_mode_trigger": self.team_info["free_mode_trigger"],
            "role_short_names": self.role_short_names
        }

    def is_free_mode(self, user_input: str) -> bool:
        """检查是否为自由模式"""
        return self.team_info["free_mode_trigger"] in user_input

    def get_speaking_guidance(self, role: str, context: Dict) -> str:
        """获取发言指导"""
        requirements = self.get_role_requirements(role)

        guidance = f"""
作为{self.role_short_names.get(role, role)}，您的发言要求：

发言模式：{requirements.get('speaking_pattern', '')}
内容重点：{requirements.get('content_focus', '')}

常用表达：
{chr(10).join(f"• {phrase}" for phrase in requirements.get('common_phrases', []))}

当前上下文：{context.get('current_task', '无特定任务')}
前一个发言：{context.get('previous_speaker', '无')}
"""

        return guidance

class ContractManager:
    """契约管理器 - 整合语料时钟和团队契约"""

    def __init__(self):
        """初始化契约管理器"""
        self.conversation_clock = ConversationClock()
        self.team_contract = TeamContract()
        self.current_project_context = {}
        self.is_free_mode = False

    def initialize_discussion(self, project_context: Dict):
        """初始化讨论"""
        self.current_project_context = project_context
        self.conversation_clock.reset_clock()
        self.is_free_mode = False

    def get_next_action(self, current_speaker: str, user_input: str = "") -> Dict:
        """获取下一个行动"""
        # 检查是否为自由模式
        if self.team_contract.is_free_mode(user_input):
            self.is_free_mode = True
            return {
                "action": "free_mode",
                "message": "自由模式已开启，可进行头脑风暴",
                "format_constraint": False
            }

        # 检查用户介入
        user_intervened = self._check_user_intervention(user_input)
        if user_intervened:
            self.conversation_clock.enable_user_intervention()
            return {
                "action": "user_intervention",
                "message": "用户已介入讨论",
                "next_speaker": "USER",
                "format_constraint": False
            }

        # 获取下一个发言者
        next_speaker, is_complete = self.conversation_clock.get_next_speaker(current_speaker)

        if is_complete:
            return {
                "action": "round_complete",
                "message": "一轮讨论完成",
                "next_speaker": next_speaker,
                "format_constraint": True
            }
        else:
            return {
                "action": "next_turn",
                "message": f"轮到{self.team_contract.role_short_names.get(next_speaker, next_speaker)}发言",
                "next_speaker": next_speaker,
                "format_constraint": True
            }

    def format_response(self, speaker: str, content: str) -> str:
        """格式化回复"""
        if self.is_free_mode:
            return content

        return self.team_contract.apply_contract_format(speaker, content)

    def validate_response(self, speaker: str, content: str) -> Tuple[bool, str]:
        """验证回复"""
        if self.is_free_mode:
            return True, "自由模式，无格式限制"

        return self.team_contract.validate_speaking_format(speaker, content)

    def get_speaking_guidance(self, speaker: str) -> str:
        """获取发言指导"""
        context = {
            "current_task": self.current_project_context.get("current_task", ""),
            "previous_speaker": self.current_project_context.get("previous_speaker", ""),
            "project_phase": self.current_project_context.get("project_phase", "")
        }

        return self.team_contract.get_speaking_guidance(speaker, context)

    def _check_user_intervention(self, user_input: str) -> bool:
        """检查用户是否介入"""
        # 简单的介入检测逻辑
        intervention_keywords = ["等一下", "我想问", "不对", "我有疑问", "让我说"]
        return any(keyword in user_input for keyword in intervention_keywords)

    def get_contract_status(self) -> Dict:
        """获取契约状态"""
        return {
            "clock_info": self.conversation_clock.get_round_info(),
            "contract_summary": self.team_contract.get_contract_summary(),
            "current_project": self.current_project_context,
            "free_mode": self.is_free_mode
        }

    def reset_contract(self):
        """重置契约"""
        self.conversation_clock.reset_clock()
        self.is_free_mode = False
        self.current_project_context = {}

# 全局契约管理器实例
contract_manager = ContractManager()