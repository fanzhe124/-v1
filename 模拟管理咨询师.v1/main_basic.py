#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模拟管理咨询师Agent项目主程序 - 基础版本
"""

import streamlit as st
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from conversation_manager import ConversationManager
from agent_manager import AgentManager
from database import DatabaseManager
from config import Config
from glm_client import GLMClient

def init_session_state():
    """初始化会话状态"""
    if 'conversation_manager' not in st.session_state:
        st.session_state.conversation_manager = ConversationManager()
    if 'current_conversation_id' not in st.session_state:
        st.session_state.current_conversation_id = None
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'current_question_processed' not in st.session_state:
        st.session_state.current_question_processed = False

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
            st.write(f"**🤖 {agent_name}**: {message['content']}")
        elif message['role'] == 'system':
            st.write(f"**📋 系统结论**: {message['content']}")
        st.write("---")

def display_sidebar():
    """显示侧边栏"""
    st.sidebar.title("📊 管理咨询师对话系统")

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
        except:
            st.sidebar.write("无法获取对话统计")

def main():
    """主程序"""
    st.set_page_config(
        page_title="管理咨询师对话系统",
        page_icon="💼",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 初始化会话状态
    init_session_state()

    # 显示侧边栏
    display_sidebar()

    # 主标题
    st.title("🤖 智能管理咨询师对话系统")
    st.markdown("""
    欢迎使用智能管理咨询师系统！我们的AI咨询师团队将为您提供专业的商业分析和建议。

    **使用方法：**
    1. 在下方输入框中描述您的商业问题
    2. 点击"开始分析"按钮
    3. 查看AI咨询师团队的讨论和结论
    """)

    # 显示对话历史
    display_conversation_history()

    # 用户输入区域
    st.subheader("💬 提出您的问题")

    # 使用表单来处理用户输入
    with st.form("question_form", clear_on_submit=True):
        user_question = st.text_area(
            "请详细描述您的问题或挑战",
            placeholder="例如：我们的公司是否应该进入新的市场？如何提高运营效率？",
            height=100
        )

        submitted = st.form_submit_button("🚀 开始分析", type="primary")

        if submitted and user_question.strip():
            # 显示处理中状态
            with st.spinner("AI咨询师团队正在分析您的问题..."):
                try:
                    # 开始新的对话或重置状态
                    if not st.session_state.current_conversation_id:
                        st.session_state.conversation_manager.start_new_conversation(user_question)

                    # 重置对话历史
                    st.session_state.conversation_history = []
                    st.session_state.current_question_processed = True

                    # 进行讨论
                    results = st.session_state.conversation_manager.conduct_discussion(
                        user_question,
                        stream_callback=lambda text: st.write(text)
                    )

                    # 更新对话历史
                    st.session_state.conversation_history.extend(results)

                    # 显示成功消息
                    st.success("✅ 分析完成！请查看上方的讨论结果和结论。")

                    # 重新运行页面以显示新的对话历史
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ 处理过程中出现错误：{str(e)}")
                    st.error("请检查系统配置或稍后重试。")

    # 帮见问题
    with st.expander("❓ 常见问题"):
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
    st.markdown("""
    **📌 系统说明：**
    本系统基于GLM-4.6模型开发，模拟专业管理咨询团队的分析过程。

    **⚠️ 免责声明：**
    本系统仅供学习和参考使用，不应替代专业的人工咨询服务。所有决策请结合实际情况做出。
    """)

if __name__ == "__main__":
    main()