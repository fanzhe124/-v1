# 模拟管理咨询师Agent系统 - 使用指南

## 系统概述

这是一个基于GLM-4.6模型的多智能体管理咨询对话系统，能够模拟3位具有不同专业背景的咨询师进行协作分析，为商业问题提供专业的咨询建议。系统具备智能问题复杂度评估、深度分析验证和多次对话能力。

## 核心功能

### ✅ 已完成功能

1. **多角色智能对话系统**
   - 项目经理（38岁，10年经验）
   - 高级顾问（32岁，5年经验）
   - 咨询师（29岁，3年经验）

2. **智能问题复杂度评估**
   - 自动识别问题复杂度（简单/中等/复杂）
   - 维度识别（市场、财务、运营、技术、战略、人力资源）
   - 增强分析模式自动启用

3. **深度分析验证系统**
   - 针对复杂问题的多轮验证
   - 专业的分析框架和验证问题
   - 综合验证结论生成

4. **多次对话支持**
   - 继续对话功能
   - 上下文保持和分析深化
   - 追加结论更新

5. **实时流式输出**
   - 角色思考过程实时显示
   - 推理步骤可视化
   - 响应时间监控

6. **进度跟踪系统**
   - 实时进度条显示
   - 智能时间估算
   - 任务状态监控

7. **双重界面支持**
   - Web界面（Streamlit）- 端口8503
   - 命令行界面

## 启动方式

### Web界面

#### 方式1：自动启动脚本
```bash
python start_web.py
```
- 自动检测可用端口（8502-8505）
- 访问地址：http://localhost:8503（或检测到的可用端口）

#### 方式2：完整环境检查
```bash
python run.py
```
- 执行完整的环境检查
- 尝试多个端口启动

#### 方式3：直接启动Streamlit
```bash
streamlit run main.py --server.port 8503
```
- 直接指定端口启动
- 访问地址：http://localhost:8503

**注意**：Web界面支持实时流式输出和进度显示

### 命令行界面
```bash
# 交互式模式
python cli_simple.py

# 直接提问模式
python cli_simple.py -q "您的问题"

# 系统检查
python cli_simple.py --check
```

## 测试功能

### 流式输出测试
```bash
python test_streaming.py
```

### 进度跟踪测试
```bash
python test_progress.py
```

### 增强分析测试
```bash
python test_enhanced_analysis.py
```

### 多次对话测试
```bash
# 第一次对话
python cli_simple.py -q "在线教育市场的主要机遇"

# 继续对话（在交互模式下）
python cli_simple.py
# 然后输入追加问题
```

## 技术架构

- **后端**: Python + Streamlit
- **AI模型**: GLM-4.6 (智谱AI)
- **数据库**: SQLite
- **配置管理**: Python-dotenv

## 项目结构

```
模拟管理咨询师/
├── main.py                     # Web界面主程序
├── cli_simple.py              # 命令行界面
├── run.py                     # 完整环境检查启动脚本
├── start_web.py               # Web界面快速启动脚本
├── conversation_manager_optimized.py  # 优化对话管理器
├── progress_tracker.py        # 进度跟踪系统
├── question_validator.py      # 问题复杂度评估系统
├── glm_client.py              # GLM API客户端
├── agent_manager.py           # 角色管理器
├── database.py                # 数据库管理
├── config.py                  # 配置管理
├── agents/                    # 角色配置目录
├── prompts/                   # 提示词模板
├── data/                      # 数据存储
├── conversations/             # 对话历史
├── knowledge/                 # 知识库
├── test_streaming.py          # 流式输出测试
├── test_progress.py           # 进度跟踪测试
├── test_enhanced_analysis.py  # 增强分析测试
├── SYSTEM_GUIDE.md            # 系统使用指南
├── README.md                  # 项目说明
└── CLAUDE.md                  # 开发需求文档
```

## 环境要求

- Python 3.8+
- GLM API Key
- 依赖包：
  - streamlit
  - zhipuai
  - pandas
  - numpy
  - plotly
  - python-dotenv

## 开发状态

系统已完成所有核心功能开发和优化：

### 第一阶段优化 ✅
- ✅ Phase 1: Web界面启动修复
- ✅ Phase 2: 角色推理步骤流式输出
- ✅ Phase 3: 实时进度反馈系统
- ✅ Phase 4: 项目文档清理

### 第二阶段优化 ✅
- ✅ 多次对话功能修复（继续对话支持）
- ✅ 智能问题复杂度评估和验证系统
- ✅ 增强分析模式（针对复杂问题）
- ✅ 深度分析和验证机制
- ✅ Web界面启动问题修复（端口8503）

## 最新特性

### 🧠 智能问题分析
- 自动识别问题复杂度等级
- 智能维度识别（市场、财务、运营等）
- 根据复杂度自动选择分析深度

### 🔍 深度验证模式
- 针对复杂问题的多轮验证
- 专业分析框架应用
- 验证问题自动生成

### 💬 多次对话支持
- 上下文保持的继续对话
- 分析深化和结论更新
- 流式输出的追加分析

### 📊 增强进度跟踪
- 实时显示分析复杂度
- 预估剩余时间更准确
- 分析类型明确标识

## 联系方式

如有问题或建议，请查看项目文档或提交issue。