import json
import time
from datetime import datetime
from typing import List, Dict, Optional
from database import DatabaseManager
from agent_manager import AgentManager, get_conversation_order, get_next_speaker
from glm_client import GLMClient
from config import Config

class ConversationManager:
    """对话管理器 - 基础版本"""

    def __init__(self):
        """初始化对话管理器"""
        self.db = DatabaseManager()
        self.agent_manager = AgentManager()
        self.glm_client = GLMClient()
        self.current_conversation_id: Optional[int] = None
        self.conversation_history: List[Dict] = []

    def start_new_conversation(self, user_question: str) -> int:
        """开始新的对话"""
        # 创建对话记录
        title = self._generate_conversation_title(user_question)
        self.current_conversation_id = self.db.create_conversation(title, user_question)

        # 添加用户问题到对话历史
        self.conversation_history = [{
            'role': 'user',
            'agent_name': '用户',
            'content': user_question,
            'timestamp': datetime.now().isoformat()
        }]

        # 保存用户消息到数据库
        self.db.add_message(
            self.current_conversation_id,
            'user',
            '用户',
            user_question,
            1
        )

        return self.current_conversation_id

    def conduct_discussion(self, user_question: str, stream_callback=None) -> List[Dict]:
        """进行咨询讨论"""
        if not self.current_conversation_id:
            self.start_new_conversation(user_question)

        results = []
        conversation_order = get_conversation_order()

        for agent_name in conversation_order:
            # 获取agent配置
            agent_config = self.agent_manager.get_agent_config(agent_name)
            if not agent_config:
                continue

            # 构建对话上下文
            context = self._build_context(agent_name)

            # 调用GLM API生成回复
            try:
                response = self.glm_client.chat_with_system_prompt(
                    agent_config['system_prompt'],
                    context
                )

                # 添加到对话历史
                message_data = {
                    'role': 'assistant',
                    'agent_name': agent_config['display_name'],
                    'content': response,
                    'timestamp': datetime.now().isoformat()
                }
                self.conversation_history.append(message_data)

                # 保存到数据库
                self.db.add_message(
                    self.current_conversation_id,
                    'assistant',
                    agent_config['display_name'],
                    response,
                    len(conversation_order) - conversation_order.index(agent_name)
                )

                results.append(message_data)

                # 流式输出
                if stream_callback:
                    stream_callback(f"\n**{agent_config['display_name']}**:\n")
                    stream_callback(f"{response}\n")

            except Exception as e:
                error_message = f"{agent_name}回复失败: {str(e)}"
                if stream_callback:
                    stream_callback(f"\n❌ {error_message}\n")
                continue

        # 生成结论
        conclusion = self._generate_basic_conclusion(self.conversation_history, user_question)
        if conclusion:
            conclusion_data = {
                'role': 'system',
                'agent_name': '系统',
                'content': conclusion,
                'timestamp': datetime.now().isoformat()
            }
            results.append(conclusion_data)
            self.db.save_conclusion(self.current_conversation_id, conclusion)

        # 更新对话状态
        self.db.update_conversation_status(self.current_conversation_id, 'completed')

        return results

    def _build_context(self, current_agent: str) -> str:
        """构建对话上下文"""
        context_parts = []

        # 添加用户问题
        user_question = self.conversation_history[0]['content']
        context_parts.append(f"用户问题：{user_question}")

        # 添加之前的对话
        context_parts.append("\n之前的对话记录：")
        for message in self.conversation_history[1:]:
            agent_name = message['agent_name']
            content = message['content']
            context_parts.append(f"{agent_name}：{content}")

        # 添加当前agent的指示
        context_parts.append(f"\n现在是{current_agent}发表观点：")

        return "\n".join(context_parts)

    def _generate_basic_conclusion(self, context: List[Dict], user_question: str) -> str:
        """生成基础结论"""
        conclusion_prompt = f"""基于以上对话分析，请为用户问题"{user_question}"提供一个综合结论。

要求：
1. 总结关键观点和洞察
2. 提供明确的建议
3. 指出潜在的风险或注意事项
4. 总字数控制在300字以内

对话内容：
{chr(10).join([f"- {msg['agent_name']}: {msg['content'][:100]}..." for msg in context if msg['role'] == 'assistant'])}
"""

        try:
            conclusion = self.glm_client.chat_with_system_prompt(
                "你是专业的管理咨询顾问，擅长整合分析结论和提供精准的行动建议。",
                conclusion_prompt,
                temperature=0.3
            )
            return conclusion
        except Exception as e:
            print(f"生成结论失败: {e}")
            return "基于以上分析，我们提供了相关的建议和见解。"

    def _generate_conversation_title(self, user_question: str) -> str:
        """生成对话标题"""
        # 简单的标题生成逻辑
        if len(user_question) > 50:
            return user_question[:47] + "..."
        return user_question

    def get_conversation_history(self, conversation_id: int) -> List[Dict]:
        """获取对话历史"""
        return self.db.get_conversation_messages(conversation_id)

    def continue_conversation(self, conversation_id: int, follow_up_question: str,
                             stream_callback=None) -> List[Dict]:
        """继续对话"""
        self.current_conversation_id = conversation_id
        self.conversation_history = self.get_conversation_history(conversation_id)

        # 添加新问题
        new_message = {
            'role': 'user',
            'agent_name': '用户',
            'content': follow_up_question,
            'timestamp': datetime.now().isoformat()
        }
        self.conversation_history.append(new_message)

        # 保存到数据库
        self.db.add_message(
            conversation_id,
            'user',
            '用户',
            follow_up_question,
            1
        )

        # 生成继续分析的结论
        conclusion = self._generate_continuation_conclusion(
            self.conversation_history[:-1],  # 排除刚添加的用户问题
            follow_up_question,
            [msg for msg in self.conversation_history if msg['role'] == 'system']
        )

        if conclusion:
            conclusion_data = {
                'role': 'system',
                'agent_name': '系统',
                'content': conclusion,
                'timestamp': datetime.now().isoformat()
            }
            self.conversation_history.append(conclusion_data)
            self.db.save_conclusion(conversation_id, conclusion)

            if stream_callback:
                stream_callback(f"\n**追加分析**：\n{conclusion}\n")

            return [conclusion_data]

        return []

    def _generate_continuation_conclusion(self, context: List[Dict], follow_up_question: str,
                                        previous_messages: List[Dict]) -> str:
        """生成继续对话的结论"""
        conclusion_prompt = f"""基于原有分析和追加讨论，请为用户的追加问题"{follow_up_question[:100]}..."提供一个综合的补充结论。

要求：
1. 总结追加分析的关键发现
2. 调整和完善原有结论
3. 提供更精确的行动建议
4. 总字数控制在250字以内

原始分析摘要：
{chr(10).join([f"- {msg['content'][:80]}..." for msg in previous_messages if msg['role'] == 'assistant'][-2:])}

追加分析摘要：
{chr(10).join([f"- {msg['content'][:80]}..." for msg in context if msg['role'] == 'assistant'])}
"""

        try:
            conclusion = self.glm_client.chat_with_system_prompt(
                "你是专业的管理咨询顾问，擅长整合分析结论和提供精准的行动建议。",
                conclusion_prompt,
                temperature=0.3
            )
            return conclusion
        except Exception as e:
            print(f"生成追加结论失败: {e}")
            return "基于追加分析，我们建议在原有方案基础上，针对新发现的问题点进行相应的调整和完善。"