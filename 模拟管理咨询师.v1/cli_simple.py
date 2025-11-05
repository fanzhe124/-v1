#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
管理咨询师对话系统 - 简化命令行界面
提供在终端中直接运行的交互式对话功能
"""

import sys
import os
import argparse
from typing import List, Optional

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class SimpleCLI:
    """管理咨询师对话系统简化命令行界面"""

    def __init__(self):
        """初始化CLI界面"""
        self.conversation_manager = None
        self.current_conversation_id = None
        self.setup_system()

    def setup_system(self):
        """设置系统组件"""
        try:
            from conversation_manager_optimized import OptimizedConversationManager
            from config import Config

            # 验证配置
            Config.validate_config()

            # 初始化优化版对话管理器
            self.conversation_manager = OptimizedConversationManager()
            print("管理咨询师对话系统初始化成功")

            # 显示团队信息
            self.display_team_info()

        except Exception as e:
            print(f"系统初始化失败: {e}")
            sys.exit(1)

    def display_team_info(self):
        """显示咨询师团队信息"""
        print("\n" + "="*60)
        print("管理咨询师对话系统 - 命令行界面")
        print("="*60)

        try:
            from agent_manager import AgentManager
            agent_manager = AgentManager()
            team_info = agent_manager.get_team_introduction()
            print(team_info)
        except Exception as e:
            print(f"团队信息加载失败: {e}")

    def validate_api_connection(self) -> bool:
        """验证API连接"""
        print("\n验证API连接...")
        try:
            from glm_client import GLMClient
            client = GLMClient()
            if client.validate_api_connection():
                print("GLM API连接正常")
                return True
            else:
                print("GLM API连接失败")
                return False
        except Exception as e:
            print(f"API连接验证失败: {e}")
            return False

    def start_new_conversation(self, question: str) -> bool:
        """开始新的对话"""
        if not question.strip():
            print("问题不能为空")
            return False

        print(f"\n开始分析: {question}")
        print("-" * 60)

        try:
            # 运行对话（支持流式输出）
            def stream_callback(text):
                print(text, end='', flush=True)

            print(f"开始讨论: {question}")
            print("-" * 60)

            results = self.conversation_manager.conduct_discussion(question, stream_callback)

            # 保存对话ID
            self.current_conversation_id = self.conversation_manager.current_conversation_id

            print("\n" + "=" * 60)
            print("讨论完成！")
            self.display_conversation_results(results)

            return True

        except Exception as e:
            print(f"对话执行失败: {e}")
            return False

    def display_conversation_results(self, results: List[dict]):
        """显示对话结果"""
        for i, result in enumerate(results, 1):
            if result['role'] == 'system':
                print(f"\n**{result['agent_name']}**")
                print("=" * 40)
                print(result['content'])
                print("=" * 40)
            else:
                print(f"\n**{result['agent_name']}** ({result.get('role_id', 'N/A')})")
                print("-" * 40)
                print(result['content'])
                print()

    def interactive_mode(self):
        """交互式对话模式"""
        print("\n进入交互式对话模式")
        print("输入 'help' 查看可用命令，输入 'quit' 退出")
        print("=" * 60)

        while True:
            try:
                user_input = input("\n请输入您的问题或命令: ").strip()

                if not user_input:
                    continue

                # 处理命令
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n感谢使用管理咨询师对话系统！")
                    break

                elif user_input.lower() == 'help':
                    self.show_help()

                elif user_input.lower() == 'status':
                    self.show_status()

                elif user_input.lower() == 'team':
                    self.display_team_info()

                else:
                    # 作为问题处理
                    if self.current_conversation_id:
                        print("(继续当前对话)")
                        self.continue_conversation(user_input)
                    else:
                        print("(开始新对话)")
                        self.start_new_conversation(user_input)

            except KeyboardInterrupt:
                print("\n\n程序被中断，再见！")
                break
            except EOFError:
                print("\n\n输入结束，再见！")
                break

    def continue_conversation(self, question: str):
        """继续对话（支持流式输出）"""
        print(f"\n继续对话: {question}")
        print("-" * 60)

        try:
            # 定义流式输出回调
            def stream_callback(text):
                print(text, end='', flush=True)

            # 运行继续对话（流式输出）
            results = self.conversation_manager.continue_conversation(
                self.current_conversation_id, question, stream_callback
            )

            # 显示结构化结果
            print("\n" + "=" * 60)
            print("继续对话完成！")
            self.display_conversation_results(results)

        except Exception as e:
            print(f"继续对话失败: {e}")
            import traceback
            traceback.print_exc()

    def show_help(self):
        """显示帮助信息"""
        print("\n可用命令:")
        print("=" * 30)
        print("help              - 显示此帮助信息")
        print("status            - 显示系统状态")
        print("team              - 显示咨询师团队信息")
        print("quit/exit/q       - 退出程序")
        print("\n直接输入文本将作为问题进行处理")

    def show_status(self):
        """显示系统状态"""
        print(f"\n系统状态:")
        print("=" * 20)
        print(f"当前对话ID: {self.current_conversation_id or '无'}")

        # API连接状态
        api_status = "正常" if self.validate_api_connection() else "异常"
        print(f"API连接状态: {api_status}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="管理咨询师对话系统 - 命令行界面",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python cli_simple.py                     # 交互式模式
  python cli_simple.py -q "市场分析问题"    # 直接提问模式
  python cli_simple.py --check              # 检查系统状态
        """
    )

    parser.add_argument('-q', '--question', help='直接提问模式')
    parser.add_argument('--check', action='store_true', help='检查系统状态')

    args = parser.parse_args()

    # 初始化CLI系统
    cli = SimpleCLI()

    # 验证API连接
    if not cli.validate_api_connection():
        print("API连接失败，程序退出")
        sys.exit(1)

    # 处理命令行参数
    if args.check:
        cli.show_status()
        return

    elif args.question:
        # 直接提问模式
        success = cli.start_new_conversation(args.question)
        if success:
            print(f"\n对话ID: {cli.current_conversation_id}")
        return

    else:
        # 交互式模式
        cli.interactive_mode()

if __name__ == "__main__":
    main()