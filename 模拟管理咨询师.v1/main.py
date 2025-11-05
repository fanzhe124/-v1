#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模拟管理咨询师Agent项目主程序
"""

import streamlit as st
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from conversation_manager_optimized import OptimizedConversationManager
from agent_manager import AgentManager
from database import DatabaseManager
from config import Config
from glm_client import GLMClient

def init_session_state():
    """初始化会话状态"""
    if 'conversation_manager' not in st.session_state:
        st.session_state.conversation_manager = OptimizedConversationManager()
    if 'current_conversation_id' not in st.session_state:
        st.session_state.current_conversation_id = None
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'current_question_processed' not in st.session_state:
        st.session_state.current_question_processed = False
    if 'last_processed_question' not in st.session_state:
        st.session_state.last_processed_question = ""

def check_api_key():
    """检查API Key配置"""
    if not Config.GLM_API_KEY:
        st.error("⚠️ 未检测到GLM API Key！")
        st.info("请按照以下步骤配置：")
        st.code("""
1. 复制 .env.example 文件为 .env
2. 在 .env 文件中设置你的 GLM_API_KEY
3. 重新运行应用程序
        """)
        return False
    return True

def check_agent_configuration():
    """检查咨询师配置"""
    agent_manager = AgentManager()
    if not agent_manager.validate_agents():
        st.error("⚠️ 咨询师配置不完整！")
        st.info("请确保 agents/ 目录下包含以下角色配置文件：")
        st.code("""
