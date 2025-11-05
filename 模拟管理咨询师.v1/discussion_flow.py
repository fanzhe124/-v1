from enum import Enum
from typing import Dict, List, Optional, Tuple
from config import Config

class DiscussionState(Enum):
    """讨论状态枚举"""
    S0_QUESTION = "question"      # 用户提问
    S1_STANCE = "stance"          # 定界
    S2_SPLIT = "split"            # 拆骨
    S3_SOURCE = "source"          # 补数
    S4_SOLUTION = "solution"      # 立论
    S5_STORYLINE = "storyline"    # 收口

class StateConfig:
    """状态配置类"""

    @staticmethod
    def get_state_config() -> Dict[str, Dict]:
        """获取状态配置"""
        return {
            DiscussionState.S0_QUESTION.value: {
                "name": "S0 提问",
                "description": "用户主导的提问阶段",
                "driver": "USER",
                "challenger": None,
                "required_output": "问题陈述",
                "time_box": "无限制",
                "key_question": "您希望我们解决什么问题？",
                "output_format": "自由格式"
            },
            DiscussionState.S1_STANCE.value: {
                "name": "S1 定界",
                "description": "定义问题边界和成功标准",
                "driver": "manager",
                "challenger": "USER",
                "required_output": "问题陈述书 + 成功标准",
                "time_box": "15 min",
                "key_question": "我们在解决谁的什么问题？",
                "output_format": "【方向】客户画像、痛点指标、成功标准、时间盒",
                "card_type": "BOUNDARY"
            },
            DiscussionState.S2_SPLIT.value: {
                "name": "S2 拆骨",
                "description": "MECE问题分解和优先级排序",
                "driver": "senior_consultant",
                "challenger": "consultant",
                "required_output": "二级问题树 + 优先级矩阵",
                "time_box": "30 min",
                "key_question": "MECE 了吗？",
                "output_format": "【框架】问题树状图 + RICE排序",
                "card_type": "MECE"
            },
            DiscussionState.S3_SOURCE.value: {
                "name": "S3 补数",
                "description": "数据收集和置信度评估",
                "driver": "consultant",
                "challenger": "senior_consultant",
                "required_output": "数据包 + 缺口清单",
                "time_box": "2 h",
                "key_question": "数据多少置信度？",
                "output_format": "【事实/风险】数据来源、置信度%、缺口补采计划",
                "card_type": "DATA_MAP"
            },
            DiscussionState.S4_SOLUTION.value: {
                "name": "S4 立论",
                "description": "假设验证和解决方案形成",
                "driver": "senior_consultant",
                "challenger": "manager",
                "required_output": "假设清单 + 验证结果",
                "time_box": "1 h",
                "key_question": "So What?",
                "output_format": "【框架】假设-事实-判断三栏表 + 反证风险",
                "card_type": "HYPOTHESIS"
            },
            DiscussionState.S5_STORYLINE.value: {
                "name": "S5 收口",
                "description": "金字塔故事和下一步计划",
                "driver": "manager",
                "challenger": "全体",
                "required_output": "金字塔故事 + 下一步OKR",
                "time_box": "30 min",
                "key_question": "1页storyline过关吗？",
                "output_format": "【方向】金字塔3层结论 + OKR行动计划",
                "card_type": "STORYLINE"
            }
        }

