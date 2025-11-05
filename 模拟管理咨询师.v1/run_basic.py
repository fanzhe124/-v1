#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模拟管理咨询师Agent项目启动脚本 - 基础版本
"""

import os
import sys
import subprocess

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("错误：需要Python 3.8或更高版本")
        print(f"当前版本：{sys.version}")
        return False
    print(f"Python版本检查通过：{sys.version.split()[0]}")
    return True

def check_basic_dependencies():
    """检查基础依赖包"""
    required_packages = [
        'streamlit',
        'zhipuai',
        'pandas',
        'numpy',
        'plotly',
        'python-dotenv'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            if package == 'python-dotenv':
                __import__('dotenv')
            else:
                __import__(package.replace('-', '_'))
            print(f"{package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"{package} 未安装")

    if missing_packages:
        print(f"\n请安装缺失的依赖包：")
        print(f"pip install {' '.join(missing_packages)}")
        return False

    print("基础依赖包检查通过")
    return True

def check_basic_project_structure():
    """检查基础项目结构"""
    required_dirs = ['agents', 'prompts', 'data', 'conversations']
    required_files = [
        'config.py',
        'database.py',
        'glm_client.py',
        'agent_manager.py',
        'conversation_manager.py',
        'main.py'
    ]

    print("检查基础项目结构：")
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"  目录 {directory}/ 存在")
        else:
            print(f"  目录 {directory}/ 不存在")
            return False

    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  文件 {file_path} 存在")
        else:
            print(f"  文件 {file_path} 不存在")
            return False

    print("基础项目结构检查通过")
    return True

def check_env_file():
    """检查环境变量文件"""
    env_file = '.env'
    env_example = '.env.example'

    if not os.path.exists(env_file):
        if os.path.exists(env_example):
            print("  未找到.env文件，但发现.env.example")
            print("  请复制.env.example为.env并配置你的GLM API Key")
            print("  命令：cp .env.example .env")
            return False
        else:
            print("  未找到环境变量配置文件")
            return False

    # 检查API Key
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv('GLM_API_KEY')
    if not api_key or api_key == 'your_glm_api_key_here':
        print("  未配置GLM API Key")
        print("  请在.env文件中设置正确的GLM_API_KEY")
        return False

    print("环境变量配置检查通过")
    return True

def run_basic_application():
    """运行基础应用程序"""
    print("\n启动管理咨询师对话系统（基础版本）...")
    print("=" * 50)

    # 尝试的端口列表
    ports_to_try = [8502, 8503, 8504, 8505, 8506]

    for port in ports_to_try:
        try:
            print(f"尝试启动Web界面，端口: {port}")
            # 临时修改main.py以使用基础conversation_manager
            # 使用subprocess运行streamlit
            subprocess.run([
                sys.executable, '-m', 'streamlit', 'run', 'main.py',
                '--server.port', str(port),
                '--server.address', 'localhost',
                '--browser.gatherUsageStats', 'false'
            ], check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"端口 {port} 启动失败")
            if "Address already in use" in str(e) or "Port is already in use" in str(e):
                print(f"端口 {port} 已被占用，尝试下一个端口...")
                continue
            else:
                print(f"启动失败: {e}")
                print("请检查系统环境或手动启动:")
                print("streamlit run main.py --server.port <可用端口>")
                return False
        except KeyboardInterrupt:
            print("\n程序已停止")
            return True

    print("所有尝试的端口都被占用，请手动指定端口:")
    print("streamlit run main.py --server.port <可用端口>")
    return False

def main():
    """主函数"""
    print("基础版本系统环境检查")
    print("=" * 30)

    # 执行所有检查
    checks = [
        ("Python版本", check_python_version),
        ("基础依赖包", check_basic_dependencies),
        ("基础项目结构", check_basic_project_structure),
        ("环境变量", check_env_file)
    ]

    all_passed = True
    for check_name, check_func in checks:
        print(f"\n检查{check_name}：")
        if not check_func():
            all_passed = False

    if not all_passed:
        print("\n环境检查失败，请修复上述问题后重试")
        return

    print("\n所有检查通过，准备启动基础应用")
    print("注意：智能增强功能暂时禁用，使用基础对话模式")
    run_basic_application()

if __name__ == "__main__":
    main()