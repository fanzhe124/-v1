@echo off
chcp 65001 >nul
cd /d "%~dp0"

if "%1"=="" (
    echo 使用方法: ask.bat "您的问题"
    echo 示例: ask.bat "我们是否应该进入新市场？"
    echo.
    echo 功能特点:
    echo - 智能四层深度思考分析
    echo - 实时网络数据搜索
    echo - 本地知识库学习
    echo - 风险智能评估
    echo - 专业建议生成
    echo - 可视化图表分析
    echo.
    pause
    exit /b 1
)

echo ========================================
echo        智能管理咨询师系统 V3.0
echo ========================================
echo 正在分析: %1
echo.

python cli_simple.py -q "%1"