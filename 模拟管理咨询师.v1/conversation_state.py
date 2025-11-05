from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from discussion_flow import DiscussionFlow, DiscussionState
from analysis_cards import AnalysisCardManager
from team_contract import ContractManager

@dataclass
class MessageState:
    """消息状态"""
    role_id: str
    role_name: str
    content: str
    timestamp: datetime
    message_type: str  # "user", "agent", "system"
    metadata: Dict = field(default_factory=dict)

@dataclass
class DiscussionContext:
    """讨论上下文"""
    project_goal: str = ""
    user_question: str = ""
    problem_type: str = ""
    current_task: str = ""
    previous_speaker: str = ""
    key_conclusions: List[str] = field(default_factory=list)
    identified_risks: List[str] = field(default_factory=list)
    data_sources: List[str] = field(default_factory=list)
    action_items: List[Dict] = field(default_factory=list)

@dataclass
class StateSnapshot:
    """状态快照"""
    discussion_state: str
    current_speaker: str
    discussion_context: Dict
    card_applied: Optional[str]
    messages_snapshot: List[Dict]
    timestamp: datetime

class ConversationStateManager:
    """对话状态管理器"""

    def __init__(self):
        """初始化状态管理器"""
        self.discussion_flow = DiscussionFlow()
        self.card_manager = AnalysisCardManager()
        self.contract_manager = ContractManager()

        # 当前对话状态
        self.current_conversation_id: Optional[str] = None
        self.current_speaker: Optional[str] = None
        self.messages: List[MessageState] = []
        self.discussion_context = DiscussionContext()
        self.state_snapshots: List[StateSnapshot] = []

        # 状态历史
        self.conversation_history: List[Dict] = []

        # 配置
        self.max_context_length = 50  # 最大保留消息数量
        self.auto_save_interval = 5   # 自动保存间隔

    def start_new_conversation(self, conversation_id: str, user_question: str) -> Dict:
        """开始新的对话"""
        # 重置所有状态
        self.current_conversation_id = conversation_id
        self.messages.clear()
        self.state_snapshots.clear()
        self.discussion_context = DiscussionContext()
        self.discussion_flow.reset_flow()
        self.contract_manager.reset_contract()

        # 设置初始上下文
        self.discussion_context.user_question = user_question
        self.discussion_context.problem_type = self._classify_problem_type(user_question)

        # 初始化契约管理器
        project_context = {
            "project_goal": user_question,
            "current_task": "S0_QUESTION",
            "project_phase": "initial"
        }
        self.contract_manager.initialize_discussion(project_context)

        # 创建初始消息
        initial_message = MessageState(
            role_id="USER",
            role_name="用户",
            content=user_question,
            timestamp=datetime.now(),
            message_type="user",
            metadata={"state": "S0_QUESTION"}
        )
        self.messages.append(initial_message)

        # 推进到S1状态
        self.discussion_flow.advance_state(user_question)

        # 设置当前发言者
        self.current_speaker = "manager"  # PM开始发言

        # 保存状态快照
        self._save_state_snapshot()

        return self.get_current_state()

    def add_message(self, role_id: str, role_name: str, content: str,
                   message_type: str = "agent", metadata: Dict = None) -> Dict:
        """添加消息"""
        if metadata is None:
            metadata = {}

        message = MessageState(
            role_id=role_id,
            role_name=role_name,
            content=content,
            timestamp=datetime.now(),
            message_type=message_type,
            metadata={
                **metadata,
                "discussion_state": self.discussion_flow.get_current_state().value,
                "current_speaker": self.current_speaker
            }
        )

        self.messages.append(message)

        # 更新上下文
        self._update_discussion_context(role_id, content)

        # 获取下一个行动
        next_action = self.contract_manager.get_next_action(
            self.current_speaker,
            content if role_id == "USER" else ""
        )

        # 更新发言者
        if next_action["action"] != "user_intervention":
            self.current_speaker = next_action.get("next_speaker", self.current_speaker)

        # 检查是否需要推进状态
        if self._should_advance_state(role_id, content):
            self.discussion_flow.advance_state(content)
            self.contract_manager.current_project_context["project_phase"] = self.discussion_flow.get_current_state().value

        # 定期保存快照
        if len(self.messages) % self.auto_save_interval == 0:
            self._save_state_snapshot()

        # 清理过长历史
        if len(self.messages) > self.max_context_length:
            self.messages = self.messages[-self.max_context_length:]

        return self.get_current_state()

    def get_current_state(self) -> Dict:
        """获取当前状态"""
        return {
            "conversation_id": self.current_conversation_id,
            "current_speaker": self.current_speaker,
            "discussion_state": self.discussion_flow.get_current_state().value,
            "discussion_flow": self.discussion_flow.get_flow_summary(),
            "contract_status": self.contract_manager.get_contract_status(),
            "discussion_context": self._serialize_discussion_context(),
            "recent_messages": self._get_recent_messages(5),
            "current_card": self._get_current_card_info(),
            "available_actions": self._get_available_actions()
        }

    def get_formatted_context_for_agent(self, role_id: str) -> str:
        """为AI代理格式化上下文"""
        # 获取最近的对话历史
        recent_messages = self._get_recent_messages(10, role_id)

        # 获取当前状态信息
        state_info = self.discussion_flow.get_current_state()
        state_config = self.discussion_flow.get_state_config()

        # 获取卡片指导
        card_guidance = ""
        current_card = self.card_manager.get_card_for_state(state_info.value)
        if current_card:
            discussion_context = self._serialize_discussion_context()
            card_result = current_card.apply_card(discussion_context, state_info.value)
            card_guidance = card_result.get("card_guidance", "")

        # 获取团队契约指导
        contract_guidance = self.contract_manager.get_speaking_guidance(role_id)

        # 构建完整的上下文
        context = f"""
=== 当前讨论状态 ===
状态：{state_config.get('name', state_info.value)}
司机：{state_config.get('driver', '')}
核心问题：{state_config.get('key_question', '')}
时间盒：{state_config.get('time_box', '')}

=== 讨论目标 ===
{self.discussion_context.user_question}

=== 最近对话 ===
{chr(10).join([f"{msg.role_name}: {msg.content}" for msg in recent_messages])}

=== 分析卡片指导 ===
{card_guidance}

=== 团队契约指导 ===
{contract_guidance}

=== 历史结论 ===
{chr(10).join([f"• {conclusion}" for conclusion in self.discussion_context.key_conclusions])}

=== 已识别风险 ===
{chr(10).join([f"• {risk}" for risk in self.discussion_context.identified_risks])}
"""

        return context

    def process_user_intervention(self, user_input: str) -> Dict:
        """处理用户介入"""
        # 添加用户消息
        self.add_message("USER", "用户", user_input, "user")

        # 检查是否触发漂移卡
        if self._should_trigger_drift_card(user_input):
            self.discussion_flow.trigger_drift_card(user_input)
            self.contract_manager.disable_user_intervention()
            self.current_speaker = "manager"  # 回到PM重新定界

        return self.get_current_state()

    def restore_from_snapshot(self, snapshot_index: int = -1) -> bool:
        """从快照恢复状态"""
        if not self.state_snapshots:
            return False

        try:
            snapshot = self.state_snapshots[snapshot_index]

            # 恢复讨论状态
            self.discussion_flow.current_state = DiscussionState(snapshot.discussion_state)
            self.current_speaker = snapshot.current_speaker

            # 恢复上下文
            self.discussion_context = DiscussionContext(**snapshot.discussion_context)

            # 恢复消息
            self.messages = []
            for msg_data in snapshot.messages_snapshot:
                message = MessageState(
                    role_id=msg_data["role_id"],
                    role_name=msg_data["role_name"],
                    content=msg_data["content"],
                    timestamp=datetime.fromisoformat(msg_data["timestamp"]),
                    message_type=msg_data["message_type"],
                    metadata=msg_data["metadata"]
                )
                self.messages.append(message)

            return True

        except (IndexError, KeyError, ValueError) as e:
            print(f"恢复快照失败: {e}")
            return False

    def export_conversation_history(self) -> Dict:
        """导出对话历史"""
        return {
            "conversation_id": self.current_conversation_id,
            "start_time": self.messages[0].timestamp.isoformat() if self.messages else None,
            "end_time": self.messages[-1].timestamp.isoformat() if self.messages else None,
            "total_messages": len(self.messages),
            "final_state": self.discussion_flow.get_current_state().value,
            "discussion_context": self._serialize_discussion_context(),
            "messages": [
                {
                    "role_id": msg.role_id,
                    "role_name": msg.role_name,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "message_type": msg.message_type,
                    "metadata": msg.metadata
                }
                for msg in self.messages
            ],
            "state_snapshots": [
                {
                    "discussion_state": snapshot.discussion_state,
                    "current_speaker": snapshot.current_speaker,
                    "discussion_context": snapshot.discussion_context,
                    "card_applied": snapshot.card_applied,
                    "timestamp": snapshot.timestamp.isoformat()
                }
                for snapshot in self.state_snapshots
            ]
        }

    def _classify_problem_type(self, question: str) -> str:
        """分类问题类型"""
        problem_keywords = {
            "增长战略": ["增长", "战略", "扩张", "发展", "市场", "营收", "利润"],
            "市场调查": ["调研", "市场", "客户", "需求", "调查", "分析"],
            "组织人力资源优化": ["组织", "人力", "团队", "人员", "架构", "效率"],
            "战略规划": ["规划", "战略", "长期", "目标", "愿景", "路径"],
            "问题诊断": ["问题", "故障", "诊断", "分析", "原因", "解决"]
        }

        for problem_type, keywords in problem_keywords.items():
            if any(keyword in question for keyword in keywords):
                return problem_type

        return "通用问题"

    def _update_discussion_context(self, role_id: str, content: str):
        """更新讨论上下文"""
        # 更新上一个发言者
        self.discussion_context.previous_speaker = role_id

        # 提取关键结论（简单实现）
        if "结论" in content or "建议" in content:
            conclusion = content[:100] + "..." if len(content) > 100 else content
            if conclusion not in self.discussion_context.key_conclusions:
                self.discussion_context.key_conclusions.append(conclusion)

        # 提取风险识别
        if "风险" in content or "问题" in content or "挑战" in content:
            risk = content[:100] + "..." if len(content) > 100 else content
            if risk not in self.discussion_context.identified_risks:
                self.discussion_context.identified_risks.append(risk)

        # 提取数据源
        if "数据" in content or "调研" in content or "来源" in content:
            if content not in self.discussion_context.data_sources:
                self.discussion_context.data_sources.append(content[:50])

    def _should_advance_state(self, role_id: str, content: str) -> bool:
        """判断是否应该推进状态"""
        # Manager完成总结后推进
        if role_id == "manager" and ("结论" in content or "下一步" in content):
            return True

        # 其他角色完成主要任务后推进
        if role_id in ["senior_consultant", "consultant"]:
            current_state = self.discussion_flow.get_current_state()
            if current_state == DiscussionState.S4_SOLUTION and role_id == "senior_consultant":
                return True
            elif current_state == DiscussionState.S3_SOURCE and role_id == "consultant":
                return True

        return False

    def _should_trigger_drift_card(self, user_input: str) -> bool:
        """判断是否触发漂移卡"""
        drift_keywords = ["重新定义", "边界不对", "问题错了", "方向偏了", "重新开始"]
        return any(keyword in user_input for keyword in drift_keywords)

    def _save_state_snapshot(self):
        """保存状态快照"""
        snapshot = StateSnapshot(
            discussion_state=self.discussion_flow.get_current_state().value,
            current_speaker=self.current_speaker,
            discussion_context=self._serialize_discussion_context(),
            card_applied=self._get_current_card_info().get("card_type") if self._get_current_card_info() else None,
            messages_snapshot=[
                {
                    "role_id": msg.role_id,
                    "role_name": msg.role_name,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                    "message_type": msg.message_type,
                    "metadata": msg.metadata
                }
                for msg in self.messages[-10:]  # 只保存最近10条消息
            ],
            timestamp=datetime.now()
        )

        self.state_snapshots.append(snapshot)

        # 限制快照数量
        if len(self.state_snapshots) > 20:
            self.state_snapshots = self.state_snapshots[-20:]

    def _get_recent_messages(self, count: int = 5, exclude_role: str = None) -> List[MessageState]:
        """获取最近的消息"""
        messages = self.messages
        if exclude_role:
            messages = [msg for msg in messages if msg.role_id != exclude_role]
        return messages[-count:]

    def _get_current_card_info(self) -> Optional[Dict]:
        """获取当前卡片信息"""
        current_state = self.discussion_flow.get_current_state().value
        card = self.card_manager.get_card_for_state(current_state)
        if card:
            return card.get_card_info()
        return None

    def _get_available_actions(self) -> List[Dict]:
        """获取可用行动"""
        actions = []

        # 用户介入
        if self.discussion_flow.can_user_intervene():
            actions.append({
                "action": "user_intervention",
                "description": "用户可以介入讨论",
                "available": True
            })

        # 触发漂移卡
        actions.append({
            "action": "trigger_drift",
            "description": "触发漂移卡，重新定义问题",
            "available": True
        })

        # 撤销操作
        if len(self.state_snapshots) > 1:
            actions.append({
                "action": "undo",
                "description": "撤销到上一个状态",
                "available": True
            })

        return actions

    def _serialize_discussion_context(self) -> Dict:
        """序列化讨论上下文"""
        return {
            "project_goal": self.discussion_context.project_goal,
            "user_question": self.discussion_context.user_question,
            "problem_type": self.discussion_context.problem_type,
            "current_task": self.discussion_context.current_task,
            "previous_speaker": self.discussion_context.previous_speaker,
            "key_conclusions": self.discussion_context.key_conclusions,
            "identified_risks": self.discussion_context.identified_risks,
            "data_sources": self.discussion_context.data_sources,
            "action_items": self.discussion_context.action_items
        }

# 全局状态管理器实例
conversation_state_manager = ConversationStateManager()