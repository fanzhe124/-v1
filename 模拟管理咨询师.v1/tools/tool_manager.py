"""
工具管理器模块

提供智能工具选择和使用功能：
1. 工具自动选择
2. 工具执行管理
3. 结果集成
4. 工具性能监控
"""

import os
import json
import logging
import importlib
from typing import List, Dict, Any, Optional, Tuple, Type
from datetime import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ToolCategory(Enum):
    """工具类别"""
    DATA_ANALYSIS = "data_analysis"           # 数据分析
    MARKET_RESEARCH = "market_research"       # 市场调研
    FINANCIAL_ANALYSIS = "financial_analysis" # 财务分析
    COMPETITIVE_ANALYSIS = "competitive_analysis"  # 竞争分析
    VISUALIZATION = "visualization"           # 可视化
    TEXT_PROCESSING = "text_processing"       # 文本处理
    STATISTICAL_ANALYSIS = "statistical_analysis"  # 统计分析


class ToolStatus(Enum):
    """工具状态"""
    AVAILABLE = "available"      # 可用
    BUSY = "busy"               # 忙碌
    ERROR = "error"             # 错误
    MAINTENANCE = "maintenance"  # 维护中


@dataclass
class ToolCapability:
    """工具能力描述"""
    name: str
    description: str
    input_types: List[str]
    output_types: List[str]
    complexity: str
    execution_time_estimate: int  # 估计执行时间（秒）


@dataclass
class ToolExecution:
    """工具执行记录"""
    tool_name: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    execution_time: float
    success: bool
    error_message: Optional[str]
    timestamp: str


class BaseTool(ABC):
    """工具基类"""

    def __init__(self, name: str, category: ToolCategory):
        self.name = name
        self.category = category
        self.status = ToolStatus.AVAILABLE
        self.capabilities = []
        self.execution_history = []

    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行工具

        Args:
            input_data: 输入数据

        Returns:
            执行结果
        """
        pass

    @abstractmethod
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        验证输入数据

        Args:
            input_data: 输入数据

        Returns:
            是否有效
        """
        pass

    def get_capabilities(self) -> List[ToolCapability]:
        """获取工具能力"""
        return self.capabilities

    def get_status(self) -> ToolStatus:
        """获取工具状态"""
        return self.status

    def add_execution_record(self, execution: ToolExecution):
        """添加执行记录"""
        self.execution_history.append(execution)


