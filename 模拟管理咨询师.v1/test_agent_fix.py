#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试Agent Manager修复
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent_manager import AgentManager

def test_agent_manager():
    """测试Agent Manager的get_agent_config方法"""
    print("测试Agent Manager修复...")

    try:
        agent_manager = AgentManager()

        # 测试get_all_agents方法
        agents = agent_manager.get_all_agents()
        print(f"[OK] get_all_agents工作正常，共{len(agents)}个Agent")

        # 测试get_agent_config方法
        for agent_name in agents.keys():
            config = agent_manager.get_agent_config(agent_name)
            if config:
                print(f"[OK] get_agent_config('{agent_name}')工作正常")
                print(f"   - display_name: {config.get('display_name', 'N/A')}")
                print(f"   - system_prompt长度: {len(config.get('system_prompt', ''))}")
            else:
                print(f"[FAIL] get_agent_config('{agent_name}')返回None")
                return False

        print("[SUCCESS] Agent Manager修复测试通过！")
        return True

    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Agent Manager修复测试")
    print("=" * 50)

    success = test_agent_manager()

    print("\n" + "=" * 50)
    if success:
        print("修复成功！现在可以正常使用系统了。")
        print("请访问 http://localhost:8503 测试输入问题")
    else:
        print("修复失败，请检查错误信息")
    print("=" * 50)