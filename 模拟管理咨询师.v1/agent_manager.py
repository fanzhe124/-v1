import json
import os
from typing import Dict, List, Optional
from config import Config

class Agent:
    """咨询师角色类"""

    def __init__(self, agent_config: Dict):
        """初始化咨询师角色"""
        self.role_id = agent_config['role_id']
        self.role_name = agent_config['role_name']
        self.name = agent_config['personal_info']['name']
        self.age = agent_config['personal_info']['age']
        self.personality = agent_config['personality']
        self.background = agent_config['background']
        self.skills = agent_config['skills']
        self.responsibilities = agent_config['responsibilities']
        self.voice_characteristics = agent_config['voice_characteristics']

        # 第二阶段新增的6维度人设
        self.identity_stamp = agent_config.get('identity_stamp', '')
        self.knowledge_gps = agent_config.get('knowledge_gps', [])
        self.thinking_anchor = agent_config.get('thinking_anchor', {})
        self.tone_switch = agent_config.get('tone_switch', {})
        self.boundary_wall = agent_config.get('boundary_wall', [])
        self.memory_hook = agent_config.get('memory_hook', {})
        self.team_contract = agent_config.get('team_contract', {})

    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        # 基于身份戳构建基础提示词
        prompt = f"{self.identity_stamp}\n\n"

        # 添加知识坐标
        if self.knowledge_gps:
            prompt += "经验案例：\n"
            for i, gps in enumerate(self.knowledge_gps, 1):
                prompt += f"{i}. 场景：{gps['scenario']}\n"
                prompt += f"   任务：{gps['task']}\n"
                prompt += f"   方法：{gps['method']}\n"
                prompt += f"   结果：{gps['result']}\n\n"

        # 边界墙
        if self.boundary_wall:
            prompt += "边界约束：\n"
            for boundary in self.boundary_wall:
                prompt += f"- {boundary}\n"
            prompt += "\n"

        # 团队契约
        if self.team_contract:
            prompt += f"团队角色：{self.team_contract.get('role_in_team', '')}\n"
            prompt += f"输出格式：{self.team_contract.get('output_format', '')}\n\n"

        return prompt

    def get_thinking_process(self, problem_type: str) -> str:
        """根据问题类型获取思维锚点"""
        if problem_type in self.thinking_anchor:
            steps = self.thinking_anchor[problem_type].get('steps', [])
            return "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
        return ""

    def get_tone_style(self, trigger: str = None) -> Dict:
        """获取语言风格"""
        if trigger and trigger in self.tone_switch:
            return self.tone_switch[trigger]
        return self.tone_switch.get('default', {})

    def apply_memory_hook(self, user_input: str, last_conclusion: str = "") -> str:
        """应用记忆触发器"""
        for hook_type, hook_config in self.memory_hook.items():
            pattern = hook_config.get('pattern', '')
            template = hook_config.get('template', '')

            if hook_type == 'continue' and user_input.startswith('继续'):
                return template.replace('<Name>', self.name).replace('<结论>', last_conclusion)
            elif hook_type == 'challenge' and '质疑' in user_input or '不对' in user_input:
                return template.replace('<Name>', self.name)

        return ""

    def get_introduction(self) -> str:
        """获取角色介绍"""
        return (f"我是{self.name}，{self.age}岁，担任{self.role_name}。"
                f"我有{self.background['experience_years']}年的工作经验，"
                f"主要涉及{', '.join(self.background['industries'])}行业。")

class AgentManager:
    """咨询师角色管理器"""

    def __init__(self):
        """初始化角色管理器"""
        self.agents: Dict[str, Agent] = {}
        self._load_agents()

    def _load_agents(self):
        """加载所有咨询师配置"""
        agents_dir = Config.AGENTS_DIR
        if not os.path.exists(agents_dir):
            os.makedirs(agents_dir)
            return

        for filename in os.listdir(agents_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(agents_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        agent_config = json.load(f)
                        agent = Agent(agent_config)
                        self.agents[agent.role_id] = agent
                        print(f"已加载咨询师: {agent.name} ({agent.role_id})")
                except Exception as e:
                    print(f"加载咨询师配置失败 {filename}: {str(e)}")

    def get_agent(self, role_id: str) -> Optional[Agent]:
        """根据角色ID获取咨询师"""
        return self.agents.get(role_id)

    def get_all_agents(self) -> Dict[str, Agent]:
        """获取所有咨询师"""
        return self.agents

    def get_agent_config(self, role_id: str) -> Optional[Dict]:
        """获取咨询师配置"""
        agent = self.agents.get(role_id)
        if not agent:
            return None

        return {
            'role_id': agent.role_id,
            'role_name': agent.role_name,
            'display_name': agent.name,
            'system_prompt': agent.get_system_prompt(),
            'age': agent.age,
            'personality': agent.personality,
            'background': agent.background,
            'skills': agent.skills,
            'responsibilities': agent.responsibilities
        }

    def get_agent_names(self) -> List[str]:
        """获取所有咨询师名称列表"""
        return [agent.name for agent in self.agents.values()]

    def get_team_introduction(self) -> str:
        """获取团队介绍"""
        if not self.agents:
            return "暂无咨询师配置"

        introduction = "我们的咨询团队由以下专业人士组成：\n"
        for agent in self.agents.values():
            introduction += f"\n• {agent.get_introduction()}"
            introduction += f"\n  专长：{', '.join(agent.skills['core_competencies'][:3])}..."

        return introduction

    def validate_agents(self) -> bool:
        """验证咨询师配置是否完整"""
        required_roles = ['manager', 'senior_consultant', 'consultant']

        for role_id in required_roles:
            if role_id not in self.agents:
                print(f"缺少必需角色: {role_id}")
                return False

        return True

    def reload_agents(self):
        """重新加载咨询师配置"""
        self.agents.clear()
        self._load_agents()

# 角色对话顺序配置 - 第二阶段新角色
CONVERSATION_ORDER = [
    'manager',              # Manager首先发言，定义问题和分配任务
    'senior_consultant',    # Senior Consultant执行框架分析
    'consultant',           # Consultant提供数据支持和风险识别
    'manager'               # Manager总结并制定下一步OKR
]

def get_conversation_order() -> List[str]:
    """获取对话发言顺序"""
    return CONVERSATION_ORDER.copy()

def get_next_speaker(current_speaker: str) -> Optional[str]:
    """获取下一个发言者"""
    try:
        current_index = CONVERSATION_ORDER.index(current_speaker)
        if current_index < len(CONVERSATION_ORDER) - 1:
            return CONVERSATION_ORDER[current_index + 1]
        return None  # 对话结束
    except ValueError:
        return CONVERSATION_ORDER[0]  # 如果找不到，返回第一个发言者