class DataAnalysisTool(BaseTool):
    """数据分析工具"""

    def __init__(self):
        super().__init__("data_analyzer", ToolCategory.DATA_ANALYSIS)
        self.capabilities = [
            ToolCapability(
                name="statistical_summary",
                description="计算数据的基本统计信息",
                input_types=["numeric_data", "categorical_data"],
                output_types=["summary_statistics", "charts"],
                complexity="medium",
                execution_time_estimate=5
            ),
            ToolCapability(
                name="correlation_analysis",
                description="分析变量之间的相关性",
                input_types=["numeric_data"],
                output_types=["correlation_matrix", "heatmap"],
                complexity="medium",
                execution_time_estimate=8
            ),
            ToolCapability(
                name="trend_analysis",
                description="分析时间序列趋势",
                input_types=["time_series_data"],
                output_types=["trend_chart", "trend_statistics"],
                complexity="high",
                execution_time_estimate=12
            )
        ]

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据分析"""
        try:
            if not self.validate_input(input_data):
                raise ValueError("输入数据验证失败")

            start_time = datetime.now()
            self.status = ToolStatus.BUSY

            # 根据输入数据类型选择分析类型
            analysis_type = input_data.get("analysis_type", "statistical_summary")
            data = input_data.get("data", [])

            result = {}
            if analysis_type == "statistical_summary":
                result = self._perform_statistical_summary(data)
            elif analysis_type == "correlation_analysis":
                result = self._perform_correlation_analysis(data)
            elif analysis_type == "trend_analysis":
                result = self._perform_trend_analysis(data)

            execution_time = (datetime.now() - start_time).total_seconds()

            # 记录执行结果
            execution = ToolExecution(
                tool_name=self.name,
                input_data=input_data,
                output_data=result,
                execution_time=execution_time,
                success=True,
                error_message=None,
                timestamp=datetime.now().isoformat()
            )
            self.add_execution_record(execution)

            self.status = ToolStatus.AVAILABLE
            return result

        except Exception as e:
            self.status = ToolStatus.ERROR
            error_msg = f"数据分析工具执行失败: {str(e)}"
            logger.error(error_msg)

            execution = ToolExecution(
                tool_name=self.name,
                input_data=input_data,
                output_data={},
                execution_time=0,
                success=False,
                error_message=error_msg,
                timestamp=datetime.now().isoformat()
            )
            self.add_execution_record(execution)

            return {"error": error_msg}

    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """验证输入数据"""
        required_fields = ["data", "analysis_type"]
        return all(field in input_data for field in required_fields)

    def _perform_statistical_summary(self, data: List[Any]) -> Dict[str, Any]:
        """执行统计摘要分析"""
        try:
            import pandas as pd
            import numpy as np

            if not data:
                return {"error": "数据为空"}

            # 转换为DataFrame
            if isinstance(data, list) and len(data) > 0:
                if isinstance(data[0], dict):
                    df = pd.DataFrame(data)
                else:
                    df = pd.DataFrame({"values": data})
            else:
                df = pd.DataFrame(data)

            # 计算统计信息
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            summary = {}

            for col in numeric_columns:
                summary[col] = {
                    "count": int(df[col].count()),
                    "mean": float(df[col].mean()),
                    "std": float(df[col].std()),
                    "min": float(df[col].min()),
                    "max": float(df[col].max()),
                    "median": float(df[col].median()),
                    "q25": float(df[col].quantile(0.25)),
                    "q75": float(df[col].quantile(0.75))
                }

            # 分类变量统计
            categorical_columns = df.select_dtypes(include=['object']).columns
            for col in categorical_columns:
                value_counts = df[col].value_counts().to_dict()
                summary[col] = {
                    "type": "categorical",
                    "unique_count": len(value_counts),
                    "value_counts": {str(k): int(v) for k, v in value_counts.items()}
                }

            return {
                "analysis_type": "statistical_summary",
                "data_shape": df.shape,
                "summary_statistics": summary,
                "column_types": df.dtypes.astype(str).to_dict()
            }

        except Exception as e:
            return {"error": f"统计摘要分析失败: {str(e)}"}

    def _perform_correlation_analysis(self, data: List[Any]) -> Dict[str, Any]:
        """执行相关性分析"""
        try:
            import pandas as pd
            import numpy as np

            if not data:
                return {"error": "数据为空"}

            df = pd.DataFrame(data)
            numeric_df = df.select_dtypes(include=[np.number])

            if numeric_df.empty:
                return {"error": "没有数值数据可用于相关性分析"}

            # 计算相关系数矩阵
            correlation_matrix = numeric_df.corr()

            return {
                "analysis_type": "correlation_analysis",
                "correlation_matrix": correlation_matrix.round(3).to_dict(),
                "variables_analyzed": list(numeric_df.columns),
                "strong_correlations": self._find_strong_correlations(correlation_matrix)
            }

        except Exception as e:
            return {"error": f"相关性分析失败: {str(e)}"}

    def _perform_trend_analysis(self, data: List[Any]) -> Dict[str, Any]:
        """执行趋势分析"""
        try:
            import pandas as pd
            import numpy as np

            if not data:
                return {"error": "数据为空"}

            df = pd.DataFrame(data)

            # 检查是否有时间列
            time_columns = []
            for col in df.columns:
                if any(keyword in col.lower() for keyword in ['date', 'time', '时间', '日期']):
                    time_columns.append(col)

            if not time_columns:
                return {"error": "未找到时间列，无法进行趋势分析"}

            # 简单的趋势分析实现
            time_col = time_columns[0]
            numeric_columns = df.select_dtypes(include=[np.number]).columns

            trend_results = {}
            for col in numeric_columns:
                if col != time_col:
                    # 计算趋势（简单线性回归斜率）
                    x = np.arange(len(df))
                    y = df[col].values
                    slope = np.polyfit(x, y, 1)[0]

                    trend_direction = "上升" if slope > 0 else "下降" if slope < 0 else "平稳"
                    trend_strength = abs(slope)

                    trend_results[col] = {
                        "trend_direction": trend_direction,
                        "trend_strength": float(trend_strength),
                        "slope": float(slope)
                    }

            return {
                "analysis_type": "trend_analysis",
                "time_column": time_col,
                "trend_results": trend_results,
                "data_points": len(df)
            }

        except Exception as e:
            return {"error": f"趋势分析失败: {str(e)}"}

    def _find_strong_correlations(self, correlation_matrix: pd.DataFrame,
                                 threshold: float = 0.7) -> List[Dict[str, Any]]:
        """找出强相关性"""
        strong_correlations = []

        for i in range(len(correlation_matrix.columns)):
            for j in range(i + 1, len(correlation_matrix.columns)):
                corr_value = correlation_matrix.iloc[i, j]
                if abs(corr_value) >= threshold:
                    strong_correlations.append({
                        "variable1": correlation_matrix.columns[i],
                        "variable2": correlation_matrix.columns[j],
                        "correlation": float(corr_value),
                        "strength": "强正相关" if corr_value > 0 else "强负相关"
                    })

        return strong_correlations


class MarketResearchTool(BaseTool):
    """市场调研工具"""

    def __init__(self):
        super().__init__("market_researcher", ToolCategory.MARKET_RESEARCH)
        self.capabilities = [
            ToolCapability(
                name="competitor_analysis",
                description="分析竞争对手情况",
                input_types=["competitor_data", "market_data"],
                output_types=["competitor_profile", "market_position"],
                complexity="high",
                execution_time_estimate=15
            ),
            ToolCapability(
                name="market_sizing",
                description="估算市场规模",
                input_types=["market_data", "demographics"],
                output_types=["market_size_estimate", "growth_forecast"],
                complexity="medium",
                execution_time_estimate=10
            ),
            ToolCapability(
                name="customer_segmentation",
                description="客户细分分析",
                input_types=["customer_data", "behavior_data"],
                output_types=["segments", "segment_profiles"],
                complexity="high",
                execution_time_estimate=20
            )
        ]

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行市场调研"""
        try:
            if not self.validate_input(input_data):
                raise ValueError("输入数据验证失败")

            start_time = datetime.now()
            self.status = ToolStatus.BUSY

            research_type = input_data.get("research_type", "competitor_analysis")
            result = {}

            if research_type == "competitor_analysis":
                result = self._perform_competitor_analysis(input_data)
            elif research_type == "market_sizing":
                result = self._perform_market_sizing(input_data)
            elif research_type == "customer_segmentation":
                result = self._perform_customer_segmentation(input_data)

            execution_time = (datetime.now() - start_time).total_seconds()

            execution = ToolExecution(
                tool_name=self.name,
                input_data=input_data,
                output_data=result,
                execution_time=execution_time,
                success=True,
                error_message=None,
                timestamp=datetime.now().isoformat()
            )
            self.add_execution_record(execution)

            self.status = ToolStatus.AVAILABLE
            return result

        except Exception as e:
            self.status = ToolStatus.ERROR
            error_msg = f"市场调研工具执行失败: {str(e)}"
            logger.error(error_msg)

            execution = ToolExecution(
                tool_name=self.name,
                input_data=input_data,
                output_data={},
                execution_time=0,
                success=False,
                error_message=error_msg,
                timestamp=datetime.now().isoformat()
            )
            self.add_execution_record(execution)

            return {"error": error_msg}

    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """验证输入数据"""
        required_fields = ["research_type"]
        return all(field in input_data for field in required_fields)

    def _perform_competitor_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行竞争对手分析"""
        competitors = input_data.get("competitors", [])
        market_focus = input_data.get("market_focus", "")

        if not competitors:
            return {"error": "没有提供竞争对手数据"}

        analysis_results = []
        for competitor in competitors:
            # 简化的竞争对手分析
            analysis = {
                "name": competitor.get("name", "未知"),
                "strengths": competitor.get("strengths", []),
                "weaknesses": competitor.get("weaknesses", []),
                "market_position": competitor.get("market_position", "未知"),
                "key_products": competitor.get("key_products", []),
                "pricing_strategy": competitor.get("pricing_strategy", "未知"),
                "threat_level": self._assess_threat_level(competitor)
            }
            analysis_results.append(analysis)

        return {
            "analysis_type": "competitor_analysis",
            "market_focus": market_focus,
            "competitor_count": len(competitors),
            "competitor_analysis": analysis_results,
            "market_summary": self._generate_market_summary(analysis_results)
        }

    def _perform_market_sizing(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行市场规模估算"""
        try:
            target_population = input_data.get("target_population", 0)
            penetration_rate = input_data.get("penetration_rate", 0.1)
            avg_purchase_value = input_data.get("avg_purchase_value", 0)
            purchase_frequency = input_data.get("purchase_frequency", 1)

            if target_population <= 0:
                return {"error": "目标人口数据无效"}

            # TAM (总可用市场)
            tam = target_population * avg_purchase_value * purchase_frequency

            # SAM (可服务可用市场)
            sam = tam * penetration_rate

            # SOM (可获得服务市场)
            som = sam * 0.3  # 假设初期可获得30%的市场份额

            return {
                "analysis_type": "market_sizing",
                "market_sizing": {
                    "TAM": {
                        "value": tam,
                        "description": "总可用市场",
                        "currency": "人民币"
                    },
                    "SAM": {
                        "value": sam,
                        "description": "可服务可用市场",
                        "currency": "人民币"
                    },
                    "SOM": {
                        "value": som,
                        "description": "可获得服务市场",
                        "currency": "人民币"
                    }
                },
                "assumptions": {
                    "target_population": target_population,
                    "penetration_rate": penetration_rate,
                    "avg_purchase_value": avg_purchase_value,
                    "purchase_frequency": purchase_frequency
                }
            }

        except Exception as e:
            return {"error": f"市场规模估算失败: {str(e)}"}

    def _perform_customer_segmentation(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行客户细分分析"""
        customers = input_data.get("customers", [])

        if not customers:
            return {"error": "没有提供客户数据"}

        # 简化的客户细分逻辑
        segments = {
            "高价值客户": {
                "criteria": "购买频率高且消费金额大",
                "count": 0,
                "characteristics": ["品牌忠诚度高", "价格敏感度低", "服务质量要求高"]
            },
            "价值潜力客户": {
                "criteria": "消费频率中等但有增长潜力",
                "count": 0,
                "characteristics": ["对新服务感兴趣", "价格敏感", "容易转换品牌"]
            },
            "基础客户": {
                "criteria": "消费频率和金额较低",
                "count": 0,
                "characteristics": ["价格敏感度高", "品牌忠诚度低", "促销驱动"]
            }
        }

        # 模拟客户分配（实际应用中需要更复杂的算法）
        total_customers = len(customers)
        segments["高价值客户"]["count"] = int(total_customers * 0.2)
        segments["价值潜力客户"]["count"] = int(total_customers * 0.3)
        segments["基础客户"]["count"] = total_customers - segments["高价值客户"]["count"] - segments["价值潜力客户"]["count"]

        return {
            "analysis_type": "customer_segmentation",
            "total_customers": total_customers,
            "segments": segments,
            "segmentation_insights": [
                "高价值客户贡献了大部分收入，需要重点维护",
                "价值潜力客户是增长的关键，需要提升转化策略",
                "基础客户需要通过促销活动提升活跃度"
            ]
        }

    def _assess_threat_level(self, competitor: Dict[str, Any]) -> str:
        """评估竞争威胁等级"""
        market_position = competitor.get("market_position", "")
        strengths = competitor.get("strengths", [])

        if "领导者" in market_position or len(strengths) > 3:
            return "高"
        elif "挑战者" in market_position or len(strengths) > 1:
            return "中"
        else:
            return "低"

    def _generate_market_summary(self, competitor_analysis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成市场摘要"""
        total_competitors = len(competitor_analysis)
        high_threat_count = sum(1 for c in competitor_analysis if c["threat_level"] == "高")

        return {
            "competitive_intensity": "激烈" if high_threat_count > total_competitors * 0.5 else "中等",
            "market_maturity": "成熟" if total_competitors > 5 else "成长",
            "key_success_factors": ["产品差异化", "客户服务", "品牌建设", "价格竞争力"]
        }


class ToolManager:
    """工具管理器"""

    def __init__(self):
        """初始化工具管理器"""
        self.tools: Dict[str, BaseTool] = {}
        self.tool_registry = {}
        self.execution_history = []
        self._initialize_tools()

    def _initialize_tools(self):
        """初始化工具"""
        try:
            # 注册内置工具
            self.register_tool(DataAnalysisTool())
            self.register_tool(MarketResearchTool())

            logger.info(f"工具管理器初始化完成，加载了 {len(self.tools)} 个工具")

        except Exception as e:
            logger.error(f"工具初始化失败: {str(e)}")

    def register_tool(self, tool: BaseTool):
        """注册工具"""
        self.tools[tool.name] = tool
        self.tool_registry[tool.category.value] = self.tool_registry.get(tool.category.value, [])
        self.tool_registry[tool.category.value].append(tool.name)

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """获取可用工具列表"""
        available_tools = []

        for tool_name, tool in self.tools.items():
            if tool.status == ToolStatus.AVAILABLE:
                tool_info = {
                    "name": tool_name,
                    "category": tool.category.value,
                    "status": tool.status.value,
                    "capabilities": [
                        {
                            "name": cap.name,
                            "description": cap.description,
                            "complexity": cap.complexity,
                            "execution_time": cap.execution_time_estimate
                        }
                        for cap in tool.get_capabilities()
                    ]
                }
                available_tools.append(tool_info)

        return available_tools

    def select_tool_for_task(self, task_description: str,
                           task_type: str = None) -> Optional[BaseTool]:
        """
        为任务选择合适的工具

        Args:
            task_description: 任务描述
            task_type: 任务类型（可选）

        Returns:
            选择的工具
        """
        try:
            # 根据任务类型选择
            if task_type:
                tools_in_category = self.tool_registry.get(task_type, [])
                if tools_in_category:
                    # 选择第一个可用的工具
                    for tool_name in tools_in_category:
                        tool = self.tools.get(tool_name)
                        if tool and tool.status == ToolStatus.AVAILABLE:
                            return tool

            # 根据任务描述选择
            task_lower = task_description.lower()

            # 关键词匹配
            keyword_mappings = {
                "数据": [ToolCategory.DATA_ANALYSIS],
                "分析": [ToolCategory.DATA_ANALYSIS, ToolCategory.STATISTICAL_ANALYSIS],
                "市场": [ToolCategory.MARKET_RESEARCH],
                "竞争": [ToolCategory.COMPETITIVE_ANALYSIS],
                "财务": [ToolCategory.FINANCIAL_ANALYSIS],
                "图表": [ToolCategory.VISUALIZATION]
            }

            for keyword, categories in keyword_mappings.items():
                if keyword in task_lower:
                    for category in categories:
                        tools_in_category = self.tool_registry.get(category.value, [])
                        for tool_name in tools_in_category:
                            tool = self.tools.get(tool_name)
                            if tool and tool.status == ToolStatus.AVAILABLE:
                                return tool

            # 如果没有找到合适的工具，返回第一个可用工具
            for tool in self.tools.values():
                if tool.status == ToolStatus.AVAILABLE:
                    return tool

            return None

        except Exception as e:
            logger.error(f"工具选择失败: {str(e)}")
            return None

    def execute_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行工具

        Args:
            tool_name: 工具名称
            input_data: 输入数据

        Returns:
            执行结果
        """
        try:
            tool = self.tools.get(tool_name)
            if not tool:
                return {"error": f"工具 '{tool_name}' 不存在"}

            if tool.status != ToolStatus.AVAILABLE:
                return {"error": f"工具 '{tool_name}' 当前不可用，状态: {tool.status.value}"}

            result = tool.execute(input_data)

            # 记录执行历史
            self.execution_history.append({
                "tool_name": tool_name,
                "input_data": input_data,
                "result": result,
                "timestamp": datetime.now().isoformat()
            })

            return result

        except Exception as e:
            error_msg = f"工具执行失败: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}

    def get_tool_status(self) -> Dict[str, Any]:
        """获取工具状态"""
        status_summary = {}

        for tool_name, tool in self.tools.items():
            status_summary[tool_name] = {
                "status": tool.status.value,
                "category": tool.category.value,
                "execution_count": len(tool.execution_history),
                "last_execution": tool.execution_history[-1].timestamp if tool.execution_history else None
            }

        return {
            "total_tools": len(self.tools),
            "available_tools": len([t for t in self.tools.values() if t.status == ToolStatus.AVAILABLE]),
            "tool_status": status_summary,
            "total_executions": len(self.execution_history)
        }

    def suggest_tools_for_context(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        基于上下文推荐工具

        Args:
            context: 上下文信息

        Returns:
            推荐的工具列表
        """
        try:
            project_type = context.get("project_type", "")
            industry = context.get("industry", "")
            task_description = context.get("task_description", "")

            suggestions = []

            # 基于项目类型推荐
            if any(keyword in project_type.lower() for keyword in ["数据", "分析", "调研"]):
                tool = self.select_tool_for_task(task_description, ToolCategory.DATA_ANALYSIS.value)
                if tool:
                    suggestions.append({
                        "tool_name": tool.name,
                        "reason": "项目涉及数据分析工作",
                        "confidence": 0.8
                    })

            if any(keyword in project_type.lower() for keyword in ["市场", "竞争", "客户"]):
                tool = self.select_tool_for_task(task_description, ToolCategory.MARKET_RESEARCH.value)
                if tool:
                    suggestions.append({
                        "tool_name": tool.name,
                        "reason": "项目涉及市场调研工作",
                        "confidence": 0.9
                    })

            # 去重并按置信度排序
            unique_suggestions = []
            seen_tools = set()
            for suggestion in suggestions:
                if suggestion["tool_name"] not in seen_tools:
                    unique_suggestions.append(suggestion)
                    seen_tools.add(suggestion["tool_name"])

            unique_suggestions.sort(key=lambda x: x["confidence"], reverse=True)

            return unique_suggestions[:3]  # 返回前3个推荐

        except Exception as e:
            logger.error(f"工具推荐失败: {str(e)}")
            return []


if __name__ == "__main__":
    # 测试工具管理器
    try:
        tool_manager = ToolManager()

        # 测试可用工具
        available_tools = tool_manager.get_available_tools()
        print(f"可用工具数量: {len(available_tools)}")

        # 测试工具选择
        selected_tool = tool_manager.select_tool_for_task("分析销售数据的趋势")
        if selected_tool:
            print(f"选择的工具: {selected_tool.name}")

            # 测试工具执行
            test_input = {
                "analysis_type": "statistical_summary",
                "data": [
                    {"sales": 100, "profit": 20},
                    {"sales": 150, "profit": 35},
                    {"sales": 120, "profit": 28},
                    {"sales": 180, "profit": 42}
                ]
            }

            result = tool_manager.execute_tool(selected_tool.name, test_input)
            print("执行结果:")
            print(json.dumps(result, indent=2, ensure_ascii=False))

        # 测试工具状态
        status = tool_manager.get_tool_status()
        print(f"\n工具状态: {json.dumps(status, indent=2, ensure_ascii=False)}")

        # 测试工具推荐
        context = {
            "project_type": "市场分析",
            "industry": "消费品",
            "task_description": "分析竞争对手情况"
        }
        suggestions = tool_manager.suggest_tools_for_context(context)
        print(f"\n工具推荐: {json.dumps(suggestions, indent=2, ensure_ascii=False)}")

    except Exception as e:
        print(f"测试失败: {str(e)}")