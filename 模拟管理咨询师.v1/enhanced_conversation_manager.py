import json
import time
from datetime import datetime
from typing import List, Dict, Optional
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import io
import base64
import re
from database import DatabaseManager
from agent_manager import AgentManager, get_conversation_order, get_next_speaker
from glm_client import GLMClient
from config import Config

class EnhancedConversationManager:
    """增强版对话管理器 - 支持持续思考和可视化"""

    def __init__(self):
        """初始化增强版对话管理器"""
        self.db = DatabaseManager()
        self.agent_manager = AgentManager()
        self.glm_client = GLMClient()
        self.current_conversation_id: Optional[int] = None
        self.conversation_history: List[Dict] = []
        self.discussion_state = "S1_STANCE"  # 当前讨论状态
        self.max_rounds = 5  # 最大讨论轮次
        self.current_round = 0

    def start_new_conversation(self, user_question: str) -> int:
        """开始新的对话"""
        # 创建对话记录
        title = self._generate_conversation_title(user_question)
        self.current_conversation_id = self.db.create_conversation(title, user_question)

        # 重置状态
        self.conversation_history = []
        self.discussion_state = "S1_STANCE"
        self.current_round = 0

        # 添加用户问题到对话历史
        self.conversation_history.append({
            'role': 'user',
            'agent_name': '用户',
            'content': user_question,
            'timestamp': datetime.now().isoformat()
        })

        # 保存用户消息到数据库
        self.db.add_message(
            self.current_conversation_id,
            'user',
            '用户',
            user_question,
            1
        )

        return self.current_conversation_id

    def conduct_enhanced_discussion(self, user_question: str, stream_callback=None) -> List[Dict]:
        """进行增强版咨询讨论 - 支持持续思考和多轮对话"""
        if not self.current_conversation_id:
            self.start_new_conversation(user_question)

        results = []

        # 执行多轮讨论直到达成共识或达到最大轮次
        while self.current_round < self.max_rounds and self.discussion_state != "S5_COMPLETE":
            round_results = self._conduct_discussion_round(stream_callback)
            results.extend(round_results)

            # 检查是否需要继续讨论
            if self._should_continue_discussion():
                self.current_round += 1
                time.sleep(1)  # 短暂暂停
            else:
                break

        # 生成最终结论
        conclusion = self._generate_enhanced_conclusion()
        if conclusion:
            conclusion_data = {
                'role': 'system',
                'agent_name': '系统',
                'content': conclusion,
                'timestamp': datetime.now().isoformat(),
                'visualizations': self._generate_visualizations()
            }
            results.append(conclusion_data)
            self.db.save_conclusion(self.current_conversation_id, conclusion)

        # 更新对话状态
        self.db.update_conversation_status(self.current_conversation_id, 'completed')

        return results

    def _conduct_discussion_round(self, stream_callback=None) -> List[Dict]:
        """执行一轮讨论"""
        round_results = []
        conversation_order = get_conversation_order()

        if stream_callback:
            stream_callback(f"\n## 🔥 第{self.current_round + 1}轮讨论 - {self._get_state_description()}\n")

        for agent_name in conversation_order:
            # 获取agent配置
            agent_config = self.agent_manager.get_agent_config(agent_name)
            if not agent_config:
                continue

            # 构建增强版对话上下文
            context = self._build_enhanced_context(agent_name)

            # 调用GLM API生成回复
            try:
                response = self.glm_client.chat_with_system_prompt(
                    self._build_enhanced_system_prompt(agent_config),
                    context
                )

                # 检测并生成可视化
                viz_content = self._extract_and_generate_visualization(response, agent_config['display_name'])

                # 添加到对话历史
                message_data = {
                    'role': 'assistant',
                    'agent_name': agent_config['display_name'],
                    'content': response,
                    'timestamp': datetime.now().isoformat(),
                    'round': self.current_round + 1,
                    'state': self.discussion_state,
                    'visualizations': viz_content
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

                round_results.append(message_data)

                # 流式输出
                if stream_callback:
                    stream_callback(f"\n### **{agent_config['display_name']}** ({self._get_agent_role_description(agent_name)}):\n")
                    stream_callback(f"{response}\n")

                    # 如果有可视化内容，显示占位符
                    if viz_content:
                        stream_callback(f"\n📊 *{agent_config['display_name']} 生成了数据可视化*\n")

            except Exception as e:
                error_message = f"{agent_name}回复失败: {str(e)}"
                if stream_callback:
                    stream_callback(f"\n❌ {error_message}\n")
                continue

        # 更新讨论状态
        self._update_discussion_state()

        return round_results

    def _build_enhanced_context(self, current_agent: str) -> str:
        """构建增强版对话上下文"""
        context_parts = []

        # 添加用户问题
        user_question = self.conversation_history[0]['content']
        context_parts.append(f"用户问题：{user_question}")

        # 添加讨论状态和当前轮次
        context_parts.append(f"\n当前讨论状态：{self._get_state_description()}")
        context_parts.append(f"当前轮次：第{self.current_round + 1}轮")

        # 添加之前的对话
        context_parts.append("\n之前的对话记录：")
        for i, message in enumerate(self.conversation_history[1:], 1):
            if message['role'] == 'assistant':
                agent_name = message['agent_name']
                content = message['content']
                round_info = message.get('round', 1)
                state_info = message.get('state', 'S1_STANCE')
                context_parts.append(f"[轮次{round_info}-{state_info}] {agent_name}：{content}")

        # 添加当前agent的具体任务指示
        task_instruction = self._get_task_instruction(current_agent)
        context_parts.append(f"\n当前任务指示：{task_instruction}")

        return "\n".join(context_parts)

    def _build_enhanced_system_prompt(self, agent_config: Dict) -> str:
        """构建增强版系统提示词"""
        base_prompt = agent_config['system_prompt']

        enhanced_prompt = f"""{base_prompt}

**重要指示：**
1. 你正在进行第{self.current_round + 1}轮讨论，当前状态是{self._get_state_description()}
2. 请认真倾听前面同事的观点，在此基础上提出你的见解
3. 如果有数据、数字或分析，请用表格、列表或结构化方式呈现
4. 关键数据请制作可视化图表（用描述方式，如"建议制作柱状图显示..."）
5. 每次发言都要推动讨论向前发展，不要重复已经说过的内容
6. 如果发现数据矛盾或逻辑问题，请直接指出
7. 发言长度控制在200-400字之间，确保内容精炼且有价值

**当前你的角色职责：**
{self._get_current_role_responsibility(agent_config['role_id'])}
"""
        return enhanced_prompt

    def _get_state_description(self) -> str:
        """获取当前状态描述"""
        state_descriptions = {
            "S1_STANCE": "🎯 界定问题 - 明确问题边界和成功标准",
            "S2_SPLIT": "🔧 拆解分析 - MECE分解问题并排序优先级",
            "S3_SOURCE": "📊 数据收集 - 收集数据并评估置信度",
            "S4_SOLUTION": "💡 立论方案 - 提出假设并验证方案",
            "S5_COMPLETE": "✅ 形成结论 - 总结观点并制定行动计划"
        }
        return state_descriptions.get(self.discussion_state, "讨论中")

    def _get_task_instruction(self, agent_name: str) -> str:
        """获取当前agent的任务指示"""
        role_id = self._get_role_id_by_name(agent_name)
        state = self.discussion_state

        instructions = {
            "S1_STANCE": {
                "manager": "请明确问题边界，定义成功标准，设定时间框架",
                "senior_consultant": "请用MECE方法拆解问题，初步识别关键要素",
                "consultant": "请识别潜在风险和数据需求，提出初步假设"
            },
            "S2_SPLIT": {
                "manager": "请审核问题树，确保MECE，确定分析优先级",
                "senior_consultant": "请详细拆解问题，制作二级问题树和优先级矩阵",
                "consultant": "请识别数据缺口，提出收集方案，评估可行性"
            },
            "S3_SOURCE": {
                "manager": "请审核数据收集计划，确保数据质量和时间安排",
                "senior_consultant": "请分析现有数据，识别关键洞察，指出数据不足",
                "consultant": "请收集和分析数据，制作数据表格，评估置信度"
            },
            "S4_SOLUTION": {
                "manager": "请评估方案可行性，制定实施计划，分配责任",
                "senior_consultant": "请基于数据提出解决方案，制作假设验证表",
                "consultant": "请量化方案效果，识别实施风险，提供数据支持"
            }
        }

        return instructions.get(state, {}).get(role_id, "请基于当前讨论内容，提出你的专业观点和建议")

    def _get_role_id_by_name(self, agent_name: str) -> str:
        """根据agent名称获取role_id"""
        name_to_role = {
            "Manager": "manager",
            "Senior Consultant": "senior_consultant",
            "Consultant": "consultant"
        }
        return name_to_role.get(agent_name, "consultant")

    def _get_agent_role_description(self, agent_name: str) -> str:
        """获取agent角色描述"""
        role_descriptions = {
            "Manager": "项目经理",
            "Senior Consultant": "高级咨询师",
            "Consultant": "咨询师"
        }
        return role_descriptions.get(agent_name, "咨询师")

    def _get_current_role_responsibility(self, role_id: str) -> str:
        """获取当前角色职责描述"""
        responsibilities = {
            "manager": "负责项目整体规划、团队协调、方案决策和风险控制",
            "senior_consultant": "负责问题分析、框架设计、数据解读和方案制定",
            "consultant": "负责数据收集、分析执行、风险识别和支持工作"
        }
        return responsibilities.get(role_id, "负责专业分析工作")

    def _update_discussion_state(self):
        """更新讨论状态"""
        state_flow = ["S1_STANCE", "S2_SPLIT", "S3_SOURCE", "S4_SOLUTION", "S5_COMPLETE"]

        # 简单的状态推进逻辑，可以根据实际讨论内容优化
        current_index = state_flow.index(self.discussion_state) if self.discussion_state in state_flow else 0

        # 根据轮次和讨论内容决定是否推进状态
        if self.current_round >= 1 and current_index < len(state_flow) - 1:
            self.discussion_state = state_flow[current_index + 1]

    def _should_continue_discussion(self) -> bool:
        """判断是否应该继续讨论"""
        # 如果达到最大轮次，停止讨论
        if self.current_round >= self.max_rounds - 1:
            return False

        # 如果已经完成所有状态，停止讨论
        if self.discussion_state == "S5_COMPLETE":
            return False

        # 检查最近几轮是否有新的有价值内容
        if len(self.conversation_history) >= 6:  # 至少两轮完整讨论
            recent_messages = self.conversation_history[-3:]  # 最近3个发言
            # 可以在这里添加更复杂的逻辑来判断讨论质量
            return True

        return True

    def _extract_and_generate_visualization(self, content: str, agent_name: str) -> List[Dict]:
        """从回复中提取数据并生成可视化"""
        visualizations = []

        # 查找数字数据和表格
        numbers = re.findall(r'\d+(?:\.\d+)?', content)

        if len(numbers) >= 3:  # 至少3个数字才考虑可视化
            # 尝试识别数据类型
            if any(keyword in content.lower() for keyword in ['%', 'percent', '比例', '占比']):
                viz_type = 'pie'
                title = f'{agent_name} - 数据比例分析'
            elif any(keyword in content.lower() for keyword in ['增长', 'growth', 'trend', '趋势']):
                viz_type = 'line'
                title = f'{agent_name} - 趋势分析'
            else:
                viz_type = 'bar'
                title = f'{agent_name} - 数据对比'

            # 生成可视化（实际项目中这里会创建真实图表）
            viz_data = {
                'type': viz_type,
                'title': title,
                'data': numbers[:10],  # 最多10个数据点
                'description': f'基于{agent_name}的分析数据生成的{viz_type}图'
            }
            visualizations.append(viz_data)

        return visualizations

    def _generate_visualizations(self) -> List[Dict]:
        """生成最终综合可视化"""
        visualizations = []

        # 收集所有数字数据
        all_numbers = []
        for message in self.conversation_history:
            if message['role'] == 'assistant':
                numbers = re.findall(r'\d+(?:\.\d+)?', message['content'])
                all_numbers.extend([float(n) for n in numbers])

        if len(all_numbers) >= 5:
            visualizations.append({
                'type': 'summary_dashboard',
                'title': '项目分析综合仪表板',
                'data_points': len(all_numbers),
                'insights_count': len([m for m in self.conversation_history if m['role'] == 'assistant']),
                'discussion_rounds': self.current_round + 1
            })

        return visualizations

    def _generate_enhanced_conclusion(self) -> str:
        """生成增强版结论"""
        if not self.conversation_history:
            return ""

        # 收集所有关键观点
        manager_insights = []
        consultant_insights = []
        data_points = []

        for message in self.conversation_history:
            if message['role'] == 'assistant':
                content = message['content']
                agent_name = message['agent_name']

                # 提取关键数字
                numbers = re.findall(r'\d+(?:\.\d+)?', content)
                data_points.extend(numbers[:5])  # 每个发言最多5个数字

                # 分类收集观点
                if 'Manager' in agent_name:
                    manager_insights.append(self._extract_key_insight(content))
                elif 'Consultant' in agent_name:
                    consultant_insights.append(self._extract_key_insight(content))

        # 构建结论
        conclusion_parts = [
            "## 📋 项目分析结论",
            "",
            "### 🔍 核心发现",
            f"• 经过{self.current_round + 1}轮深度讨论，团队形成了以下核心观点：",
            ""
        ]

        # 添加项目经理观点
        if manager_insights:
            conclusion_parts.append("#### 📊 战略层面（项目经理）")
            for insight in manager_insights[:3]:
                conclusion_parts.append(f"• {insight}")
            conclusion_parts.append("")

        # 添加咨询师观点
        if consultant_insights:
            conclusion_parts.append("#### 💡 执行层面（咨询师团队）")
            for insight in consultant_insights[:3]:
                conclusion_parts.append(f"• {insight}")
            conclusion_parts.append("")

        # 添加数据总结
        if data_points:
            conclusion_parts.append("#### 📈 关键数据指标")
            conclusion_parts.append(f"• 分析涉及{len(set(data_points))}个关键数据点")
            conclusion_parts.extend([f"• 重点数据：{data}" for data in data_points[:5]])
            conclusion_parts.append("")

        # 添加行动建议
        conclusion_parts.extend([
            "### 🚀 行动建议",
            "1. **短期行动**（1-4周）：基于分析结果制定详细实施计划",
            "2. **中期目标**（1-3月）：建立监控机制，定期评估进展",
            "3. **长期规划**（3-12月）：根据实施效果调整策略方向",
            "",
            "### ⚠️ 风险提示",
            "• 数据时效性：建议定期更新关键指标数据",
            "• 执行复杂度：需要充分准备相关资源和能力",
            "• 外部变化：密切关注市场环境和竞争态势变化",
            "",
            "---",
            "*本分析基于AI咨询团队的专业讨论，建议结合实际情况做出最终决策*"
        ])

        return "\n".join(conclusion_parts)

    def _extract_key_insight(self, content: str) -> str:
        """从内容中提取关键观点"""
        # 简单的关键观点提取逻辑
        sentences = content.split('。')
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

        # 优先选择包含关键词的句子
        keywords = ['建议', '认为', '关键', '重要', '核心', '主要', '应该', '需要']
        for sentence in sentences:
            if any(keyword in sentence for keyword in keywords):
                return sentence[:100] + ("..." if len(sentence) > 100 else "")

        # 如果没有找到关键词句，返回第一句
        return sentences[0][:100] + ("..." if len(sentences[0]) > 100 else "")

    def _generate_conversation_title(self, user_question: str) -> str:
        """生成对话标题"""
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

        # 进行一轮快速讨论
        results = self._conduct_discussion_round(stream_callback)

        return results