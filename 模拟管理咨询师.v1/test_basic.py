#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
基础功能测试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from conversation_manager import ConversationManager
from agent_manager import AgentManager
from database import DatabaseManager
from config import Config

def test_basic_functionality():
    """测试基础功能"""
    print("测试基础功能...")

    # 测试数据库连接
    try:
        db = DatabaseManager()
        print("[OK] 数据库连接成功")
    except Exception as e:
        print(f"[FAIL] 数据库连接失败: {e}")
        return False

    # 测试Agent管理器
    try:
        agent_manager = AgentManager()
        agents = agent_manager.get_all_agents()
        print(f"[OK] Agent管理器初始化成功，共{len(agents)}个Agent")
        for name, agent in agents.items():
            print(f"   - {name}: {getattr(agent, 'display_name', name)}")
    except Exception as e:
        print(f"[FAIL] Agent管理器初始化失败: {e}")
        return False

    # 测试对话管理器
    try:
        conv_manager = ConversationManager()
        print("[OK] 对话管理器初始化成功")
    except Exception as e:
        print(f"[FAIL] 对话管理器初始化失败: {e}")
        return False

    print("[SUCCESS] 所有基础功能测试通过！")
    return True

def test_conversation_flow():
    """测试对话流程"""
    print("\n测试对话流程...")

    try:
        conv_manager = ConversationManager()

        # 开始新对话
        test_question = "我们公司是否应该进入新能源市场？"
        conv_id = conv_manager.start_new_conversation(test_question)
        print(f"[OK] 创建对话成功，ID: {conv_id}")

        # 模拟讨论（不调用真实API）
        print("[OK] 对话流程测试通过（跳过API调用）")

        return True
    except Exception as e:
        print(f"[FAIL] 对话流程测试失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("基础版本功能测试")
    print("=" * 50)

    success = True
    success &= test_basic_functionality()
    success &= test_conversation_flow()

    print("\n" + "=" * 50)
    if success:
        print("[SUCCESS] 所有测试通过！基础版本可以正常使用。")
        print("请访问 http://localhost:8503 使用系统")
    else:
        print("[FAIL] 测试失败，请检查配置")
    print("=" * 50)