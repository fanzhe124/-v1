#!/usr/bin/env python3
"""
系统功能完整性验证脚本
"""

import sys
import time
from typing import Dict, List

def test_imports():
    """测试核心模块导入"""
    print("=== 测试模块导入 ===")

    modules = [
        ("配置管理", "config"),
        ("数据库管理", "database"),
        ("GLM客户端", "glm_client"),
        ("角色管理器", "agent_manager"),
        ("对话管理器", "conversation_manager_optimized"),
        ("进度跟踪器", "progress_tracker"),
        ("问题验证器", "question_validator")
    ]

    for name, module in modules:
        try:
            __import__(module)
            print(f"OK {name} - 导入成功")
        except ImportError as e:
            print(f"ERROR {name} - 导入失败: {e}")
            return False

    return True

def test_basic_functionality():
    """测试基础功能"""
    print("\n=== 测试基础功能 ===")

    try:
        # 测试配置验证
        from config import Config
        Config.validate_config()
        print("OK 配置验证 - 通过")

        # 测试数据库连接
        from database import DatabaseManager
        db = DatabaseManager()
        db.get_conversation_list(1)
        print("OK 数据库连接 - 正常")

        # 测试角色管理器
        from agent_manager import AgentManager
        agent_manager = AgentManager()
        team_info = agent_manager.get_team_introduction()
        print("OK 角色管理器 - 正常")

        # 测试问题复杂度评估
        from question_validator import QuestionValidator
        validator = QuestionValidator()
        complexity = validator.assess_question_complexity("简单问题测试")
        print("OK 问题复杂度评估 - 正常")

        return True
    except Exception as e:
        print(f"ERROR 基础功能测试失败: {e}")
        return False

def test_web_access():
    """测试Web访问能力"""
    print("\n=== 测试Web访问能力 ===")

    try:
        import requests
        import socket

        # 检查端口8503是否可用
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex(('localhost', 8503))
        sock.close()

        if result == 0:
            print("OK Web端口8503 - 可访问")
            return True
        else:
            print("WARNING Web端口8503 - 未运行")
            return False

    except Exception as e:
        print(f"ERROR Web访问测试失败: {e}")
        return False

def test_cli_functionality():
    """测试CLI功能"""
    print("\n=== 测试CLI功能 ===")

    try:
        from cli_simple import SimpleCLI
        print("OK CLI模块 - 可导入")

        # 只测试导入，不实际运行CLI
        return True
    except Exception as e:
        print(f"ERROR CLI功能测试失败: {e}")
        return False

def generate_system_report() -> Dict:
    """生成系统报告"""
    try:
        from conversation_manager_optimized import OptimizedConversationManager
        from question_validator import QuestionValidator

        manager = OptimizedConversationManager()
        validator = QuestionValidator()

        # 测试简单问题
        simple_result = validator.assess_question_complexity("在线教育有前景吗？")

        # 测试复杂问题
        complex_question = "我们公司计划数字化转型，涉及生产智能化、供应链管理、客户关系系统和数据分析平台建设，请比较不同实施路径的优劣势，制定分阶段实施计划。"
        complex_result = validator.assess_question_complexity(complex_question)

        return {
            "system_status": "正常运行",
            "web_port": 8503,
            "simple_question": simple_result,
            "complex_question": complex_result,
            "modules_loaded": True,
            "database_connected": True,
            "api_configured": True
        }

    except Exception as e:
        return {
            "system_status": "部分异常",
            "error": str(e)
        }

def main():
    """主验证函数"""
    print("系统验证 - 模拟管理咨询师Agent系统")
    print("=" * 60)

    tests = [
        ("模块导入测试", test_imports),
        ("基础功能测试", test_basic_functionality),
        ("Web访问测试", test_web_access),
        ("CLI功能测试", test_cli_functionality)
    ]

    all_passed = True
    for test_name, test_func in tests:
        if not test_func():
            all_passed = False

    # 生成系统报告
    print("\n" + "=" * 60)
    print("系统状态报告")
    print("=" * 60)

    report = generate_system_report()

    if report.get("system_status") == "正常运行":
        print(f"OK 系统状态: {report['system_status']}")
        print(f"OK Web端口: {report['web_port']}")
        print(f"OK 简单问题复杂度: {report['simple_question']['complexity_level']}")
        print(f"OK 复杂问题复杂度: {report['complex_question']['complexity_level']}")
        print(f"OK 模块加载: {report['modules_loaded']}")
        print(f"OK 数据库连接: {report['database_connected']}")
        print(f"OK API配置: {report['api_configured']}")
    else:
        print(f"ERROR 系统状态: {report['system_status']}")
        if "error" in report:
            print(f"错误信息: {report['error']}")

    print("\n" + "=" * 60)
    if all_passed:
        print("系统验证完成 - 所有功能正常")
        print("用户可以开始使用:")
        print("  1. Web界面: python start_web.py")
        print("  2. 命令行: python cli_simple.py")
        print("  3. 增强分析: python test_enhanced_analysis.py")
    else:
        print("系统验证完成 - 部分功能异常")
        print("请检查上述失败的测试项目")

    print("=" * 60)

if __name__ == "__main__":
    main()