class DiscussionFlow:
    """讨论流程控制器"""

    def __init__(self):
        """初始化讨论流程"""
        self.current_state = DiscussionState.S0_QUESTION
        self.state_history: List[Dict] = []
        self.state_config = StateConfig.get_state_config()
        self.is_user_intervention = False

    def get_current_state(self) -> DiscussionState:
        """获取当前状态"""
        return self.current_state

    def get_state_config(self, state: DiscussionState = None) -> Dict:
        """获取状态配置"""
        if state is None:
            state = self.current_state
        return self.state_config.get(state.value, {})

    def advance_state(self, user_input: str = "") -> bool:
        """推进到下一个状态"""
        if self.current_state == DiscussionState.S5_STORYLINE:
            return False  # 已到最终状态

        state_order = [
            DiscussionState.S0_QUESTION,
            DiscussionState.S1_STANCE,
            DiscussionState.S2_SPLIT,
            DiscussionState.S3_SOURCE,
            DiscussionState.S4_SOLUTION,
            DiscussionState.S5_STORYLINE
        ]

        current_index = state_order.index(self.current_state)
        if current_index < len(state_order) - 1:
            # 记录当前状态到历史
            self._record_state(user_input)
            # 推进到下一状态
            self.current_state = state_order[current_index + 1]
            return True
        return False

    def can_user_intervene(self) -> bool:
        """检查用户是否可以介入"""
        return self.current_state != DiscussionState.S0_QUESTION

    def trigger_drift_card(self, reason: str) -> bool:
        """触发漂移卡，返回到S1定界状态"""
        if self.current_state != DiscussionState.S0_QUESTION:
            # 记录漂移原因
            self._record_state(f"边界漂移: {reason}")
            self.current_state = DiscussionState.S1_STANCE
            self.is_user_intervention = True
            return True
        return False

    def get_next_action(self, current_speaker: str, user_input: str = "") -> Dict:
        """获取下一步行动指导"""
        state_config = self.get_state_config()

        return {
            "state": self.current_state.value,
            "state_name": state_config.get("name", ""),
            "driver": state_config.get("driver", ""),
            "challenger": state_config.get("challenger", ""),
            "key_question": state_config.get("key_question", ""),
            "required_output": state_config.get("required_output", ""),
            "time_box": state_config.get("time_box", ""),
            "output_format": state_config.get("output_format", ""),
            "card_type": state_config.get("card_type", ""),
            "user_can_intervene": self.can_user_intervene()
        }

    def get_state_progress(self) -> List[Dict]:
        """获取状态进度"""
        states = [
            DiscussionState.S0_QUESTION,
            DiscussionState.S1_STANCE,
            DiscussionState.S2_SPLIT,
            DiscussionState.S3_SOURCE,
            DiscussionState.S4_SOLUTION,
            DiscussionState.S5_STORYLINE
        ]

        progress = []
        for i, state in enumerate(states):
            config = self.state_config.get(state.value, {})
            is_completed = state.value < self.current_state.value
            is_current = state == self.current_state

            progress.append({
                "order": i + 1,
                "state": state.value,
                "name": config.get("name", ""),
                "description": config.get("description", ""),
                "driver": config.get("driver", ""),
                "is_completed": is_completed,
                "is_current": is_current,
                "time_box": config.get("time_box", "")
            })

        return progress

    def reset_flow(self):
        """重置讨论流程"""
        self.current_state = DiscussionState.S0_QUESTION
        self.state_history.clear()
        self.is_user_intervention = False

    def _record_state(self, user_input: str):
        """记录状态到历史"""
        state_config = self.get_state_config()
        self.state_history.append({
            "state": self.current_state.value,
            "state_name": state_config.get("name", ""),
            "user_input": user_input,
            "timestamp": self._get_timestamp()
        })

    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def validate_state_transition(self, from_state: str, to_state: str) -> bool:
        """验证状态转换是否合法"""
        try:
            from_enum = DiscussionState(from_state)
            to_enum = DiscussionState(to_state)

            state_order = [
                DiscussionState.S0_QUESTION,
                DiscussionState.S1_STANCE,
                DiscussionState.S2_SPLIT,
                DiscussionState.S3_SOURCE,
                DiscussionState.S4_SOLUTION,
                DiscussionState.S5_STORYLINE
            ]

            from_index = state_order.index(from_enum)
            to_index = state_order.index(to_enum)

            # 只允许向前推进，或者漂移回S1
            if to_index == from_index + 1:
                return True
            elif to_enum == DiscussionState.S1_STANCE:
                return True  # 漂移卡允许回到S1
            return False

        except (ValueError, IndexError):
            return False

    def get_flow_summary(self) -> Dict:
        """获取流程总结"""
        return {
            "current_state": self.current_state.value,
            "current_state_name": self.state_config.get(self.current_state.value, {}).get("name", ""),
            "progress": self.get_state_progress(),
            "state_history": self.state_history,
            "user_intervention": self.is_user_intervention,
            "total_states": len(DiscussionState)
        }

# 全局流程实例
discussion_flow = DiscussionFlow()