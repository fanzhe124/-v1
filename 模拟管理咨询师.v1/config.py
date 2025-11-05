import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """项目配置类"""

    # API配置
    GLM_API_KEY = os.getenv("GLM_API_KEY", "")
    GLM_MODEL = "glm-4.6"  # 使用GLM-4.6作为主力模型

    # 数据库配置
    DATABASE_PATH = "conversations/conversations.db"

    # 目录配置
    AGENTS_DIR = "agents"
    PROMPTS_DIR = "prompts"
    DATA_DIR = "data"
    CONVERSATIONS_DIR = "conversations"
    KNOWLEDGE_DIR = "knowledge"

    # 对话配置
    MAX_CONVERSATION_ROUNDS = 10  # 最大对话轮数
    RESPONSE_TIMEOUT = 30  # API响应超时时间（秒）

    # 角色配置 - 第二阶段更新
    ROLES = {
        "manager": "Manager",
        "senior_consultant": "Senior Consultant",
        "consultant": "Consultant"
    }

    # 角色短名映射
    ROLE_SHORT_NAMES = {
        "manager": "PM",
        "senior_consultant": "SC",
        "consultant": "C"
    }

    # 第二阶段讨论流程配置
    DISCUSSION_STATES = {
        "S0_QUESTION": "question",
        "S1_STANCE": "stance",
        "S2_SPLIT": "split",
        "S3_SOURCE": "source",
        "S4_SOLUTION": "solution",
        "S5_STORYLINE": "storyline"
    }

    # 分析卡片配置
    ANALYSIS_CARDS = {
        "BOUNDARY": "定界卡",
        "MECE": "拆骨卡",
        "DATA_MAP": "数补卡",
        "HYPOTHESIS": "立论卡",
        "STORYLINE": "故事卡",
        "DRIFT": "漂移卡"
    }

    # 问题类型配置
    PROBLEM_TYPES = [
        "增长战略",
        "市场调查",
        "组织人力资源优化",
        "战略规划",
        "问题诊断",
        "通用问题"
    ]

    # Streamlit配置
    PAGE_TITLE = "管理咨询师对话系统"
    PAGE_LAYOUT = "wide"

    @classmethod
    def validate_config(cls):
        """验证配置完整性"""
        if not cls.GLM_API_KEY:
            raise ValueError("GLM_API_KEY 未配置，请在环境变量中设置")
        return True