- project_manager.json (项目经理)
- consultant.json (咨询师)
- assistant_consultant.json (助理咨询师)
        """)
        return False
    return True

def validate_system():
    """验证系统配置"""
    try:
        Config.validate_config()
        if not check_api_key():
            return False
        if not check_agent_configuration():
            return False

        # 验证GLM API连接
        glm_client = GLMClient()
        if not glm_client.validate_api_connection():
            st.error("⚠️ GLM API连接失败！请检查API Key是否正确。")
            return False

        st.success("✅ 系统配置验证通过")
        return True
    except Exception as e:
        st.error(f"❌ 系统验证失败: {str(e)}")
        return False

def display_team_info():
    """显示团队信息"""
    agent_manager = AgentManager()
    team_info = agent_manager.get_team_introduction()
    st.markdown(team_info)

def run_conversation(user_question: str):
    """运行对话（支持流式输出）"""
    if not user_question.strip():
        st.warning("请输入您的问题")
        return

    # 检查是否已经处理过这个问题
    if (st.session_state.current_question_processed and
        user_question == st.session_state.last_processed_question):
        st.info("该问题已经处理过了，请输入新问题或刷新页面开始新对话。")
        return

    try:
        # 标记当前问题正在处理
        st.session_state.current_question_processed = True
        st.session_state.last_processed_question = user_question

        # 运行对话（流式输出）
        conversation_manager = st.session_state.conversation_manager

        # 显示开始信息
        st.info("🚀 **开始智能分析**")

        # 创建流式输出显示区域
        status_placeholder = st.empty()
        conversation_placeholder = st.empty()

        # 用于累积对话内容
        full_conversation = ""

        # 流式输出回调函数
        def stream_callback(text):
            nonlocal full_conversation
            full_conversation += text

            # 实时更新显示内容
            with conversation_placeholder.container():
                st.markdown(full_conversation)

        # 角色状态回调函数
        def agent_callback(agent_name, step_title):
            # 更新状态显示
            with status_placeholder.container():
                st.info(f"💭 **{agent_name}** - {step_title}")

        # 运行流式对话
        results = conversation_manager.conduct_discussion(
            user_question,
            stream_callback,
            agent_callback
        )

        # 清空状态显示
        status_placeholder.empty()
        conversation_placeholder.empty()

        # 显示完成信息
        st.success("✅ **分析完成**")

        # 保存当前对话ID
        st.session_state.current_conversation_id = conversation_manager.current_conversation_id

        # 更新对话历史
        st.session_state.conversation_history.extend(results)

        # 只在对话完成后显示结构化结果一次
        display_conversation_results(results)

    except Exception as e:
            st.error(f"❌ 对话执行失败: {str(e)}")
            st.exception(e)
            # 出错时重置处理状态
            st.session_state.current_question_processed = False

def display_conversation_results(results):
    """显示对话结果（只显示一次）"""
    for i, result in enumerate(results, 1):
        if result['role'] == 'system':
            # 显示结论
            st.success("📋 **团队结论**")
            st.markdown(result['content'])
        else:
            # 显示咨询师发言
            agent_name = result['agent_name']
            response_time = result.get('response_time', 0)
            complexity_info = result.get('complexity_info', {})

            with st.chat_message("assistant", avatar="👔"):
                st.markdown(f"**{agent_name}**")
                if response_time > 0:
                    st.caption(f"响应时间: {response_time:.2f}秒")
                if complexity_info:
                    complexity_level = complexity_info.get('complexity_level', '中等')
                    st.caption(f"问题复杂度: {complexity_level}")
                st.markdown(result['content'])

def display_conversation_history():
    """显示对话历史"""
    if st.session_state.conversation_history:
        st.subheader("📝 当前对话记录")
        for msg in st.session_state.conversation_history:
            if msg['role'] == 'system':
                st.success(f"**{msg['agent_name']}**: {msg['content']}")
            else:
                with st.chat_message("assistant"):
                    st.markdown(f"**{msg['agent_name']}**: {msg['content']}")
    else:
        st.info("暂无对话记录")

def display_historical_conversations():
    """显示历史对话列表"""
    from conversation_manager_optimized import OptimizedConversationManager
    conversation_manager = OptimizedConversationManager()
    conversations = conversation_manager.get_recent_conversations()

    if conversations:
        st.subheader("📚 历史对话记录")
        for conv in conversations:
            with st.expander(f"对话 #{conv['id']}: {conv['title']} ({conv['created_at']})"):
                st.markdown(f"**问题**: {conv['user_question']}")
                st.markdown(f"**状态**: {conv['status']}")

                # 导出按钮
                if st.button(f"导出对话 #{conv['id']}", key=f"export_{conv['id']}"):
                    export_content = conversation_manager.export_conversation(conv['id'])
                    st.download_button(
                        label="下载对话记录",
                        data=export_content,
                        file_name=f"conversation_{conv['id']}.txt",
                        mime="text/plain"
                    )
    else:
        st.info("暂无历史对话记录")

def main():
    """主函数"""
    st.set_page_config(
        page_title=Config.PAGE_TITLE,
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🤝 管理咨询师对话系统")
    st.markdown("---")

    # 初始化会话状态
    init_session_state()

    # 侧边栏
    with st.sidebar:
        st.header("🔧 系统设置")

        # 系统验证
        if st.button("🔍 验证系统配置"):
            with st.spinner("正在验证系统配置..."):
                validate_system()

        # 团队信息
        st.subheader("👥 咨询团队")
        if st.button("显示团队信息"):
            display_team_info()

        # 清除对话
        if st.button("🗑️ 清除当前对话"):
            st.session_state.conversation_history = []
            st.session_state.current_conversation_id = None
            st.session_state.current_question_processed = False
            st.session_state.last_processed_question = ""
            # 重新初始化对话管理器
            st.session_state.conversation_manager = OptimizedConversationManager()
            st.rerun()

    # 主界面
    tab1, tab2, tab3 = st.tabs(["💬 新对话", "📝 当前对话", "📚 历史记录"])

    with tab1:
        st.subheader("🆕 开始新对话")
        st.markdown("请输入您需要分析的商业问题：")

        # 问题输入
        user_question = st.text_area(
            "您的问题：",
            placeholder="例如：我们公司是否应该进入新能源市场？请分析市场机会和风险。",
            height=120
        )

        # 开始对话按钮
        if st.button("🚀 开始分析", type="primary"):
            # 如果是新问题，重置状态
            if user_question != st.session_state.last_processed_question:
                st.session_state.current_question_processed = False
            run_conversation(user_question)

    with tab2:
        display_conversation_history()

    with tab3:
        display_historical_conversations()

    # 页脚
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray; font-size: small;'>"
        "模拟管理咨询师Agent系统 v1.0 | 基于GLM-4.6模型"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()