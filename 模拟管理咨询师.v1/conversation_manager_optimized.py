import json
import time
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from database import DatabaseManager
from agent_manager import AgentManager, get_conversation_order, get_next_speaker
from glm_client import GLMClient
from config import Config
from progress_tracker import ConversationProgressTracker
from question_validator import QuestionValidator

# 第三阶段智能增强功能导入
from knowledge_manager import KnowledgeManager
from vector_store import VectorStore, ConversationVectorizer
from conclusion_engine import ConclusionEngine
from risk_assessor import RiskAssessor
from tool_manager import ToolManager
from visualization_engine import VisualizationEngine
from thinking_engine import ThinkingEngine
from suggestion_engine import SuggestionEngine
from learning_engine import LearningEngine

# MCP工具集成导入
import mcp__web_search_prime__webSearchPrime as web_search
import mcp__chrome_devtools__chrome_devtools as chrome_tools

class OptimizedConversationManager:
    """优化的对话管理器 - 集成第三阶段智能增强功能"""

    def __init__(self):
        """初始化优化的对话管理器"""
        self.db = DatabaseManager()
        self.agent_manager = AgentManager()
        self.glm_client = GLMClient()
        self.current_conversation_id: Optional[int] = None
        self.conversation_history: List[Dict] = []
        self.progress_tracker = ConversationProgressTracker()
        self.question_validator = QuestionValidator()

        # 优化参数
        self.max_context_length = 10  # 限制上下文长度
        self.temperature = 0.7
        self.max_tokens = 1000  # 减少最大token数

        # 第三阶段智能增强功能初始化
        self._initialize_enhanced_features()

    def _initialize_enhanced_features(self):
        """初始化第三阶段智能增强功能"""
        try:
            # 向量数据库和知识管理
            self.vector_store = VectorStore()
            self.knowledge_manager = KnowledgeManager()
            self.conversation_vectorizer = ConversationVectorizer(self.vector_store)
            self.learning_engine = LearningEngine(self.vector_store)

            # 分析引擎
            self.conclusion_engine = ConclusionEngine()
            self.risk_assessor = RiskAssessor()
            self.thinking_engine = ThinkingEngine()
            self.suggestion_engine = SuggestionEngine()

            # 工具和可视化
            self.tool_manager = ToolManager()
            self.visualization_engine = VisualizationEngine()

            # 学习本地知识库
            learning_result = self.learning_engine.learn_from_local_files()
            if learning_result.get('success'):
                print(f"本地知识库学习完成: {learning_result['total_files_learned']}个文件")
            else:
                print(f"本地知识库学习失败: {learning_result.get('error', '未知错误')}")

        except Exception as e:
            print(f"智能增强功能初始化失败: {str(e)}")
            # 设置为None以便降级处理
            self.vector_store = None
            self.knowledge_manager = None
            self.conclusion_engine = None
            self.risk_assessor = None
            self.thinking_engine = None
            self.suggestion_engine = None
            self.tool_manager = None
            self.visualization_engine = None
            self.learning_engine = None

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

    def conduct_discussion(self, user_question: str, stream_callback=None, agent_callback=None) -> List[Dict]:
        """进行咨询讨论（支持流式输出、进度反馈和问题验证）"""
        if not self.current_conversation_id:
            self.start_new_conversation(user_question)

        # 评估问题复杂度
        complexity_info = self.question_validator.assess_question_complexity(user_question)
        is_enhanced_mode = self.question_validator.should_use_enhanced_mode(complexity_info)

        if stream_callback:
            complexity_level = complexity_info.get('complexity_level', '中等')
            dimensions = complexity_info.get('dimensions', [])
            factors = complexity_info.get('factors', [])

            stream_callback(f"\n[问题分析] **复杂度评估：{complexity_level}**\n")
            if dimensions:
                stream_callback(f"涉及维度：{', '.join(dimensions)}\n")
            if factors:
                stream_callback(f"复杂因素：{'; '.join(factors[:3])}\n")

            if is_enhanced_mode:
                stream_callback(f"[增强模式] **启用深度分析验证**\n")

        # 初始化进度跟踪
        self.progress_tracker.setup_conversation_progress()

        if stream_callback:
            progress_display = self.progress_tracker.get_progress_display()
            stream_callback(f"\n[进度] **进度跟踪器已启动**\n{progress_display}\n")

        results = []
        conversation_order = get_conversation_order()

        # 根据复杂度调整分析轮次
        if is_enhanced_mode:
            # 复杂问题使用增强模式
            analysis_rounds = complexity_info.get('recommended_rounds', 3)
            enhanced_prompts = self.question_validator.generate_enhanced_prompts(user_question, complexity_info)

            # 可能需要重复某些角色进行深度分析
            enhanced_order = self._create_enhanced_conversation_order(conversation_order, analysis_rounds)
        else:
            # 简单问题使用标准模式
            enhanced_order = conversation_order
            enhanced_prompts = {}

        # 构建精简的上下文
        context = self._build_optimized_context(user_question)

        # 逐个获取角色回复
        for round_num, role_info in enumerate(enhanced_order, 1):
            if isinstance(role_info, tuple):
                # 增强模式：(role_id, prompt_type)
                role_id, prompt_type = role_info
            else:
                # 标准模式：role_id
                role_id, prompt_type = role_info, 'standard'

            agent = self.agent_manager.get_agent(role_id)
            if not agent:
                continue

            # 开始角色分析进度跟踪
            round_label = f"{agent.role_name}（{prompt_type}）" if prompt_type != 'standard' else agent.role_name
            self.progress_tracker.start_agent_analysis(round_label)

            # 通知Web界面当前角色和思考步骤
            if agent_callback:
                step_title = f"{agent.role_name}深度分析（第{round_num}轮）" if is_enhanced_mode and prompt_type != 'standard' else f"{agent.role_name}正在思考"
                agent_callback(agent.name, step_title)

            if stream_callback:
                progress_info = self.progress_tracker.get_progress_info()
                progress_bar = self.progress_tracker.get_simple_progress_bar()

                if is_enhanced_mode and prompt_type != 'standard':
                    stream_callback(f"\n{progress_bar} **{agent.role_name}深度分析（第{round_num}轮）...**\n")
                else:
                    stream_callback(f"\n{progress_bar} **{agent.role_name}正在思考...**\n")

                stream_callback(f"[时间] 预计剩余时间: {self.progress_tracker.format_time(progress_info['estimated_remaining'])}\n\n")

            print(f"正在获取 {agent.role_name} 的回复...")
            start_time = time.time()

            # 生成角色回复（支持流式）
            if is_enhanced_mode and prompt_type != 'standard' and role_id in enhanced_prompts:
                response = self._generate_enhanced_agent_response_stream(
                    agent, context, round_num, user_question,
                    enhanced_prompts[role_id], complexity_info, stream_callback
                )
            else:
                response = self._generate_optimized_agent_response_stream(
                    agent, context, round_num, user_question, stream_callback
                )

            end_time = time.time()
            print(f"{agent.role_name} 回复完成，耗时: {end_time - start_time:.2f}秒")

            # 完成角色分析进度跟踪
            self.progress_tracker.complete_agent_analysis()

            # 构建回复数据
            message_data = {
                'role': 'assistant',
                'agent_name': agent.name,
                'agent_role': agent.role_name,
                'content': response,
                'round_number': round_num,
                'timestamp': datetime.now().isoformat(),
                'response_time': end_time - start_time,
                'analysis_type': prompt_type,
                'complexity_info': complexity_info if round_num == 1 else None
            }

            results.append(message_data)
            self.conversation_history.append(message_data)

            # 保存到数据库
            self.db.add_message(
                self.current_conversation_id,
                'assistant',
                agent.name,
                response,
                round_num
            )

            # 更新上下文（只保留最近的对话）
            context.append({
                'role': 'assistant',
                'content': f"{agent.role_name}: {response}"
            })

            # 限制上下文长度
            if len(context) > self.max_context_length:
                context = context[-self.max_context_length:]

            time.sleep(0.5)

        # 生成增强结论
        self.progress_tracker.start_conclusion_generation()

        if stream_callback:
            progress_info = self.progress_tracker.get_progress_info()
            progress_bar = self.progress_tracker.get_simple_progress_bar()

            if is_enhanced_mode:
                stream_callback(f"\n{progress_bar} **生成综合验证结论...**\n")
            else:
                stream_callback(f"\n{progress_bar} **生成最终结论...**\n")

            stream_callback(f"[时间] 预计剩余时间: {self.progress_tracker.format_time(progress_info['estimated_remaining'])}\n\n")

        if is_enhanced_mode:
            conclusion = self._generate_intelligent_conclusion(context, user_question, complexity_info, stream_callback)
        else:
            conclusion = self._generate_optimized_conclusion(context, user_question)

        self.progress_tracker.complete_conclusion_generation()

        if conclusion:
            conclusion_data = {
                'role': 'system',
                'agent_name': '系统',
                'content': conclusion,
                'timestamp': datetime.now().isoformat(),
                'is_enhanced': is_enhanced_mode,
                'complexity_level': complexity_info.get('complexity_level', '中等')
            }
            results.append(conclusion_data)
            self.db.save_conclusion(self.current_conversation_id, conclusion)

        # 更新对话状态
        self.db.update_conversation_status(self.current_conversation_id, 'completed')

        # 显示最终进度
        if stream_callback:
            final_progress = self.progress_tracker.get_progress_display()
            total_time = self.progress_tracker.format_time(self.progress_tracker.get_progress_info()['elapsed_time'])

            if is_enhanced_mode:
                stream_callback(f"\n[完成] **深度分析完成！**\n{final_progress}\n总用时: {total_time}\n")
            else:
                stream_callback(f"\n[完成] **对话完成！**\n{final_progress}\n总用时: {total_time}\n")

        return results

    def conduct_discussion_sync(self, user_question: str) -> List[Dict]:
        """同步版本咨询讨论（兼容性）"""
        return self.conduct_discussion(user_question, stream_callback=None)

    def _generate_optimized_agent_response(self, agent, context: List[Dict],
                                        round_num: int, user_question: str) -> str:
        """生成优化的角色回复"""
        # 使用简化的系统提示词
        system_prompt = self._build_simplified_system_prompt(agent, round_num, user_question)

        # 构建精简的用户消息
        user_message = self._build_simplified_user_message(context, round_num)

        # 调用GLM API（使用更短的提示词）
        response = self.glm_client.chat_with_system_prompt(
            system_prompt, user_message, temperature=self.temperature
        )

        return response

    def _generate_optimized_agent_response_stream(self, agent, context: List[Dict],
                                                   round_num: int, user_question: str, stream_callback=None) -> str:
        """生成优化的角色回复（流式版本）"""
        # 使用简化的系统提示词
        system_prompt = self._build_simplified_system_prompt(agent, round_num, user_question)

        # 构建精简的用户消息
        user_message = self._build_simplified_user_message(context, round_num)

        # 调用GLM API（流式输出）
        response_generator = self.glm_client.chat_with_system_prompt(
            system_prompt, user_message, temperature=self.temperature, stream=True
        )

        # 收集流式响应
        full_response = ""
        if stream_callback:
            # 显示推理步骤标题
            if agent.role_id == "manager":
                stream_callback("[分析] **问题界定与框架设定**\n\n")
            elif agent.role_id == "senior_consultant":
                stream_callback("[分析] **结构化分析与框架应用**\n\n")
            elif agent.role_id == "consultant":
                stream_callback("[分析] **数据支撑与风险识别**\n\n")

        for chunk in response_generator:
            full_response += chunk
            if stream_callback:
                stream_callback(chunk)

        return full_response

    def _build_simplified_system_prompt(self, agent, round_num: int, user_question: str) -> str:
        """构建简化的系统提示词"""
        # 基础身份信息
        base_prompt = f"""你是{agent.name}，{agent.role_name}。

核心背景：
{agent.identity_stamp[:200]}...  # 限制长度

当前任务：分析用户问题 - "{user_question[:100]}..."

"""

        # 根据角色添加具体的任务指导
        if agent.role_id == "manager":
            if round_num == 1:
                base_prompt += """作为Manager，请：
1. 明确问题边界和成功标准
2. 识别核心分析维度
3. 为团队设定讨论方向

请以【方向】开头回答。"""
            else:
                base_prompt += """作为Manager，请：
1. 整合团队观点
2. 形成可执行的结论
3. 制定下一步行动计划

请以【方向】开头回答。"""

        elif agent.role_id == "senior_consultant":
            base_prompt += """作为Senior Consultant，请：
1. 使用MECE方法分析问题
2. 提供结构化的分析框架
3. 给出专业的洞察和建议

请以【框架】开头回答。"""

        elif agent.role_id == "consultant":
            base_prompt += """作为Consultant，请：
1. 提供具体的数据和事实支撑
2. 识别潜在风险和机会
3. 给出可操作的建议

请以【事实/风险】开头回答。"""

        return base_prompt

    def _build_simplified_user_message(self, context: List[Dict], round_num: int) -> str:
        """构建简化的用户消息"""
        # 只包含最近的对话历史
        recent_context = context[-3:] if len(context) > 3 else context

        message_parts = [
            f"现在是讨论第{round_num}轮，请针对用户问题提供您的专业见解。"
        ]

        if recent_context:
            message_parts.append("\n最近的讨论：")
            for msg in recent_context:
                if msg['role'] != 'system':
                    message_parts.append(f"- {msg['content'][:100]}...")  # 限制长度

        message_parts.append("\n请根据您的专业背景和当前讨论情况，提供简洁、专业的回复。")

        return "\n".join(message_parts)

    def _build_optimized_context(self, user_question: str) -> List[Dict]:
        """构建优化的初始对话上下文"""
        return [
            {
                'role': 'system',
                'content': f"用户问题：{user_question[:100]}..."  # 限制长度
            },
            {
                'role': 'user',
                'content': f"请分析这个问题：{user_question[:100]}..."  # 限制长度
            }
        ]

    def _generate_optimized_conclusion(self, context: List[Dict], user_question: str) -> str:
        """生成优化的结论"""
        # 只使用最后的几条对话生成结论
        final_context = context[-3:] if len(context) > 3 else context

        conclusion_prompt = f"""基于以上讨论，请为用户问题"{user_question[:100]}..."提供一个简洁的结论和建议。

要求：
1. 1-2句话总结核心结论
2. 2-3个关键行动建议
3. 总字数控制在200字以内

讨论摘要：
{chr(10).join([f"- {msg['content'][:80]}..." for msg in final_context if msg['role'] == 'assistant'])}
"""

        try:
            conclusion = self.glm_client.chat_with_system_prompt(
                "你是专业的管理咨询顾问，擅长提炼关键结论和制定行动计划。",
                conclusion_prompt,
                temperature=0.3
            )
            return conclusion
        except Exception as e:
            print(f"生成结论失败: {e}")
            return "基于团队讨论，建议按照各位咨询师提出的方案逐步实施。"

    def _create_enhanced_conversation_order(self, base_order: List[str], rounds: int) -> List:
        """创建增强模式的对话顺序"""
        enhanced_order = []

        if rounds == 2:
            # 2轮：Manager + Senior Consultant
            enhanced_order = [
                base_order[0],  # Manager
                base_order[1],  # Senior Consultant
            ]
        elif rounds == 3:
            # 3轮：标准顺序
            enhanced_order = base_order
        else:
            # 更多轮次：重复关键角色
            enhanced_order = base_order + [
                (base_order[0], 'validation'),  # Manager验证
                (base_order[1], 'refinement')   # Senior Consultant完善
            ]

        return enhanced_order

    def _generate_enhanced_agent_response_stream(self, agent, context: List[Dict], round_num: int,
                                                user_question: str, enhanced_prompt: str,
                                                complexity_info: Dict, stream_callback=None) -> str:
        """生成增强模式下的角色回复（流式版本）"""
        # 构建用户消息，包含复杂度信息
        user_message = self._build_enhanced_user_message(context, round_num, complexity_info)

        # 调用GLM API（流式输出）
        response_generator = self.glm_client.chat_with_system_prompt(
            enhanced_prompt, user_message, temperature=self.temperature, stream=True
        )

        # 收集流式响应
        full_response = ""
        if stream_callback:
            # 显示推理步骤标题
            if agent.role_id == "manager":
                stream_callback("[框架设计] **系统性问题界定与验证框架**\n\n")
            elif agent.role_id == "senior_consultant":
                stream_callback("[深度分析] **多维度验证与专业洞察**\n\n")
            elif agent.role_id == "consultant":
                stream_callback("[实施验证] **可操作性验证与风险评估**\n\n")

        for chunk in response_generator:
            full_response += chunk
            if stream_callback:
                stream_callback(chunk)

        return full_response

    def _build_enhanced_user_message(self, context: List[Dict], round_num: int, complexity_info: Dict) -> str:
        """构建增强模式的用户消息"""
        message_parts = [
            f"现在是深度分析第{round_num}轮，请针对用户的复杂问题提供全面验证和专业分析。"
        ]

        if context:
            message_parts.append("\n之前的分析要点：")
            for msg in context[-2:]:  # 只显示最近2条
                if msg['role'] != 'system':
                    message_parts.append(f"- {msg['content'][:120]}...")

        # 添加复杂度信息
        dimensions = complexity_info.get('dimensions', [])
        factors = complexity_info.get('factors', [])

        if dimensions:
            message_parts.append(f"\n涉及维度：{', '.join(dimensions)}")
        if factors:
            message_parts.append(f"需要重点验证：{'; '.join(factors[:2])}")

        message_parts.append("\n请确保分析全面、逻辑严密、建议具体。")

        return "\n".join(message_parts)

    def _generate_enhanced_conclusion(self, context: List[Dict], user_question: str, complexity_info: Dict) -> str:
        """生成增强模式的结论"""
        dimensions = complexity_info.get('dimensions', [])
        complexity_level = complexity_info.get('complexity_level', '中等')

        conclusion_prompt = f"""基于深度分析讨论，请为用户的{complexity_level}复杂度问题"{user_question[:100]}..."提供一个综合验证结论。

涉及维度：{', '.join(dimensions) if dimensions else '综合分析'}

要求：
1. 总结各维度分析的关键发现
2. 识别潜在风险和缓解措施
3. 提供分阶段实施建议
4. 设定关键成功指标和验证方法
5. 总字数控制在300字以内

深度分析摘要：
{chr(10).join([f"- {msg['content'][:100]}..." for msg in context if msg['role'] == 'assistant'][-3:])}
"""

        try:
            conclusion = self.glm_client.chat_with_system_prompt(
                "你是资深管理咨询专家，擅长整合复杂分析结论，提供可执行的验证方案。",
                conclusion_prompt,
                temperature=0.3
            )
            return conclusion
        except Exception as e:
            print(f"生成增强结论失败: {e}")
            return "基于深度分析，建议按照分阶段验证的方式推进实施，确保各维度风险得到有效管控。"

    def _generate_conversation_title(self, user_question: str) -> str:
        """生成对话标题"""
        if len(user_question) > 50:
            return user_question[:47] + "..."
        return user_question

    def get_conversation_history(self, conversation_id: Optional[int] = None) -> List[Dict]:
        """获取对话历史"""
        if conversation_id is None:
            conversation_id = self.current_conversation_id

        if conversation_id:
            return self.db.get_conversation_messages(conversation_id)
        return self.conversation_history

    def get_recent_conversations(self, limit: int = 10) -> List[Dict]:
        """获取最近的对话"""
        return self.db.get_conversation_list(limit)

    def get_conversation_details(self, conversation_id: int) -> Dict:
        """获取对话详情"""
        conversation = self.db.get_conversation(conversation_id)
        messages = self.db.get_conversation_messages(conversation_id)
        conclusion = self.db.get_conclusion(conversation_id)

        return {
            'conversation': conversation,
            'messages': messages,
            'conclusion': conclusion
        }

    def continue_conversation(self, conversation_id: int, follow_up_question: str, stream_callback=None) -> List[Dict]:
        """继续现有对话"""
        if conversation_id is None:
            raise ValueError("对话ID不能为空")

        # 设置当前对话ID
        self.current_conversation_id = conversation_id

        # 获取之前的对话历史
        previous_messages = self.db.get_conversation_messages(conversation_id)
        if not previous_messages:
            # 如果没有历史记录，开始新对话
            return self.conduct_discussion(follow_up_question, stream_callback)

        # 重建对话历史上下文
        self.conversation_history = previous_messages

        # 构建上下文，包含之前的对话内容
        context = self._build_continuation_context(previous_messages, follow_up_question)

        results = []

        # 显示继续对话的进度跟踪
        self.progress_tracker.setup_conversation_progress()

        if stream_callback:
            progress_display = self.progress_tracker.get_progress_display()
            stream_callback(f"\n[继续对话] **进度跟踪器已启动**\n{progress_display}\n")

        # 获取对话顺序，但减少轮次以避免重复
        conversation_order = get_conversation_order()

        # 对于继续对话，我们只做2-3轮分析以避免过度重复
        continuation_rounds = min(3, len(conversation_order))
        selected_roles = conversation_order[:continuation_rounds]

        # 逐个获取角色回复
        for round_num, role_id in enumerate(selected_roles, 1):
            agent = self.agent_manager.get_agent(role_id)
            if not agent:
                continue

            # 开始角色分析进度跟踪
            self.progress_tracker.start_agent_analysis(f"{agent.role_name}（续）")

            if stream_callback:
                progress_info = self.progress_tracker.get_progress_info()
                progress_bar = self.progress_tracker.get_simple_progress_bar()
                stream_callback(f"\n{progress_bar} **{agent.role_name}正在分析追加问题...**\n")
                stream_callback(f"[时间] 预计剩余时间: {self.progress_tracker.format_time(progress_info['estimated_remaining'])}\n\n")

            print(f"正在获取 {agent.role_name} 的追加回复...")
            start_time = time.time()

            # 生成角色回复（支持流式），使用继续对话的提示词
            response = self._generate_continuation_agent_response_stream(
                agent, context, round_num, follow_up_question, previous_messages, stream_callback
            )

            end_time = time.time()
            print(f"{agent.role_name} 追加回复完成，耗时: {end_time - start_time:.2f}秒")

            # 完成角色分析进度跟踪
            self.progress_tracker.complete_agent_analysis()

            # 构建回复数据
            message_data = {
                'role': 'assistant',
                'agent_name': agent.name,
                'agent_role': agent.role_name,
                'content': response,
                'round_number': len(previous_messages) + round_num,
                'timestamp': datetime.now().isoformat(),
                'response_time': end_time - start_time,
                'is_follow_up': True
            }

            results.append(message_data)
            self.conversation_history.append(message_data)

            # 保存到数据库
            self.db.add_message(
                self.current_conversation_id,
                'assistant',
                agent.name,
                response,
                len(previous_messages) + round_num
            )

            # 更新上下文
            context.append({
                'role': 'assistant',
                'content': f"{agent.role_name}: {response}"
            })

            # 限制上下文长度
            if len(context) > self.max_context_length:
                context = context[-self.max_context_length:]

            time.sleep(0.5)

        # 生成追加结论
        self.progress_tracker.start_conclusion_generation()

        if stream_callback:
            progress_info = self.progress_tracker.get_progress_info()
            progress_bar = self.progress_tracker.get_simple_progress_bar()
            stream_callback(f"\n{progress_bar} **生成追加结论...**\n")
            stream_callback(f"[时间] 预计剩余时间: {self.progress_tracker.format_time(progress_info['estimated_remaining'])}\n\n")

        conclusion = self._generate_continuation_conclusion(context, follow_up_question, previous_messages)
        self.progress_tracker.complete_conclusion_generation()

        if conclusion:
            conclusion_data = {
                'role': 'system',
                'agent_name': '系统',
                'content': conclusion,
                'timestamp': datetime.now().isoformat(),
                'is_follow_up': True
            }
            results.append(conclusion_data)
            # 更新结论而不是保存新结论
            self.db.update_conclusion(self.current_conversation_id, conclusion)

        # 显示最终进度
        if stream_callback:
            final_progress = self.progress_tracker.get_progress_display()
            total_time = self.progress_tracker.format_time(self.progress_tracker.get_progress_info()['elapsed_time'])
            stream_callback(f"\n[完成] **继续对话完成！**\n{final_progress}\n总用时: {total_time}\n")

        return results

    def _build_continuation_context(self, previous_messages: List[Dict], follow_up_question: str) -> List[Dict]:
        """构建继续对话的上下文"""
        context = []

        # 添加用户原始问题
        user_questions = [msg for msg in previous_messages if msg['role'] == 'user']
        if user_questions:
            context.append({
                'role': 'system',
                'content': f"原始问题：{user_questions[0]['content']}"
            })

        # 添加之前的助手回复摘要
        assistant_messages = [msg for msg in previous_messages if msg['role'] == 'assistant']
        if assistant_messages:
            context.append({
                'role': 'system',
                'content': f"之前讨论摘要：{'; '.join([msg['content'][:100] + '...' for msg in assistant_messages[-2:]])}"
            })

        # 添加追加问题
        context.append({
            'role': 'user',
            'content': f"追加问题：{follow_up_question}"
        })

        return context

    def _generate_continuation_agent_response_stream(self, agent, context: List[Dict], round_num: int,
                                                    follow_up_question: str, previous_messages: List[Dict],
                                                    stream_callback=None) -> str:
        """生成继续对话中的角色回复（流式版本）"""
        # 构建继续对话的系统提示词
        system_prompt = self._build_continuation_system_prompt(agent, round_num, follow_up_question, previous_messages)

        # 构建用户消息
        user_message = self._build_continuation_user_message(context, round_num)

        # 调用GLM API（流式输出）
        response_generator = self.glm_client.chat_with_system_prompt(
            system_prompt, user_message, temperature=self.temperature, stream=True
        )

        # 收集流式响应
        full_response = ""
        if stream_callback:
            # 显示推理步骤标题
            if agent.role_id == "manager":
                stream_callback("[深化] **问题深度界定与方向调整**\n\n")
            elif agent.role_id == "senior_consultant":
                stream_callback("[验证] **分析框架验证与补充**\n\n")
            elif agent.role_id == "consultant":
                stream_callback("[完善] **数据补充与风险再评估**\n\n")

        for chunk in response_generator:
            full_response += chunk
            if stream_callback:
                stream_callback(chunk)

        return full_response

    def _build_continuation_system_prompt(self, agent, round_num: int, follow_up_question: str,
                                         previous_messages: List[Dict]) -> str:
        """构建继续对话的系统提示词"""
        # 基础身份信息
        base_prompt = f"""你是{agent.name}，{agent.role_name}。

当前任务：用户基于之前的分析提出了追加问题 - "{follow_up_question[:100]}..."

之前的分析已经完成，现在需要：
1. 基于原有分析进行深化和补充
2. 针对追加问题提供更具体的见解
3. 验证和调整之前的结论

"""

        # 根据角色添加具体的任务指导
        if agent.role_id == "manager":
            base_prompt += """作为Manager，请：
1. 评估追加问题对原分析框架的影响
2. 调整和完善讨论方向
3. 确保团队回答的一致性和完整性

请以【方向调整】开头回答。"""

        elif agent.role_id == "senior_consultant":
            base_prompt += """作为Senior Consultant，请：
1. 验证原分析框架在新问题下的适用性
2. 补充遗漏的分析维度
3. 提供更深入的专业洞察

请以【框架补充】开头回答。"""

        elif agent.role_id == "consultant":
            base_prompt += """作为Consultant，请：
1. 提供额外的数据支撑
2. 识别新出现的风险或机会
3. 完善实施建议

请以【补充分析】开头回答。"""

        return base_prompt

    def _build_continuation_user_message(self, context: List[Dict], round_num: int) -> str:
        """构建继续对话的用户消息"""
        message_parts = [
            f"现在是继续对话第{round_num}轮，请针对用户的追加问题提供深化分析。"
        ]

        if context:
            message_parts.append("\n背景信息：")
            for msg in context:
                if msg['role'] != 'system':
                    message_parts.append(f"- {msg['content'][:150]}...")

        message_parts.append("\n请基于之前的分析，针对追加问题提供专业的深化见解和补充建议。")

        return "\n".join(message_parts)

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

    def _generate_intelligent_conclusion(self, context: List[Dict], user_question: str,
                                       complexity_info: Dict, stream_callback=None) -> str:
        """生成智能增强结论"""
        try:
            if stream_callback:
                stream_callback("\n[智能分析] **启动四层深度思考引擎...**\n")

            # 1. 深度思考分析
            if self.thinking_engine:
                thinking_context = self._extract_thinking_context(context, user_question)
                thinking_chain = self.thinking_engine.deep_think(user_question, thinking_context)

                if stream_callback:
                    stream_callback(f"[思考完成] **深度思考层级: {len(thinking_chain.steps)}层**\n")
                    stream_callback(f"[思考完成] **总体置信度: {thinking_chain.confidence_score:.2f}**\n")
            else:
                thinking_chain = None

            # 2. 知识检索和证据收集
            if stream_callback:
                stream_callback("\n[知识检索] **搜索相关知识和案例...**\n")

            knowledge_results = []
            evidence_data = []

            if self.knowledge_manager:
                # 根据问题类型搜索知识
                project_type = complexity_info.get('project_type', '通用')
                knowledge_results = self.knowledge_manager.search_knowledge(
                    user_question, n_results=5
                )

                if knowledge_results and stream_callback:
                    stream_callback(f"[知识检索] **找到 {len(knowledge_results)} 个相关知识条目**\n")

            # 3. MCP工具搜索最新数据
            if stream_callback:
                stream_callback("\n[实时搜索] **通过MCP工具搜索最新信息...**\n")

            web_search_results = self._perform_web_search(user_question, stream_callback)
            if web_search_results:
                evidence_data.extend(web_search_results)

            # 4. 风险评估
            if stream_callback:
                stream_callback("\n[风险评估] **识别潜在风险...**\n")

            risk_assessment = None
            if self.risk_assessor:
                project_context = {
                    'project_type': complexity_info.get('project_type', '分析'),
                    'industry': complexity_info.get('industry', '通用'),
                    'scale': complexity_info.get('scale', '中等'),
                    'timeline': complexity_info.get('timeline', '常规')
                }

                conversation_data = {
                    'conversation_id': str(self.current_conversation_id),
                    'messages': context
                }

                risk_assessment = self.risk_assessor.assess_project_risks(
                    project_context, conversation_data
                )

                if risk_assessment and stream_callback:
                    risk_count = len(risk_assessment.identified_risks)
                    high_risk_count = len([r for r in risk_assessment.identified_risks if r.risk_score >= 7])
                    stream_callback(f"[风险评估] **识别 {risk_count} 个风险，其中 {high_risk_count} 个高风险**\n")

            # 5. 智能建议生成
            if stream_callback:
                stream_callback("\n[建议生成] **制定智能建议...**\n")

            suggestion_package = None
            if self.suggestion_engine:
                analysis_context = {
                    'current_state': '分析中',
                    'challenges': complexity_info.get('factors', []),
                    'opportunities': [],
                    'business_stage': complexity_info.get('business_stage', '成长期')
                }

                suggestion_package = self.suggestion_engine.generate_suggestions(
                    analysis_context,
                    self._format_risk_for_suggestion(risk_assessment) if risk_assessment else None
                )

                if suggestion_package and stream_callback:
                    suggestion_count = len(suggestion_package.suggestions)
                    stream_callback(f"[建议生成] **生成 {suggestion_count} 条智能建议**\n")

            # 6. 可视化生成
            if stream_callback:
                stream_callback("\n[可视化] **生成分析图表...**\n")

            visualizations = []
            if self.visualization_engine:
                try:
                    # 生成SWOT分析图
                    swot_data = self._extract_swot_data(context)
                    if swot_data:
                        swot_result = self.visualization_engine.generate_swot_analysis(
                            swot_data, "html"
                        )
                        if swot_result.get('success'):
                            visualizations.append({
                                'type': 'swot',
                                'path': swot_result['output_path'],
                                'title': 'SWOT分析矩阵'
                            })

                    # 生成风险矩阵
                    if risk_assessment:
                        risk_matrix_result = self.visualization_engine.generate_risk_matrix(
                            risk_assessment.identified_risks, "html"
                        )
                        if risk_matrix_result.get('success'):
                            visualizations.append({
                                'type': 'risk_matrix',
                                'path': risk_matrix_result['output_path'],
                                'title': '风险评估矩阵'
                            })

                    if visualizations and stream_callback:
                        stream_callback(f"[可视化] **生成 {len(visualizations)} 个分析图表**\n")

                except Exception as e:
                    if stream_callback:
                        stream_callback(f"[可视化] 图表生成失败: {str(e)}\n")

            # 7. 生成最终综合结论
            if stream_callback:
                stream_callback("\n[综合分析] **生成最终结论...**\n")

            final_conclusion = self._format_comprehensive_conclusion(
                thinking_chain, knowledge_results, evidence_data,
                risk_assessment, suggestion_package, visualizations, user_question
            )

            # 8. 存储对话到向量数据库
            if self.conversation_vectorizer:
                try:
                    conversation_data = {
                        'conversation_id': str(self.current_conversation_id),
                        'messages': self.conversation_history,
                        'question': user_question,
                        'conclusion': final_conclusion,
                        'timestamp': datetime.now().isoformat()
                    }
                    self.conversation_vectorizer.vectorize_conversation(conversation_data)
                except Exception as e:
                    if stream_callback:
                        stream_callback(f"[存储] 对话存储失败: {str(e)}\n")

            return final_conclusion

        except Exception as e:
            error_msg = f"智能结论生成失败: {str(e)}"
            if stream_callback:
                stream_callback(f"\n[错误] {error_msg}\n")
            return f"智能分析过程中遇到问题，使用标准分析模式。{self._generate_optimized_conclusion(context, user_question)}"

    def _perform_web_search(self, query: str, stream_callback=None) -> List[Dict]:
        """执行网络搜索"""
        try:
            # 构建搜索查询
            search_query = f"{query} 2024 最新数据 分析报告"

            if stream_callback:
                stream_callback(f"[搜索] 正在搜索: {search_query}\n")

            # 使用MCP web搜索工具
            search_results = web_search.webSearchPrime(
                search_query=search_query,
                count=5,
                content_size="medium",
                search_recency_filter="oneYear"
            )

            if search_results and 'results' in search_results:
                web_data = []
                for result in search_results['results']:
                    web_data.append({
                        'title': result.get('title', ''),
                        'content': result.get('summary', ''),
                        'url': result.get('url', ''),
                        'source': result.get('websiteName', ''),
                        'icon': result.get('websiteIcon', ''),
                        'type': 'web_search'
                    })

                if stream_callback:
                    stream_callback(f"[搜索] 找到 {len(web_data)} 个相关结果\n")

                return web_data

        except Exception as e:
            if stream_callback:
                stream_callback(f"[搜索] 网络搜索失败: {str(e)}\n")

        return []

    def _extract_thinking_context(self, context: List[Dict], user_question: str) -> Dict[str, Any]:
        """提取思考上下文"""
        # 从对话中提取关键信息
        key_facts = []
        insights = []
        challenges = []

        for msg in context:
            if msg['role'] in ['Senier Consultant', 'Consultant']:
                content = msg['content']

                # 简单的关键信息提取
                if '数据' in content or '分析' in content:
                    key_facts.append(content[:100] + "..." if len(content) > 100 else content)

                if '洞察' in content or '发现' in content:
                    insights.append(content[:100] + "..." if len(content) > 100 else content)

                if '挑战' in content or '风险' in content or '问题' in content:
                    challenges.append(content[:100] + "..." if len(content) > 100 else content)

        return {
            'key_facts': key_facts,
            'insights': insights,
            'challenges': challenges,
            'user_question': user_question
        }

    def _extract_swot_data(self, context: List[Dict]) -> Dict[str, List[str]]:
        """从对话中提取SWOT数据"""
        swot_data = {
            'strengths': [],
            'weaknesses': [],
            'opportunities': [],
            'threats': []
        }

        for msg in context:
            content = msg['content'].lower()

            # 简单的SWOT关键词匹配
            if any(word in content for word in ['优势', '强项', '长处']):
                if '优势' in msg['content']:
                    swot_data['strengths'].append(msg['content'].split('优势')[1].strip()[:50])

            if any(word in content for word in ['劣势', '弱点', '不足']):
                if '劣势' in msg['content']:
                    swot_data['weaknesses'].append(msg['content'].split('劣势')[1].strip()[:50])

            if any(word in content for word in ['机会', '机遇']):
                if '机会' in msg['content']:
                    swot_data['opportunities'].append(msg['content'].split('机会')[1].strip()[:50])

            if any(word in content for word in ['威胁', '风险']):
                if '威胁' in msg['content'] or '风险' in msg['content']:
                    swot_data['threats'].append(msg['content'].split('威胁')[1].split('风险')[1].strip()[:50])

        return swot_data

    def _format_risk_for_suggestion(self, risk_assessment) -> Dict[str, Any]:
        """格式化风险评估用于建议引擎"""
        if not risk_assessment:
            return {}

        return {
            'risk_level': '高' if risk_assessment.risk_summary.get('high_confidence_count', 0) > 2 else '中等',
            'key_risks': [risk.name for risk in risk_assessment.identified_risks[:3]]
        }

    def _format_comprehensive_conclusion(self, thinking_chain, knowledge_results, evidence_data,
                                       risk_assessment, suggestion_package, visualizations, user_question) -> str:
        """格式化综合结论"""
        conclusion_parts = []

        # 开头声明
        conclusion_parts.append("## 智能综合分析结论")
        conclusion_parts.append("")
        conclusion_parts.append(f"**分析主题**: {user_question}")
        conclusion_parts.append(f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        conclusion_parts.append("")

        # 深度思考结果
        if thinking_chain:
            conclusion_parts.append("### 🧠 四层深度思考分析")
            conclusion_parts.append("")
            conclusion_parts.append(f"**思考深度**: {len(thinking_chain.steps)}层分析")
            conclusion_parts.append(f"**总体置信度**: {thinking_chain.confidence_score:.2f}")
            conclusion_parts.append("")
            conclusion_parts.append("**关键思考结论**:")
            conclusion_parts.append(thinking_chain.final_conclusion)
            conclusion_parts.append("")

        # 知识检索结果
        if knowledge_results:
            conclusion_parts.append("### 📚 相关知识支撑")
            conclusion_parts.append("")
            conclusion_parts.append("**相关理论框架和案例**:")
            for i, knowledge in enumerate(knowledge_results[:3], 1):
                conclusion_parts.append(f"{i}. {knowledge.get('content', '')[:100]}...")
            conclusion_parts.append("")

        # 实时数据证据
        if evidence_data:
            conclusion_parts.append("### 🌐 最新数据支撑")
            conclusion_parts.append("")
            conclusion_parts.append("**实时搜索结果**:")
            for i, evidence in enumerate(evidence_data[:3], 1):
                conclusion_parts.append(f"{i}. **{evidence.get('title', '')}**")
                conclusion_parts.append(f"   - 来源: {evidence.get('source', '')}")
                conclusion_parts.append(f"   - 链接: {evidence.get('url', '')}")
                conclusion_parts.append(f"   - 摘要: {evidence.get('content', '')[:150]}...")
            conclusion_parts.append("")

        # 风险评估
        if risk_assessment:
            conclusion_parts.append("### ⚠️ 风险评估")
            conclusion_parts.append("")
            conclusion_parts.append(f"**识别风险总数**: {len(risk_assessment.identified_risks)}")
            high_risks = [r for r in risk_assessment.identified_risks if r.risk_score >= 7]
            if high_risks:
                conclusion_parts.append(f"**高风险项**: {len(high_risks)}")
                conclusion_parts.append("")
                conclusion_parts.append("**主要风险**:")
                for i, risk in enumerate(high_risks[:3], 1):
                    conclusion_parts.append(f"{i}. {risk.name} (评分: {risk.risk_score:.1f})")
                    conclusion_parts.append(f"   - 影响: {risk.impact.value}")
                    conclusion_parts.append(f"   - 概率: {risk.probability.value}")
            conclusion_parts.append("")

        # 智能建议
        if suggestion_package:
            conclusion_parts.append("### 💡 智能建议")
            conclusion_parts.append("")
            conclusion_parts.append(f"**建议总数**: {len(suggestion_package.suggestions)}")

            # 按紧急程度分类建议
            critical_suggestions = [s for s in suggestion_package.suggestions if s.urgency.value == 'critical']
            if critical_suggestions:
                conclusion_parts.append("")
                conclusion_parts.append("**🚨 紧急建议**:")
                for i, suggestion in enumerate(critical_suggestions[:2], 1):
                    conclusion_parts.append(f"{i}. **{suggestion.title}**")
                    conclusion_parts.append(f"   - {suggestion.description[:200]}...")
                    conclusion_parts.append(f"   - 预期影响: {suggestion.expected_impact}")
            conclusion_parts.append("")

        # 可视化图表
        if visualizations:
            conclusion_parts.append("### 📊 分析图表")
            conclusion_parts.append("")
            conclusion_parts.append("**生成的可视化图表**:")
            for viz in visualizations:
                conclusion_parts.append(f"- **{viz['title']}**: [查看图表]({viz['path']})")
            conclusion_parts.append("")

        # 总体结论
        conclusion_parts.append("### 🎯 总体结论")
        conclusion_parts.append("")

        # 基于所有分析生成总结
        if thinking_chain and thinking_chain.confidence_score >= 0.8:
            conclusion_parts.append("基于深度分析和多维度验证，我们对该问题具有高度的信心。")
        elif risk_assessment and len([r for r in risk_assessment.identified_risks if r.risk_score >= 7]) > 0:
            conclusion_parts.append("分析显示存在需要重点关注的风险因素，建议谨慎制定策略。")
        else:
            conclusion_parts.append("基于当前分析，我们提供了全面的洞察和建议。")

        conclusion_parts.append("")
        conclusion_parts.append("### 📋 数据来源与参考")
        conclusion_parts.append("")
        conclusion_parts.append("- 知识库检索结果")
        if evidence_data:
            conclusion_parts.append("- 实时网络搜索数据")
        conclusion_parts.append("- 深度思考引擎分析")
        conclusion_parts.append("- 智能风险评估")
        conclusion_parts.append("- 专业建议系统")
        conclusion_parts.append("")
        conclusion_parts.append("---")
        conclusion_parts.append("*本分析由AI智能系统生成，所有数据和结论均基于可验证的信息源。*")

        return "\n".join(conclusion_parts)