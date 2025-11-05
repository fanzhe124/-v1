#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模拟管理咨询师Agent项目主程序 - 增强版本
"""

import streamlit as st
import sys
import os
import base64

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enhanced_conversation_manager import EnhancedConversationManager
from agent_manager import AgentManager
from database import DatabaseManager
from config import Config
from glm_client import GLMClient
from visualization_generator import VisualizationGenerator

def init_session_state():
    """初始化会话状态"""
    if 'conversation_manager' not in st.session_state:
        st.session_state.conversation_manager = EnhancedConversationManager()
    if 'current_conversation_id' not in st.session_state:
        st.session_state.current_conversation_id = None
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'current_question_processed' not in st.session_state:
        st.session_state.current_question_processed = False
    if 'visualization_generator' not in st.session_state:
        st.session_state.visualization_generator = VisualizationGenerator()
    if 'use_enhanced_mode' not in st.session_state:
        st.session_state.use_enhanced_mode = True

def display_conversation_history():
    """显示对话历史"""
    if not st.session_state.conversation_history:
        st.info("还没有对话记录，请在下方输入您的问题开始咨询。")
        return

    for message in st.session_state.conversation_history:
        if message['role'] == 'user':
            st.write(f"**👤 用户**: {message['content']}")
        elif message['role'] == 'assistant':
            agent_name = message['agent_name']

            # 显示轮次和状态信息
            round_info = message.get('round', '')
            state_info = message.get('state', '')
            if round_info and state_info:
                st.write(f"**🤖 {agent_name}** (第{round_info}轮 - {state_info})")
            else:
                st.write(f"**🤖 {agent_name}**:")

            st.write(message['content'])

            # 显示可视化
            if 'visualizations' in message and message['visualizations']:
                for viz in message['visualizations']:
                    st.write(f"📊 **{viz.get('title', '数据可视化')}**")
                    st.info(f"类型: {viz.get('type', '未知')} | 数据点: {len(viz.get('data', []))}")

        elif message['role'] == 'system':
            st.write(f"**📋 系统结论**: {message['content']}")

            # 显示系统可视化
            if 'visualizations' in message and message['visualizations']:
                st.write("### 📈 综合分析可视化")
                for viz in message['visualizations']:
                    if viz.get('type') == 'summary_dashboard':
                        st.info(f"📊 分析仪表板: {viz.get('insights_count', 0)}个观点 | {viz.get('discussion_rounds', 0)}轮讨论 | {viz.get('data_points', 0)}个数据点")

        st.write("---")

def display_sidebar():
    """显示侧边栏"""
    st.sidebar.title("📊 管理咨询师对话系统")

    # 模式切换
    st.sidebar.subheader("🔧 系统模式")
    enhanced_mode = st.sidebar.checkbox(
        "🚀 增强模式",
        value=st.session_state.use_enhanced_mode,
        help="开启后支持多轮深度讨论、数据可视化和持续思考"
    )
    st.session_state.use_enhanced_mode = enhanced_mode

    if enhanced_mode:
        st.sidebar.success("✅ 增强模式已启用")
        st.sidebar.info("功能特性：\n• 多轮深度讨论\n• 智能状态推进\n• 数据可视化\n• 持续思考分析")
    else:
        st.sidebar.warning("⚠️ 基础模式")
        st.sidebar.info("功能特性：\n• 单轮对话\n• 基础分析\n• 简单结论")

    # 显示agent信息
    st.sidebar.subheader("💼 咨询团队")
    agents_dict = AgentManager().get_all_agents()
    for agent_name, agent in agents_dict.items():
        display_name = getattr(agent, 'display_name', agent_name)
        description = getattr(agent, 'description', '暂无描述')
        st.sidebar.write(f"• **{display_name}**")
        st.sidebar.write(f"  {description}")

    # 显示对话统计
    st.sidebar.subheader("📈 对话统计")
    if st.session_state.current_conversation_id:
        try:
            db = DatabaseManager()
            conversations = db.get_all_conversations()
            st.sidebar.write(f"总对话数: {len(conversations)}")

            # 当前对话统计
            current_conv = [c for c in conversations if c['id'] == st.session_state.current_conversation_id]
            if current_conv:
                st.sidebar.write(f"当前消息数: {len(st.session_state.conversation_history)}")

                if enhanced_mode:
                    # 统计各轮次
                    rounds = [m.get('round', 1) for m in st.session_state.conversation_history if m['role'] == 'assistant']
                    if rounds:
                        st.sidebar.write(f"讨论轮次: {max(rounds)}")

                    # 统计发言分布
                    agent_counts = {}
                    for m in st.session_state.conversation_history:
                        if m['role'] == 'assistant':
                            agent = m['agent_name']
                            agent_counts[agent] = agent_counts.get(agent, 0) + 1

                    for agent, count in agent_counts.items():
                        st.sidebar.write(f"• {agent}: {count}次")

        except:
            st.sidebar.write("无法获取对话统计")

def display_visualizations_tab():
    """显示可视化标签页"""
    if not st.session_state.conversation_history:
        st.info("暂无数据可视化，请先进行对话分析。")
        return

    st.subheader("📊 数据可视化分析")

    # 使用可视化生成器创建图表
    viz_gen = st.session_state.visualization_generator

    # 提取数据
    all_numbers = []
    agent_data = {}

    for message in st.session_state.conversation_history:
        if message['role'] == 'assistant':
            agent_name = message['agent_name']
            content = message['content']

            # 提取数字
            import re
            numbers = re.findall(r'\d+(?:\.\d+)?', content)
            numbers = [float(n) for n in numbers]

            if agent_name not in agent_data:
                agent_data[agent_name] = []
            agent_data[agent_name].extend(numbers)
            all_numbers.extend(numbers)

    if not all_numbers:
        st.warning("对话中未发现数值数据，无法生成可视化图表。")
        return

    # 创建列布局
    col1, col2 = st.columns(2)

    with col1:
        # 1. 数据对比图
        if len(agent_data) > 1:
            avg_values = [sum(agent_data[agent]) / len(agent_data[agent]) for agent in agent_data.keys()]
            try:
                bar_chart = viz_gen.create_bar_chart(
                    avg_values,
                    list(agent_data.keys()),
                    "各咨询师数据均值对比"
                )
                st.image(bar_chart, use_column_width=True)
            except Exception as e:
                st.error(f"柱状图生成失败: {e}")

        # 2. 数据分布图
        try:
            # 选择前10个数据点创建饼图
            sample_data = all_numbers[:10]
            labels = [f"数据{i+1}" for i in range(len(sample_data))]
            pie_chart = viz_gen.create_pie_chart(sample_data, labels, "数据分布概览")
            st.image(pie_chart, use_column_width=True)
        except Exception as e:
            st.error(f"饼图生成失败: {e}")

    with col2:
        # 3. 趋势图
        if len(all_numbers) >= 3:
            try:
                trend_labels = [f"点{i+1}" for i in range(min(10, len(all_numbers)))]
                trend_data = all_numbers[:10]
                line_chart = viz_gen.create_line_chart(trend_data, trend_labels, "数据趋势分析")
                st.image(line_chart, use_column_width=True)
            except Exception as e:
                st.error(f"折线图生成失败: {e}")

        # 4. 综合仪表板
        try:
            dashboard = viz_gen.create_dashboard(st.session_state.conversation_history)
            st.image(dashboard, use_column_width=True)
        except Exception as e:
            st.error(f"仪表板生成失败: {e}")

    # 数据统计信息
    st.subheader("📈 数据统计")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("总数据点", len(all_numbers))
    with col2:
        st.metric("平均值", f"{sum(all_numbers)/len(all_numbers):.2f}")
    with col3:
        st.metric("最大值", max(all_numbers))
    with col4:
        st.metric("最小值", min(all_numbers))

def main():
    """主程序"""
    st.set_page_config(
        page_title="智能管理咨询师对话系统 - 增强版",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 初始化会话状态
    init_session_state()

    # 显示侧边栏
    display_sidebar()

    # 主标题
    mode_tag = "🚀 增强版" if st.session_state.use_enhanced_mode else "基础版"
    st.title(f"🤖 智能管理咨询师对话系统 - {mode_tag}")

    if st.session_state.use_enhanced_mode:
        st.markdown("""
        欢迎使用增强版智能管理咨询师系统！我们的AI咨询师团队将为您提供深度分析和可视化建议。

        **增强功能：**
        - 🔥 多轮深度讨论 - 持续思考直到达成共识
        - 📊 智能数据可视化 - 自动生成图表分析
        - 🎯 状态推进机制 - 系统性分析框架
        - 💡 综合结论生成 - 结构化建议输出

        **使用方法：**
        1. 在下方输入框中详细描述您的商业问题
        2. 点击"开始深度分析"按钮
        3. 查看AI咨询师的多轮讨论和可视化结果
        """)
    else:
        st.markdown("""
        欢迎使用智能管理咨询师系统！我们的AI咨询师团队将为您提供专业的商业分析和建议。

        **使用方法：**
        1. 在下方输入框中描述您的商业问题
        2. 点击"开始分析"按钮
        3. 查看AI咨询师团队的讨论和结论
        """)

    # 标签页
    tab1, tab2 = st.tabs(["💬 对话分析", "📊 数据可视化"])

    with tab1:
        # 显示对话历史
        display_conversation_history()

        # 用户输入区域
        st.subheader("💬 提出您的问题")

        # 使用表单来处理用户输入
        with st.form("question_form", clear_on_submit=True):
            user_question = st.text_area(
                "请详细描述您的问题或挑战",
                placeholder="例如：我们的公司是否应该进入新的市场？如何提高运营效率？请尽可能详细地描述背景情况。",
                height=120 if st.session_state.use_enhanced_mode else 100
            )

            button_text = "🚀 开始深度分析" if st.session_state.use_enhanced_mode else "🚀 开始分析"
            submitted = st.form_submit_button(button_text, type="primary")

            if submitted and user_question.strip():
                # 显示处理中状态
                with st.spinner("AI咨询师团队正在分析您的问题..." if not st.session_state.use_enhanced_mode else "AI咨询师团队正在进行深度分析..."):
                    try:
                        # 开始新的对话或重置状态
                        if not st.session_state.current_conversation_id:
                            st.session_state.conversation_manager.start_new_conversation(user_question)

                        # 重置对话历史
                        st.session_state.conversation_history = []
                        st.session_state.current_question_processed = True

                        # 进行讨论
                        if st.session_state.use_enhanced_mode:
                            results = st.session_state.conversation_manager.conduct_enhanced_discussion(
                                user_question,
                                stream_callback=lambda text: st.write(text)
                            )
                        else:
                            results = st.session_state.conversation_manager.conduct_discussion(
                                user_question,
                                stream_callback=lambda text: st.write(text)
                            )

                        # 更新对话历史
                        st.session_state.conversation_history.extend(results)

                        # 显示成功消息
                        success_msg = "✅ 深度分析完成！请查看上方的多轮讨论结果和可视化图表。" if st.session_state.use_enhanced_mode else "✅ 分析完成！请查看上方的讨论结果和结论。"
                        st.success(success_msg)

                        # 重新运行页面以显示新的对话历史
                        st.rerun()

                    except Exception as e:
                        st.error(f"❌ 处理过程中出现错误：{str(e)}")
                        st.error("请检查系统配置或稍后重试。")

    with tab2:
        display_visualizations_tab()

    # 帮见问题
    with st.expander("❓ 常见问题"):
        if st.session_state.use_enhanced_mode:
            st.markdown("""
            **Q: 增强模式有什么优势？**
            A: 增强模式支持多轮深度讨论，AI咨询师会持续思考直到达成共识，并自动生成数据可视化图表。

            **Q: 什么是状态推进机制？**
            A: 系统会按照界定问题→拆解分析→数据收集→立论方案→形成结论的流程，系统性地推进讨论。

            **Q: 可视化图表是如何生成的？**
            A: 系统会自动识别对话中的数字数据，并生成柱状图、饼图、折线图等多种可视化形式。

            **Q: 可以在分析过程中追加问题吗？**
            A: 可以！在得出结论后，您可以继续提出相关问题进行深入讨论。
            """)
        else:
            st.markdown("""
            **Q: 系统如何回答问题？**
            A: 系统会调动3位AI咨询师（项目经理、高级咨询师、助理咨询师）分别从不同角度分析您的问题，最后给出综合结论。

            **Q: 支持哪些类型的商业问题？**
            A: 支持市场分析、战略规划、运营优化、财务分析、组织管理等多种商业咨询问题。

            **Q: 分析结果的可信度如何？**
            A: 系统基于专业咨询知识和逻辑推理进行分析，但建议您将AI分析作为参考，结合实际情况做出决策。

            **Q: 可以继续追问吗？**
            A: 可以！在得出结论后，您可以继续提出相关问题进行深入讨论。
            """)

    # 系统说明
    st.markdown("---")
    if st.session_state.use_enhanced_mode:
        st.markdown("""
        **📌 增强版系统说明：**
        本系统基于GLM-4.6模型开发，具备多轮深度思考、智能可视化和系统性分析能力。

        **⚠️ 免责声明：**
        本系统仅供学习和参考使用，不应替代专业的人工咨询服务。所有决策请结合实际情况做出。
        """)
    else:
        st.markdown("""
        **📌 系统说明：**
        本系统基于GLM-4.6模型开发，模拟专业管理咨询团队的分析过程。

        **⚠️ 免责声明：**
        本系统仅供学习和参考使用，不应替代专业的人工咨询服务。所有决策请结合实际情况做出。
        """)

if __name__ == "__main__":
    main()