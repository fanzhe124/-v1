# 简化提问命令 - PowerShell版本
# 使用方法: .\ask.ps1 "您的问题"

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$Question
)

Write-Host "正在咨询: $Question" -ForegroundColor Yellow
Write-Host ""

# 切换到脚本目录并执行
Set-Location $PSScriptRoot
python cli_simple.py -q $Question