"""
可视化引擎模块

提供专业咨询图表和数据可视化功能：
1. 智能图表生成
2. 数据可视化
3. 咨询报告图表
4. 交互式图表
"""

import os
import json
import logging
import base64
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from io import BytesIO

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import seaborn as sns
from wordcloud import WordCloud

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class VisualizationEngine:
    """可视化引擎"""

    def __init__(self):
        """初始化可视化引擎"""
        self.chart_templates = self._initialize_chart_templates()
        self.color_schemes = self._initialize_color_schemes()
        self.output_dir = "./visualizations"
        os.makedirs(self.output_dir, exist_ok=True)

    def _initialize_chart_templates(self) -> Dict[str, Dict[str, Any]]:
        """初始化图表模板"""
        return {
            "swot_analysis": {
                "type": "quadrant",
                "title": "SWOT分析矩阵",
                "quadrants": [
                    {"name": "优势(S)", "position": "top_left", "color": "#2E7D32"},
                    {"name": "劣势(W)", "position": "top_right", "color": "#C62828"},
                    {"name": "机会(O)", "position": "bottom_left", "color": "#1565C0"},
                    {"name": "威胁(T)", "position": "bottom_right", "color": "#F57C00"}
                ]
            },
            "bcg_matrix": {
                "type": "quadrant",
                "title": "BCG矩阵",
                "x_axis": "相对市场份额",
                "y_axis": "市场增长率",
                "quadrants": [
                    {"name": "明星", "position": "top_left", "color": "#4CAF50"},
                    {"name": "现金牛", "position": "bottom_left", "color": "#2196F3"},
                    {"name": "问号", "position": "top_right", "color": "#FF9800"},
                    {"name": "瘦狗", "position": "bottom_right", "color": "#9E9E9E"}
                ]
            },
            "risk_matrix": {
                "type": "heatmap",
                "title": "风险矩阵",
                "x_axis": "影响程度",
                "y_axis": "发生概率",
                "color_scale": "RdYlGn_r"
            },
            "financial_dashboard": {
                "type": "dashboard",
                "title": "财务仪表板",
                "charts": ["revenue_trend", "profit_margin", "ratio_analysis"]
            }
        }

    def _initialize_color_schemes(self) -> Dict[str, List[str]]:
        """初始化配色方案"""
        return {
            "consulting": ["#2E7D32", "#1565C0", "#F57C00", "#C62828", "#6A1B9A"],
            "professional": ["#1E88E5", "#43A047", "#FB8C00", "#E53935", "#8E24AA"],
            "modern": ["#00ACC1", "#43A047", "#FDD835", "#FB8C00", "#5E35B1"],
            "conservative": ["#37474F", "#546E7A", "#607D8B", "#78909C", "#90A4AE"]
        }

    def generate_swot_analysis(self, swot_data: Dict[str, List[str]],
                             output_format: str = "png") -> Dict[str, Any]:
        """
        生成SWOT分析图

        Args:
            swot_data: SWOT数据 {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []}
            output_format: 输出格式 ("png", "html", "json")

        Returns:
            生成结果
        """
        try:
            if output_format == "html":
                return self._generate_swot_html(swot_data)
            elif output_format == "json":
                return self._generate_swot_json(swot_data)
            else:
                return self._generate_swot_matplotlib(swot_data)

        except Exception as e:
            logger.error(f"SWOT分析图生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_swot_matplotlib(self, swot_data: Dict[str, List[str]]) -> Dict[str, Any]:
        """使用matplotlib生成SWOT分析图"""
        try:
            fig, ax = plt.subplots(figsize=(12, 10))
            fig.patch.set_facecolor('white')

            # 绘制四个象限
            quadrant_size = 4.5
            quadrants = [
                {"name": "优势(S)", "data": swot_data.get("strengths", []), "pos": (-4.5, 4.5), "color": "#E8F5E8"},
                {"name": "劣势(W)", "data": swot_data.get("weaknesses", []), "pos": (0.5, 4.5), "color": "#FFEBEE"},
                {"name": "机会(O)", "data": swot_data.get("opportunities", []), "pos": (-4.5, 0), "color": "#E3F2FD"},
                {"name": "威胁(T)", "data": swot_data.get("threats", []), "pos": (0.5, 0), "color": "#FFF3E0"}
            ]

            for quadrant in quadrants:
                # 绘制象限背景
                rect = patches.Rectangle(
                    quadrant["pos"], quadrant_size, quadrant_size,
                    linewidth=2, edgecolor='black', facecolor=quadrant["color"]
                )
                ax.add_patch(rect)

                # 添加标题
                ax.text(
                    quadrant["pos"][0] + quadrant_size/2,
                    quadrant["pos"][1] + quadrant_size - 0.3,
                    quadrant["name"], fontsize=16, fontweight='bold',
                    ha='center', va='top'
                )

                # 添加内容
                y_pos = quadrant["pos"][1] + quadrant_size - 1
                for i, item in enumerate(quadrant["data"][:5]):  # 最多显示5项
                    if i < 5:
                        ax.text(
                            quadrant["pos"][0] + 0.2,
                            y_pos - i * 0.8,
                            f"• {item}", fontsize=10, va='top',
                            wrap=True
                        )

            # 设置图表属性
            ax.set_xlim(-5, 5)
            ax.set_ylim(-0.5, 9.5)
            ax.set_aspect('equal')
            ax.axis('off')
            plt.title("SWOT分析矩阵", fontsize=20, fontweight='bold', pad=20)

            # 保存图表
            output_path = os.path.join(self.output_dir, f"swot_analysis_{datetime.now().timestamp()}.png")
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()

            return {
                "success": True,
                "output_path": output_path,
                "chart_type": "swot_analysis",
                "format": "png"
            }

        except Exception as e:
            logger.error(f"matplotlib SWOT生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_swot_html(self, swot_data: Dict[str, List[str]]) -> Dict[str, Any]:
        """生成HTML格式的SWOT分析"""
        try:
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .swot-container { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; max-width: 800px; margin: 0 auto; }
                    .quadrant { padding: 20px; border-radius: 8px; min-height: 200px; }
                    .quadrant h3 { margin-top: 0; color: white; }
                    .strengths { background-color: #4CAF50; }
                    .weaknesses { background-color: #F44336; }
                    .opportunities { background-color: #2196F3; }
                    .threats { background-color: #FF9800; }
                    .quadrant ul { list-style-type: none; padding: 0; color: white; }
                    .quadrant li { margin: 8px 0; }
                    h2 { text-align: center; color: #333; }
                </style>
            </head>
            <body>
                <h2>SWOT分析矩阵</h2>
                <div class="swot-container">
                    <div class="quadrant strengths">
                        <h3>优势 (Strengths)</h3>
                        <ul>{strengths_items}</ul>
                    </div>
                    <div class="quadrant weaknesses">
                        <h3>劣势 (Weaknesses)</h3>
                        <ul>{weaknesses_items}</ul>
                    </div>
                    <div class="quadrant opportunities">
                        <h3>机会 (Opportunities)</h3>
                        <ul>{opportunities_items}</ul>
                    </div>
                    <div class="quadrant threats">
                        <h3>威胁 (Threats)</h3>
                        <ul>{threats_items}</ul>
                    </div>
                </div>
            </body>
            </html>
            """

            def format_items(items):
                return "".join([f"<li>• {item}</li>" for item in items])

            html_content = html_template.format(
                strengths_items=format_items(swot_data.get("strengths", [])),
                weaknesses_items=format_items(swot_data.get("weaknesses", [])),
                opportunities_items=format_items(swot_data.get("opportunities", [])),
                threats_items=format_items(swot_data.get("threats", []))
            )

            output_path = os.path.join(self.output_dir, f"swot_analysis_{datetime.now().timestamp()}.html")
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)

            return {
                "success": True,
                "output_path": output_path,
                "chart_type": "swot_analysis",
                "format": "html"
            }

        except Exception as e:
            logger.error(f"HTML SWOT生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_swot_json(self, swot_data: Dict[str, List[str]]) -> Dict[str, Any]:
        """生成JSON格式的SWOT分析"""
        return {
            "success": True,
            "chart_type": "swot_analysis",
            "format": "json",
            "data": {
                "strengths": swot_data.get("strengths", []),
                "weaknesses": swot_data.get("weaknesses", []),
                "opportunities": swot_data.get("opportunities", []),
                "threats": swot_data.get("threats", []),
                "metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "total_items": sum(len(swot_data.get(key, [])) for key in ["strengths", "weaknesses", "opportunities", "threats"])
                }
            }
        }

    def generate_financial_dashboard(self, financial_data: Dict[str, Any],
                                   output_format: str = "html") -> Dict[str, Any]:
        """
        生成财务仪表板

        Args:
            financial_data: 财务数据
            output_format: 输出格式

        Returns:
            生成结果
        """
        try:
            if output_format == "html":
                return self._generate_financial_dashboard_html(financial_data)
            elif output_format == "json":
                return self._generate_financial_dashboard_json(financial_data)
            else:
                return self._generate_financial_dashboard_matplotlib(financial_data)

        except Exception as e:
            logger.error(f"财务仪表板生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_financial_dashboard_html(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成HTML格式的财务仪表板"""
        try:
            # 使用Plotly创建交互式图表
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('收入趋势', '利润率分析', '关键财务比率', '现金流状况'),
                specs=[[{"secondary_y": False}, {"type": "pie"}],
                       [{"type": "bar"}, {"type": "scatter"}]]
            )

            # 收入趋势图
            if "revenue_data" in financial_data:
                revenue_data = financial_data["revenue_data"]
                fig.add_trace(
                    go.Scatter(x=list(range(len(revenue_data))), y=revenue_data,
                              name="收入", line=dict(color="#2196F3")),
                    row=1, col=1
                )

            # 利润率饼图
            if "profit_components" in financial_data:
                profit_data = financial_data["profit_components"]
                fig.add_trace(
                    go.Pie(labels=list(profit_data.keys()), values=list(profit_data.values()),
                          name="利润构成"),
                    row=1, col=2
                )

            # 财务比率柱状图
            if "financial_ratios" in financial_data:
                ratios = financial_data["financial_ratios"]
                fig.add_trace(
                    go.Bar(x=list(ratios.keys()), y=list(ratios.values()),
                          name="财务比率", marker_color="#4CAF50"),
                    row=2, col=1
                )

            # 现金流散点图
            if "cash_flow_data" in financial_data:
                cf_data = financial_data["cash_flow_data"]
                fig.add_trace(
                    go.Scatter(x=list(range(len(cf_data))), y=cf_data,
                              mode='markers+lines', name="现金流",
                              marker=dict(color="#FF9800", size=8)),
                    row=2, col=2
                )

            fig.update_layout(
                title_text="财务分析仪表板",
                showlegend=False,
                height=800
            )

            # 保存HTML文件
            output_path = os.path.join(self.output_dir, f"financial_dashboard_{datetime.now().timestamp()}.html")
            fig.write_html(output_path)

            return {
                "success": True,
                "output_path": output_path,
                "chart_type": "financial_dashboard",
                "format": "html"
            }

        except Exception as e:
            logger.error(f"HTML财务仪表板生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_financial_dashboard_json(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成JSON格式的财务仪表板"""
        return {
            "success": True,
            "chart_type": "financial_dashboard",
            "format": "json",
            "data": {
                "revenue_trend": financial_data.get("revenue_data", []),
                "profit_components": financial_data.get("profit_components", {}),
                "financial_ratios": financial_data.get("financial_ratios", {}),
                "cash_flow_data": financial_data.get("cash_flow_data", []),
                "metadata": {
                    "generated_at": datetime.now().isoformat(),
                    "data_points": len(financial_data.get("revenue_data", [])),
                    "key_metrics": list(financial_data.get("financial_ratios", {}).keys())
                }
            }
        }

    def generate_risk_matrix(self, risk_data: List[Dict[str, Any]],
                           output_format: str = "html") -> Dict[str, Any]:
        """
        生成风险矩阵图

        Args:
            risk_data: 风险数据列表
            output_format: 输出格式

        Returns:
            生成结果
        """
        try:
            if output_format == "html":
                return self._generate_risk_matrix_html(risk_data)
            elif output_format == "json":
                return self._generate_risk_matrix_json(risk_data)
            else:
                return self._generate_risk_matrix_matplotlib(risk_data)

        except Exception as e:
            logger.error(f"风险矩阵生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_risk_matrix_html(self, risk_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成HTML格式的风险矩阵"""
        try:
            # 创建热力图数据
            impact_levels = ["极低", "低", "中", "高", "极高"]
            probability_levels = ["极低", "低", "中", "高", "极高"]

            # 初始化矩阵
            matrix = [[0 for _ in range(5)] for _ in range(5)]

            # 填充风险数据
            for risk in risk_data:
                impact = risk.get("impact", "中")
                probability = risk.get("probability", "中")

                try:
                    impact_idx = impact_levels.index(impact)
                    prob_idx = probability_levels.index(probability)
                    matrix[prob_idx][impact_idx] += 1
                except ValueError:
                    continue

            # 创建热力图
            fig = go.Figure(data=go.Heatmap(
                z=matrix,
                x=impact_levels,
                y=probability_levels,
                colorscale="RdYlGn_r",
                reversescale=True,
                text=matrix,
                texttemplate="%{text}",
                textfont={"size": 12},
                hoverongaps=False
            ))

            fig.update_layout(
                title="风险矩阵分析",
                xaxis_title="影响程度",
                yaxis_title="发生概率",
                width=600,
                height=500
            )

            # 保存HTML文件
            output_path = os.path.join(self.output_dir, f"risk_matrix_{datetime.now().timestamp()}.html")
            fig.write_html(output_path)

            return {
                "success": True,
                "output_path": output_path,
                "chart_type": "risk_matrix",
                "format": "html",
                "risk_summary": {
                    "total_risks": len(risk_data),
                    "high_risk_count": len([r for r in risk_data if r.get("risk_score", 0) >= 7]),
                    "matrix_data": matrix
                }
            }

        except Exception as e:
            logger.error(f"HTML风险矩阵生成失败: {str(e)}")
            return {"error": str(e)}

    def _generate_risk_matrix_json(self, risk_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成JSON格式的风险矩阵"""
        # 统计风险分布
        risk_levels = {"极低": 0, "低": 0, "中": 0, "高": 0, "极高": 0}
        for risk in risk_data:
            score = risk.get("risk_score", 0)
            if score < 2:
                risk_levels["极低"] += 1
            elif score < 4:
                risk_levels["低"] += 1
            elif score < 6:
                risk_levels["中"] += 1
            elif score < 8:
                risk_levels["高"] += 1
            else:
                risk_levels["极高"] += 1

        return {
            "success": True,
            "chart_type": "risk_matrix",
            "format": "json",
            "data": {
                "risks": risk_data,
                "risk_distribution": risk_levels,
                "summary": {
                    "total_risks": len(risk_data),
                    "high_priority_risks": len([r for r in risk_data if r.get("risk_score", 0) >= 7])
                },
                "metadata": {
                    "generated_at": datetime.now().isoformat()
                }
            }
        }

    def generate_word_cloud(self, text_data: str, output_format: str = "png") -> Dict[str, Any]:
        """
        生成词云图

        Args:
            text_data: 文本数据
            output_format: 输出格式

        Returns:
            生成结果
        """
        try:
            if not text_data.strip():
                return {"error": "文本数据为空"}

            # 生成词云
            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='white',
                max_words=100,
                colormap='viridis',
                font_path=None  # 使用默认字体
            ).generate(text_data)

            if output_format == "json":
                # 提取词频数据
                word_freq = wordcloud.words_
                return {
                    "success": True,
                    "chart_type": "word_cloud",
                    "format": "json",
                    "data": {
                        "word_frequencies": word_freq,
                        "total_words": len(word_freq),
                        "metadata": {
                            "generated_at": datetime.now().isoformat(),
                            "max_words": 100
                        }
                    }
                }
            else:
                # 保存为图片
                fig, ax = plt.subplots(figsize=(12, 6))
                ax.imshow(wordcloud, interpolation='bilinear')
                ax.axis('off')
                plt.title("关键词云图", fontsize=16, pad=20)

                output_path = os.path.join(self.output_dir, f"word_cloud_{datetime.now().timestamp()}.png")
                plt.tight_layout()
                plt.savefig(output_path, dpi=300, bbox_inches='tight')
                plt.close()

                return {
                    "success": True,
                    "output_path": output_path,
                    "chart_type": "word_cloud",
                    "format": "png"
                }

        except Exception as e:
            logger.error(f"词云生成失败: {str(e)}")
            return {"error": str(e)}

    def generate_trend_chart(self, data: List[Dict[str, Any]],
                           chart_type: str = "line",
                           output_format: str = "html") -> Dict[str, Any]:
        """
        生成趋势图

        Args:
            data: 数据列表
            chart_type: 图表类型 ("line", "bar", "area")
            output_format: 输出格式

        Returns:
            生成结果
        """
        try:
            if not data:
                return {"error": "数据为空"}

            # 转换为DataFrame
            df = pd.DataFrame(data)

            # 使用Plotly创建交互式图表
            if chart_type == "line":
                fig = px.line(df, title="趋势分析图")
            elif chart_type == "bar":
                fig = px.bar(df, title="柱状分析图")
            elif chart_type == "area":
                fig = px.area(df, title="面积分析图")
            else:
                fig = px.line(df, title="趋势分析图")

            fig.update_layout(
                showlegend=True,
                height=500
            )

            if output_format == "html":
                output_path = os.path.join(self.output_dir, f"trend_chart_{datetime.now().timestamp()}.html")
                fig.write_html(output_path)

                return {
                    "success": True,
                    "output_path": output_path,
                    "chart_type": "trend_chart",
                    "format": "html"
                }
            else:
                # 转换为静态图片
                output_path = os.path.join(self.output_dir, f"trend_chart_{datetime.now().timestamp()}.png")
                fig.write_image(output_path)

                return {
                    "success": True,
                    "output_path": output_path,
                    "chart_type": "trend_chart",
                    "format": "png"
                }

        except Exception as e:
            logger.error(f"趋势图生成失败: {str(e)}")
            return {"error": str(e)}

    def create_consulting_report_visuals(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建完整的咨询报告可视化套件

        Args:
            report_data: 报告数据

        Returns:
            生成的可视化结果
        """
        try:
            generated_visuals = []

            # 生成SWOT分析图
            if "swot_analysis" in report_data:
                swot_result = self.generate_swot_analysis(
                    report_data["swot_analysis"], "html"
                )
                if swot_result.get("success"):
                    generated_visuals.append({
                        "type": "swot_analysis",
                        "path": swot_result["output_path"],
                        "description": "SWOT分析矩阵"
                    })

            # 生成财务仪表板
            if "financial_data" in report_data:
                financial_result = self.generate_financial_dashboard(
                    report_data["financial_data"], "html"
                )
                if financial_result.get("success"):
                    generated_visuals.append({
                        "type": "financial_dashboard",
                        "path": financial_result["output_path"],
                        "description": "财务分析仪表板"
                    })

            # 生成风险矩阵
            if "risk_assessment" in report_data:
                risk_result = self.generate_risk_matrix(
                    report_data["risk_assessment"], "html"
                )
                if risk_result.get("success"):
                    generated_visuals.append({
                        "type": "risk_matrix",
                        "path": risk_result["output_path"],
                        "description": "风险评估矩阵"
                    })

            # 生成词云图
            if "key_themes" in report_data:
                text_data = " ".join(report_data["key_themes"])
                wordcloud_result = self.generate_word_cloud(text_data, "png")
                if wordcloud_result.get("success"):
                    generated_visuals.append({
                        "type": "word_cloud",
                        "path": wordcloud_result["output_path"],
                        "description": "关键词云图"
                    })

            return {
                "success": True,
                "generated_visuals": generated_visuals,
                "total_visuals": len(generated_visuals),
                "output_directory": self.output_dir,
                "generated_at": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"咨询报告可视化生成失败: {str(e)}")
            return {"error": str(e)}


if __name__ == "__main__":
    # 测试可视化引擎
    try:
        viz_engine = VisualizationEngine()

        # 测试SWOT分析
        swot_data = {
            "strengths": ["品牌知名度高", "技术领先", "团队经验丰富"],
            "weaknesses": ["资金不足", "市场规模小", "产品线单一"],
            "opportunities": ["市场增长快", "政策支持", "技术革新"],
            "threats": ["竞争加剧", "成本上升", "法规变化"]
        }

        swot_result = viz_engine.generate_swot_analysis(swot_data, "html")
        print(f"SWOT分析生成结果: {swot_result}")

        # 测试财务仪表板
        financial_data = {
            "revenue_data": [100, 120, 115, 140, 160, 155],
            "profit_components": {"毛利润": 45, "运营费用": 25, "净利润": 20},
            "financial_ratios": {"流动比率": 1.5, "资产负债率": 0.6, "净利润率": 0.12},
            "cash_flow_data": [20, 25, 15, 30, 35, 28]
        }

        financial_result = viz_engine.generate_financial_dashboard(financial_data, "html")
        print(f"财务仪表板生成结果: {financial_result}")

        # 测试风险矩阵
        risk_data = [
            {"name": "市场风险", "impact": "高", "probability": "中", "risk_score": 6.5},
            {"name": "财务风险", "impact": "极高", "probability": "低", "risk_score": 7.0},
            {"name": "运营风险", "impact": "中", "probability": "高", "risk_score": 6.5}
        ]

        risk_result = viz_engine.generate_risk_matrix(risk_data, "html")
        print(f"风险矩阵生成结果: {risk_result}")

        # 测试词云
        text_data = "管理咨询 战略规划 市场分析 财务分析 风险评估 数字化转型 组织优化 绩效管理"
        wordcloud_result = viz_engine.generate_word_cloud(text_data, "png")
        print(f"词云生成结果: {wordcloud_result}")

        print("所有测试完成！")

    except Exception as e:
        print(f"测试失败: {str(e)}")