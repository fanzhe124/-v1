"""
财务分析工具模块

提供专业的财务分析功能：
1. 财务比率分析
2. 现金流分析
3. 投资回报分析
4. 风险评估
"""

import logging
from typing import Dict, Any, List
from datetime import datetime

from .tool_manager import BaseTool, ToolCategory, ToolCapability

logger = logging.getLogger(__name__)


class FinancialAnalysisTool(BaseTool):
    """财务分析工具"""

    def __init__(self):
        super().__init__("financial_analyzer", ToolCategory.FINANCIAL_ANALYSIS)
        self.capabilities = [
            ToolCapability(
                name="ratio_analysis",
                description="财务比率分析",
                input_types=["financial_statements"],
                output_types=["ratio_report", "benchmark_comparison"],
                complexity="medium",
                execution_time_estimate=8
            ),
            ToolCapability(
                name="cash_flow_analysis",
                description="现金流分析",
                input_types=["cash_flow_data"],
                output_types=["cash_flow_report", "liquidity_assessment"],
                complexity="medium",
                execution_time_estimate=10
            ),
            ToolCapability(
                name="investment_analysis",
                description="投资回报分析",
                input_types=["investment_data"],
                output_types=["roi_report", "npv_irr_analysis"],
                complexity="high",
                execution_time_estimate=15
            )
        ]

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行财务分析"""
        try:
            if not self.validate_input(input_data):
                raise ValueError("输入数据验证失败")

            start_time = datetime.now()
            self.status = "busy"

            analysis_type = input_data.get("analysis_type", "ratio_analysis")
            result = {}

            if analysis_type == "ratio_analysis":
                result = self._perform_ratio_analysis(input_data)
            elif analysis_type == "cash_flow_analysis":
                result = self._perform_cash_flow_analysis(input_data)
            elif analysis_type == "investment_analysis":
                result = self._perform_investment_analysis(input_data)

            execution_time = (datetime.now() - start_time).total_seconds()
            self.status = "available"

            return {
                **result,
                "execution_time": execution_time,
                "analysis_timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.status = "error"
            error_msg = f"财务分析失败: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}

    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """验证输入数据"""
        required_fields = ["analysis_type"]
        return all(field in input_data for field in required_fields)

    def _perform_ratio_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行财务比率分析"""
        try:
            financial_data = input_data.get("financial_data", {})

            # 提取财务数据
            revenue = financial_data.get("revenue", 0)
            cost_of_goods_sold = financial_data.get("cost_of_goods_sold", 0)
            operating_expenses = financial_data.get("operating_expenses", 0)
            net_income = financial_data.get("net_income", 0)
            total_assets = financial_data.get("total_assets", 0)
            current_assets = financial_data.get("current_assets", 0)
            current_liabilities = financial_data.get("current_liabilities", 0)
            total_liabilities = financial_data.get("total_liabilities", 0)
            equity = financial_data.get("equity", 0)

            # 计算财务比率
            ratios = {}

            # 盈利能力比率
            if revenue > 0:
                ratios["gross_profit_margin"] = (revenue - cost_of_goods_sold) / revenue
                ratios["net_profit_margin"] = net_income / revenue

            if total_assets > 0:
                ratios["return_on_assets"] = net_income / total_assets

            if equity > 0:
                ratios["return_on_equity"] = net_income / equity

            # 偿债能力比率
            if current_liabilities > 0:
                ratios["current_ratio"] = current_assets / current_liabilities

            if total_liabilities > 0:
                ratios["debt_to_equity"] = total_liabilities / equity

            # 运营效率比率
            if total_assets > 0:
                ratios["asset_turnover"] = revenue / total_assets

            # 行业基准比较（模拟数据）
            industry_benchmarks = {
                "gross_profit_margin": 0.35,
                "net_profit_margin": 0.08,
                "return_on_assets": 0.05,
                "return_on_equity": 0.12,
                "current_ratio": 1.5,
                "debt_to_equity": 0.6,
                "asset_turnover": 0.8
            }

            # 生成分析结果
            analysis_results = {}
            for ratio_name, ratio_value in ratios.items():
                benchmark = industry_benchmarks.get(ratio_name, 0)
                performance = "良好" if ratio_value >= benchmark else "需要改善"
                deviation = ((ratio_value - benchmark) / benchmark * 100) if benchmark > 0 else 0

                analysis_results[ratio_name] = {
                    "value": round(ratio_value, 3),
                    "benchmark": benchmark,
                    "performance": performance,
                    "deviation_percent": round(deviation, 1)
                }

            return {
                "analysis_type": "ratio_analysis",
                "financial_ratios": analysis_results,
                "summary": self._generate_ratio_summary(analysis_results),
                "recommendations": self._generate_ratio_recommendations(analysis_results)
            }

        except Exception as e:
            return {"error": f"比率分析失败: {str(e)}"}

    def _perform_cash_flow_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行现金流分析"""
        try:
            cash_flow_data = input_data.get("cash_flow_data", [])

            if not cash_flow_data:
                return {"error": "没有现金流数据"}

            # 分析现金流趋势
            total_periods = len(cash_flow_data)
            operating_cash_flows = [period.get("operating_cash_flow", 0) for period in cash_flow_data]
            investing_cash_flows = [period.get("investing_cash_flow", 0) for period in cash_flow_data]
            financing_cash_flows = [period.get("financing_cash_flow", 0) for period in cash_flow_data]

            # 计算累计现金流
            cumulative_cfs = []
            cumulative = 0
            for i in range(total_periods):
                period_cf = operating_cash_flows[i] + investing_cash_flows[i] + financing_cash_flows[i]
                cumulative += period_cf
                cumulative_cfs.append(cumulative)

            # 现金流质量评估
            avg_operating_cf = sum(operating_cash_flows) / total_periods if total_periods > 0 else 0
            cash_flow_quality = "良好" if avg_operating_cf > 0 else "需要改善"

            return {
                "analysis_type": "cash_flow_analysis",
                "periods_analyzed": total_periods,
                "cash_flow_summary": {
                    "total_operating_cf": sum(operating_cash_flows),
                    "total_investing_cf": sum(investing_cash_flows),
                    "total_financing_cf": sum(financing_cash_flows),
                    "net_cash_flow": sum(operating_cash_flows) + sum(investing_cash_flows) + sum(financing_cash_flows),
                    "final_cumulative_cf": cumulative_cfs[-1] if cumulative_cfs else 0
                },
                "cash_flow_quality": cash_flow_quality,
                "trend_analysis": self._analyze_cash_flow_trend(cash_flow_data),
                "recommendations": self._generate_cash_flow_recommendations(cash_flow_data)
            }

        except Exception as e:
            return {"error": f"现金流分析失败: {str(e)}"}

    def _perform_investment_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行投资回报分析"""
        try:
            investment_data = input_data.get("investment_data", {})
            cash_flows = investment_data.get("cash_flows", [])
            initial_investment = investment_data.get("initial_investment", 0)
            discount_rate = investment_data.get("discount_rate", 0.1)

            if not cash_flows:
                return {"error": "没有现金流数据"}

            # 计算NPV
            npv = -initial_investment
            for i, cf in enumerate(cash_flows):
                npv += cf / ((1 + discount_rate) ** (i + 1))

            # 计算IRR（简化实现）
            irr = self._calculate_irr(cash_flows, initial_investment)

            # 计算投资回收期
            cumulative_cf = -initial_investment
            payback_period = None
            for i, cf in enumerate(cash_flows):
                cumulative_cf += cf
                if cumulative_cf >= 0:
                    payback_period = i + 1
                    break

            # 计算ROI
            total_return = sum(cash_flows)
            roi = (total_return - initial_investment) / initial_investment if initial_investment > 0 else 0

            # 评估投资可行性
            investment_score = 0
            if npv > 0:
                investment_score += 30
            if irr > discount_rate:
                investment_score += 30
            if payback_period and payback_period <= 3:
                investment_score += 20
            if roi > 0.2:
                investment_score += 20

            feasibility = "优秀" if investment_score >= 80 else "良好" if investment_score >= 60 else "一般" if investment_score >= 40 else "不建议"

            return {
                "analysis_type": "investment_analysis",
                "investment_metrics": {
                    "npv": round(npv, 2),
                    "irr": round(irr, 4),
                    "payback_period": payback_period,
                    "roi": round(roi, 4),
                    "investment_score": investment_score
                },
                "feasibility_assessment": feasibility,
                "sensitivity_analysis": self._perform_sensitivity_analysis(cash_flows, initial_investment, discount_rate),
                "recommendations": self._generate_investment_recommendations(investment_data, feasibility)
            }

        except Exception as e:
            return {"error": f"投资分析失败: {str(e)}"}

    def _calculate_irr(self, cash_flows: List[float], initial_investment: float) -> float:
        """计算内部收益率（简化实现）"""
        # 这里使用二分法近似计算IRR
        # 实际应用中应该使用更精确的数值方法

        cash_flows_with_initial = [-initial_investment] + cash_flows

        def npv(rate):
            total = 0
            for i, cf in enumerate(cash_flows_with_initial):
                total += cf / ((1 + rate) ** i)
            return total

        # 二分法寻找IRR
        low, high = -0.9, 1.0
        for _ in range(100):
            mid = (low + high) / 2
            if npv(mid) > 0:
                low = mid
            else:
                high = mid

        return (low + high) / 2

    def _perform_sensitivity_analysis(self, cash_flows: List[float], initial_investment: float,
                                    base_discount_rate: float) -> Dict[str, Any]:
        """执行敏感性分析"""
        try:
            scenarios = []

            # 不同折扣率场景
            discount_rates = [base_discount_rate * 0.8, base_discount_rate, base_discount_rate * 1.2]
            for rate in discount_rates:
                npv = -initial_investment
                for i, cf in enumerate(cash_flows):
                    npv += cf / ((1 + rate) ** (i + 1))

                scenarios.append({
                    "scenario": f"折扣率 {rate:.1%}",
                    "npv": round(npv, 2),
                    "sensitivity": "敏感" if abs(npv) < initial_investment * 0.1 else "不敏感"
                })

            # 现金流变化场景
            cf_variations = [0.8, 1.0, 1.2]  # 现金流变化比例
            for variation in cf_variations:
                npv = -initial_investment
                for i, cf in enumerate(cash_flows):
                    npv += (cf * variation) / ((1 + base_discount_rate) ** (i + 1))

                scenarios.append({
                    "scenario": f"现金流 {variation:.0%}",
                    "npv": round(npv, 2),
                    "sensitivity": "敏感" if abs(npv) < initial_investment * 0.1 else "不敏感"
                })

            return {"scenarios": scenarios}

        except Exception as e:
            return {"error": f"敏感性分析失败: {str(e)}"}

    def _generate_ratio_summary(self, ratios: Dict[str, Any]) -> Dict[str, Any]:
        """生成比率分析摘要"""
        summary = {
            "overall_performance": "良好",
            "key_strengths": [],
            "areas_for_improvement": []
        }

        # 分析关键指标
        profit_margin = ratios.get("net_profit_margin", {}).get("value", 0)
        roe = ratios.get("return_on_equity", {}).get("value", 0)
        current_ratio = ratios.get("current_ratio", {}).get("value", 0)

        if profit_margin > 0.1:
            summary["key_strengths"].append("盈利能力强")
        else:
            summary["areas_for_improvement"].append("盈利能力需要提升")

        if roe > 0.15:
            summary["key_strengths"].append("股东回报率高")
        else:
            summary["areas_for_improvement"].append("股东回报率有待改善")

        if current_ratio > 1.5:
            summary["key_strengths"].append("短期偿债能力强")
        elif current_ratio < 1.0:
            summary["areas_for_improvement"].append("短期偿债风险较高")

        return summary

    def _generate_ratio_recommendations(self, ratios: Dict[str, Any]) -> List[str]:
        """生成比率分析建议"""
        recommendations = []

        for ratio_name, ratio_data in ratios.items():
            performance = ratio_data.get("performance", "")
            if performance == "需要改善":
                if "profit" in ratio_name:
                    recommendations.append("建议优化成本结构，提升盈利能力")
                elif "return" in ratio_name:
                    recommendations.append("建议提高资产利用效率，改善投资回报")
                elif "ratio" in ratio_name:
                    recommendations.append("建议优化资本结构，改善偿债能力")
                elif "turnover" in ratio_name:
                    recommendations.append("建议提升运营效率，加快资产周转")

        if not recommendations:
            recommendations.append("各项财务指标表现良好，建议保持当前策略")

        return recommendations[:5]  # 返回前5个建议

    def _analyze_cash_flow_trend(self, cash_flow_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析现金流趋势"""
        if len(cash_flow_data) < 2:
            return {"trend": "数据不足"}

        # 计算趋势
        operating_cfs = [period.get("operating_cash_flow", 0) for period in cash_flow_data]
        recent_avg = sum(operating_cfs[-3:]) / min(3, len(operating_cfs))
        earlier_avg = sum(operating_cfs[:3]) / min(3, len(operating_cfs))

        trend = "稳定"
        if recent_avg > earlier_avg * 1.1:
            trend = "上升"
        elif recent_avg < earlier_avg * 0.9:
            trend = "下降"

        return {
            "trend": trend,
            "recent_average": recent_avg,
            "earlier_average": earlier_avg,
            "change_percent": round(((recent_avg - earlier_avg) / earlier_avg * 100) if earlier_avg != 0 else 0, 1)
        }

    def _generate_cash_flow_recommendations(self, cash_flow_data: List[Dict[str, Any]]) -> List[str]:
        """生成现金流建议"""
        recommendations = []

        operating_cfs = [period.get("operating_cash_flow", 0) for period in cash_flow_data]
        avg_operating_cf = sum(operating_cfs) / len(operating_cfs) if operating_cfs else 0

        if avg_operating_cf < 0:
            recommendations.append("经营现金流为负，需要改善盈利能力和应收账款管理")
        elif avg_operating_cf > 0:
            recommendations.append("经营现金流为正，建议继续保持并优化现金使用效率")

        # 分析投资现金流
        investing_cfs = [period.get("investing_cash_flow", 0) for period in cash_flow_data]
        total_investing_cf = sum(investing_cfs)
        if total_investing_cf < -abs(avg_operating_cf) * 2:
            recommendations.append("投资支出较大，建议评估投资回报率和时机")

        return recommendations

    def _generate_investment_recommendations(self, investment_data: Dict[str, Any],
                                          feasibility: str) -> List[str]:
        """生成投资建议"""
        recommendations = []

        if feasibility in ["优秀", "良好"]:
            recommendations.append("投资方案可行，建议按计划执行")
            recommendations.append("建议建立投资监控机制，定期评估进展")
        elif feasibility == "一般":
            recommendations.append("投资方案有一定风险，建议优化后再决策")
            recommendations.append("建议进行更详细的市场调研和风险评估")
        else:
            recommendations.append("不建议当前投资方案，风险过高")
            recommendations.append("建议重新评估投资策略或寻找其他机会")

        return recommendations