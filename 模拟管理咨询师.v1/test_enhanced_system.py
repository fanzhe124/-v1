#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试增强版对话系统
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enhanced_conversation_manager import EnhancedConversationManager
from visualization_generator import VisualizationGenerator
from agent_manager import AgentManager

def test_enhanced_conversation_manager():
    """测试增强版对话管理器"""
    print("测试增强版对话管理器...")

    try:
        conv_manager = EnhancedConversationManager()
        print("[OK] 增强版对话管理器初始化成功")

        # 测试开始新对话
        test_question = "我们公司是否应该进入新能源汽车市场？目前我们在传统汽车行业有10年经验，年营收5亿元，希望评估这个战略决策的风险和机会。"
        conv_id = conv_manager.start_new_conversation(test_question)
        print(f"[OK] 创建对话成功，ID: {conv_id}")
        print(f"[OK] 当前状态: {conv_manager.discussion_state}")
        print(f"[OK] 当前轮次: {conv_manager.current_round}")

        # 测试状态推进
        conv_manager._update_discussion_state()
        print(f"[OK] 状态推进后: {conv_manager.discussion_state}")

        # 测试上下文构建
        context = conv_manager._build_enhanced_context("manager")
        print(f"[OK] 上下文构建成功，长度: {len(context)} 字符")

        return True

    except Exception as e:
        print(f"[FAIL] 增强版对话管理器测试失败: {e}")
        return False

def test_visualization_generator():
    """测试可视化生成器"""
    print("\n测试可视化生成器...")

    try:
        viz_gen = VisualizationGenerator()
        print("[OK] 可视化生成器初始化成功")

        # 测试柱状图
        test_data = [10, 25, 15, 30, 20]
        test_labels = ["项目A", "项目B", "项目C", "项目D", "项目E"]
        bar_chart = viz_gen.create_bar_chart(test_data, test_labels, "测试柱状图")
        print(f"[OK] 柱状图生成成功，数据长度: {len(bar_chart)}")

        # 测试饼图
        pie_chart = viz_gen.create_pie_chart(test_data, test_labels, "测试饼图")
        print(f"[OK] 饼图生成成功，数据长度: {len(pie_chart)}")

        # 测试折线图
        line_chart = viz_gen.create_line_chart(test_data, test_labels, "测试折线图")
        print(f"[OK] 折线图生成成功，数据长度: {len(line_chart)}")

        # 测试文本数据提取
        test_text = "我们的市场占有率达到15%，预计明年增长到20%，投资回报率约为25%。"
        extracted_data = viz_gen.extract_data_from_text(test_text)
        print(f"[OK] 文本数据提取成功: {extracted_data}")

        return True

    except Exception as e:
        print(f"[FAIL] 可视化生成器测试失败: {e}")
        return False

def test_agent_manager_integration():
    """测试Agent管理器集成"""
    print("\n测试Agent管理器集成...")

    try:
        agent_manager = AgentManager()
        agents = agent_manager.get_all_agents()
        print(f"[OK] Agent管理器集成成功，共{len(agents)}个Agent")

        # 测试每个agent的配置
        for agent_name, agent in agents.items():
            config = agent_manager.get_agent_config(agent_name)
            if config:
                print(f"[OK] {agent_name}配置获取成功，系统提示词长度: {len(config.get('system_prompt', ''))}")

        return True

    except Exception as e:
        print(f"[FAIL] Agent管理器集成测试失败: {e}")
        return False

def test_system_integration():
    """测试系统集成"""
    print("\n测试系统集成...")

    try:
        # 创建组件
        conv_manager = EnhancedConversationManager()
        viz_gen = VisualizationGenerator()
        agent_manager = AgentManager()

        print("[OK] 所有组件初始化成功")

        # 模拟对话流程
        test_question = "我们公司是否应该投资人工智能项目？预算5000万，预期3年回本。"
        conv_id = conv_manager.start_new_conversation(test_question)

        # 模拟一轮讨论数据
        mock_conversation = [
            {
                'role': 'assistant',
                'agent_name': 'Manager',
                'content': '根据市场分析，AI行业年增长率达到25%，我们的投资5000万预计可以占据2%的市场份额。',
                'timestamp': '2024-01-01T10:00:00',
                'round': 1,
                'state': 'S1_STANCE'
            },
            {
                'role': 'assistant',
                'agent_name': 'Senior Consultant',
                'content': '技术风险方面，我们需要考虑技术成熟度30%，人才成本占比40%，研发周期约18个月。',
                'timestamp': '2024-01-01T10:05:00',
                'round': 1,
                'state': 'S1_STANCE'
            },
            {
                'role': 'assistant',
                'agent_name': 'Consultant',
                'content': '财务分析显示，投资回收期2.8年，ROI达到35%，NPV为正8000万。',
                'timestamp': '2024-01-01T10:10:00',
                'round': 1,
                'state': 'S1_STANCE'
            }
        ]

        # 测试仪表板生成
        dashboard = viz_gen.create_dashboard(mock_conversation)
        print(f"[OK] 仪表板生成成功，数据长度: {len(dashboard)}")

        # 测试结论生成
        conv_manager.conversation_history = mock_conversation
        conclusion = conv_manager._generate_enhanced_conclusion()
        print(f"[OK] 结论生成成功，长度: {len(conclusion)} 字符")

        return True

    except Exception as e:
        print(f"[FAIL] 系统集成测试失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("增强版对话系统功能测试")
    print("=" * 60)

    success = True
    success &= test_enhanced_conversation_manager()
    success &= test_visualization_generator()
    success &= test_agent_manager_integration()
    success &= test_system_integration()

    print("\n" + "=" * 60)
    if success:
        print("🎉 所有增强功能测试通过！")
        print("📱 请启动增强版系统: python -m streamlit run main_enhanced.py --server.port 8504")
        print("🚀 增强功能包括：")
        print("   • 多轮深度讨论")
        print("   • 智能状态推进")
        print("   • 数据可视化")
        print("   • 持续思考分析")
    else:
        print("❌ 测试失败，请检查错误信息")
    print("=" * 60)