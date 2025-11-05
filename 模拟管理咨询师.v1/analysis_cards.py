from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from config import Config

class AnalysisCard(ABC):
    """分析卡片基类"""

    def __init__(self, card_type: str):
        self.card_type = card_type
        self.config = self._load_card_config()

    @abstractmethod
    def _load_card_config(self) -> Dict:
        """加载卡片配置"""
        pass

    @abstractmethod
    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用分析卡片到当前讨论"""
        pass

    @abstractmethod
    def get_required_output(self) -> Dict:
        """获取卡片要求的输出格式"""
        pass

    @abstractmethod
    def validate_output(self, output: str) -> bool:
        """验证输出是否符合卡片要求"""
        pass

    def get_card_info(self) -> Dict:
        """获取卡片基本信息"""
        return {
            "card_type": self.card_type,
            "name": self.config.get("name", ""),
            "description": self.config.get("description", ""),
            "applicable_state": self.config.get("applicable_state", ""),
            "driver": self.config.get("driver", ""),
            "key_question": self.config.get("key_question", ""),
            "mnemonic": self.config.get("mnemonic", "")
        }

class BoundaryCard(AnalysisCard):
    """定界卡 - Problem Statement Card"""

    def __init__(self):
        super().__init__("BOUNDARY")

    def _load_card_config(self) -> Dict:
        return {
            "name": "定界卡",
            "description": "适用于S1定界，用于明确问题边界和成功标准",
            "applicable_state": "S1_STANCE",
            "driver": "PM",
            "key_question": "我们在解决谁的什么问题？",
            "mnemonic": "客户-指标-标尺-时钟",
            "required_elements": [
                "客户画像 (Who)",
                "痛点指标 (What)",
                "成功标准 (How much)",
                "时间盒 (When)"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用定界卡"""
        user_question = discussion_context.get("user_question", "")

        return {
            "card_guidance": f"""
请使用定界卡分析问题：{user_question}

核心问题：{self.config['key_question']}

必须输出以下四个要素：
1. 客户画像：要解决谁的问题？
2. 痛点指标：问题的具体表现和量化指标
3. 成功标准：解决到什么程度算成功？
4. 时间盒：什么时间内需要解决？

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【方向】请按照客户画像-痛点指标-成功标准-时间盒的结构输出",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "结构化陈述",
            "elements": self.config["required_elements"],
            "example": "【方向】客户：国内Top3电商企业；指标：复购率从15%提升到25%；标准：6个月内达成；时间：Q4结束前"
        }

    def validate_output(self, output: str) -> bool:
        """验证定界卡输出"""
        required_elements = self.config["required_elements"]
        for element in required_elements:
            if element not in output:
                return False
        return True

    def _get_validation_rules(self) -> List[str]:
        return [
            "必须明确指出目标客户群体",
            "必须有可量化的痛点指标",
            "必须有明确的成功标准",
            "必须有具体的时间限制"
        ]

class MECECard(AnalysisCard):
    """拆骨卡 - MECE Tree Card"""

    def __init__(self):
        super().__init__("MECE")

    def _load_card_config(self) -> Dict:
        return {
            "name": "拆骨卡",
            "description": "适用于S2拆骨，确保问题分解的MECE原则",
            "applicable_state": "S2_SPLIT",
            "driver": "SC",
            "key_question": "MECE 了吗？",
            "mnemonic": "同层互斥、下层穷尽",
            "required_elements": [
                "二级问题树",
                "RICE优先级矩阵",
                "关键路径识别"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用拆骨卡"""
        boundary_result = discussion_context.get("boundary_result", "")

        return {
            "card_guidance": f"""
基于定界结果：{boundary_result}

请使用拆骨卡进行MECE分解：
核心问题：{self.config['key_question']}

分解步骤：
1. 创建问题树（最多2级深度）
2. 确保同级问题相互独立
3. 确保下级问题完全覆盖上级
4. 使用RICE方法排序：Reach(影响范围)、Impact(影响程度)、Confidence(置信度)、Effort(投入精力)

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【框架】问题树结构 + RICE排序结果",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "文本化问题树 + 优先级矩阵",
            "elements": self.config["required_elements"],
            "example": "【框架】问题树：提升复购率→[产品优化、服务提升、营销改进]；RICE排序：产品优化(125分) > 服务提升(89分) > 营销改进(67分)"
        }

    def validate_output(self, output: str) -> bool:
        """验证拆骨卡输出"""
        return "问题树" in output and ("RICE" in output or "优先级" in output)

    def _get_validation_rules(self) -> List[str]:
        return [
            "问题分解必须符合MECE原则",
            "必须有明确的优先级排序",
            "问题树层级不超过2层",
            "每个分支都必须有量化指标"
        ]

class DataMapCard(AnalysisCard):
    """数补卡 - Data Map Card"""

    def __init__(self):
        super().__init__("DATA_MAP")

    def _load_card_config(self) -> Dict:
        return {
            "name": "数补卡",
            "description": "适用于S3补数，评估数据完整性和置信度",
            "applicable_state": "S3_SOURCE",
            "driver": "C",
            "key_question": "数据多少置信度？",
            "mnemonic": "一手>二手、置信<70% 降灯",
            "required_elements": [
                "数据包清单",
                "置信度评估",
                "缺口识别",
                "补采计划"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用数补卡"""
        mece_result = discussion_context.get("mece_result", "")

        return {
            "card_guidance": f"""
基于MECE分解结果：{mece_result}

请使用数补卡评估数据需求：
核心问题：{self.config['key_question']}

评估维度：
1. 数据来源：一手数据 > 二手数据
2. 置信度：≥90%绿灯，70-89%黄灯，<70%红灯
3. 可获取性：内部数据、公开数据、购买数据、调研数据
4. 成本估算：时间成本、金钱成本

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【事实/风险】数据清单 + 置信度% + 缺口补采方案",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "数据清单 + 置信度标注 + 风险提示",
            "elements": self.config["required_elements"],
            "example": "【事实/风险】用户行为数据(置信度85%，已有)，竞品价格数据(置信度60%，需购买)，市场调研数据(置信度70%，需实地调研)"
        }

    def validate_output(self, output: str) -> bool:
        """验证数补卡输出"""
        return "置信度" in output and ("%" in output or "缺口" in output)

    def _get_validation_rules(self) -> List[str]:
        return [
            "必须标注每个数据的置信度",
            "必须识别数据缺口",
            "必须提供补采方案和成本估算",
            "优先推荐内部和公开数据"
        ]

class HypothesisCard(AnalysisCard):
    """立论卡 - Hypothesis Board Card"""

    def __init__(self):
        super().__init__("HYPOTHESIS")

    def _load_card_config(self) -> Dict:
        return {
            "name": "立论卡",
            "description": "适用于S4立论，验证假设并形成解决方案",
            "applicable_state": "S4_SOLUTION",
            "driver": "SC",
            "key_question": "So What?",
            "mnemonic": "一假设一事实一判断",
            "required_elements": [
                "假设清单",
                "验证结果",
                "反证风险",
                "方案建议"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用立论卡"""
        data_result = discussion_context.get("data_result", "")

        return {
            "card_guidance": f"""
基于数据分析结果：{data_result}

请使用立论卡形成解决方案：
核心问题：{self.config['key_question']}

分析框架：
假设：我们认为XX是正确的
事实：数据显示XX支持/不支持假设
判断：因此我们认为XX应该/不应该做

必须识别反证风险：什么情况下我们的判断是错的？

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【框架】假设-事实-判断三栏表 + 反证风险",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "三栏分析表 + 风险提示",
            "elements": self.config["required_elements"],
            "example": "【框架】假设：产品优化能提升复购率；事实：数据显示改进包装后复购率提升18%；判断：建议优先投入产品优化；风险：效果可能是暂时的"
        }

    def validate_output(self, output: str) -> bool:
        """验证立论卡输出"""
        return ("假设" in output and "事实" in output and "判断" in output) or "风险" in output

    def _get_validation_rules(self) -> List[str]:
        return [
            "每个假设必须有事实支撑",
            "必须有明确的判断结论",
            "必须识别反证风险",
            "建议必须具备可操作性"
        ]

class StorylineCard(AnalysisCard):
    """故事卡 - Pyramid Storyline Card"""

    def __init__(self):
        super().__init__("STORYLINE")

    def _load_card_config(self) -> Dict:
        return {
            "name": "故事卡",
            "description": "适用于S5收口，构建金字塔故事线",
            "applicable_state": "S5_STORYLINE",
            "driver": "PM",
            "key_question": "1页storyline过关吗？",
            "mnemonic": "结论先行、上下对应",
            "required_elements": [
                "金字塔三层结构",
                "核心结论",
                "支撑论点",
                "行动OKR"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用故事卡"""
        hypothesis_result = discussion_context.get("hypothesis_result", "")

        return {
            "card_guidance": f"""
基于立论分析结果：{hypothesis_result}

请使用故事卡构建最终建议：
核心问题：{self.config['key_question']}

金字塔结构：
L1：核心结论（一句话总结）
L2：三个支撑论点
L3：每个论点的数据和事实支撑

必须包含具体的下一步OKR行动计划。

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【方向】金字塔3层结论 + 下一步OKR",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "金字塔故事 + 行动计划",
            "elements": self.config["required_elements"],
            "example": "【方向】L1：建议投入300万优化产品包装；L2：[提升18%复购率，ROI 1.5，执行风险可控]；OKR：Q1完成包装 redesign，目标复购率25%"
        }

    def validate_output(self, output: str) -> bool:
        """验证故事卡输出"""
        return ("L1" in output or "结论" in output) and ("OKR" in output or "行动" in output)

    def _get_validation_rules(self) -> List[str]:
        return [
            "必须有清晰的核心结论",
            "必须有至少3个支撑论点",
            "每个论点必须有数据支撑",
            "必须有具体的OKR行动计划"
        ]

class DriftCard(AnalysisCard):
    """漂移卡 - Boundary Drift Card"""

    def __init__(self):
        super().__init__("DRIFT")

    def _load_card_config(self) -> Dict:
        return {
            "name": "漂移卡",
            "description": "适用于任何状态，当边界漂移时使用",
            "applicable_state": "ANY",
            "driver": "谁发现谁喊",
            "key_question": "边界漂移了吗？",
            "mnemonic": "一漂移就回灰灯",
            "required_elements": [
                "漂移识别",
                "新边界定义",
                "原状态冻结"
            ]
        }

    def apply_card(self, discussion_context: Dict, current_state: str) -> Dict:
        """应用漂移卡"""
        drift_reason = discussion_context.get("drift_reason", "")

        return {
            "card_guidance": f"""
检测到边界漂移：{drift_reason}

请使用漂移卡重新定义问题：
核心问题：{self.config['key_question']}

处理流程：
1. 明确指出原边界哪里不对
2. 重新定义问题边界
3. 冻结当前分析状态
4. 回到S1定界重新开始

记忆口诀：{self.config['mnemonic']}
""",
            "output_format": "【方向】新边界说明书 + 原状态冻结点",
            "validation_rules": self._get_validation_rules()
        }

    def get_required_output(self) -> Dict:
        return {
            "format": "边界重定义 + 状态说明",
            "elements": self.config["required_elements"],
            "example": "【方向】新边界：专注提升Z世代复购率；冻结点：暂停全年龄段分析，重新聚焦18-25岁用户群体"
        }

    def validate_output(self, output: str) -> bool:
        """验证漂移卡输出"""
        return ("新边界" in output or "重新定义" in output) and ("冻结" in output or "暂停" in output)

    def _get_validation_rules(self) -> List[str]:
        return [
            "必须明确指出原边界的问题",
            "必须给出新的边界定义",
            "必须说明冻结的内容",
            "必须提出重新开始的计划"
        ]

class AnalysisCardManager:
    """分析卡片管理器"""

    def __init__(self):
        self.cards = {
            "BOUNDARY": BoundaryCard(),
            "MECE": MECECard(),
            "DATA_MAP": DataMapCard(),
            "HYPOTHESIS": HypothesisCard(),
            "STORYLINE": StorylineCard(),
            "DRIFT": DriftCard()
        }

    def get_card(self, card_type: str) -> Optional[AnalysisCard]:
        """获取指定类型的卡片"""
        return self.cards.get(card_type)

    def get_card_for_state(self, state: str) -> Optional[AnalysisCard]:
        """根据状态获取对应的卡片"""
        state_card_mapping = {
            "S1_STANCE": "BOUNDARY",
            "S2_SPLIT": "MECE",
            "S3_SOURCE": "DATA_MAP",
            "S4_SOLUTION": "HYPOTHESIS",
            "S5_STORYLINE": "STORYLINE"
        }

        card_type = state_card_mapping.get(state)
        if card_type:
            return self.cards.get(card_type)
        return None

    def get_all_cards(self) -> Dict[str, AnalysisCard]:
        """获取所有卡片"""
        return self.cards

    def get_card_summary(self) -> List[Dict]:
        """获取所有卡片摘要"""
        summary = []
        for card_type, card in self.cards.items():
            summary.append(card.get_card_info())
        return summary

# 全局卡片管理器实例
card_manager = AnalysisCardManager()