import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import io
import base64
from typing import List, Dict, Any
import re

class VisualizationGenerator:
    """数据可视化生成器"""

    def __init__(self):
        """初始化可视化生成器"""
        # 设置中文字体支持
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False

        # 设置颜色主题
        self.color_palette = sns.color_palette("husl", 10)

    def create_bar_chart(self, data: List[float], labels: List[str] = None, title: str = "数据对比图") -> str:
        """创建柱状图"""
        plt.figure(figsize=(10, 6))

        if labels is None:
            labels = [f"项目{i+1}" for i in range(len(data))]

        bars = plt.bar(labels, data, color=self.color_palette[:len(data)])

        # 在柱子上添加数值标签
        for bar, value in zip(bars, data):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(data)*0.01,
                    f'{value:.1f}', ha='center', va='bottom')

        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('类别')
        plt.ylabel('数值')
        plt.xticks(rotation=45)
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()

        return self._fig_to_base64()

    def create_pie_chart(self, data: List[float], labels: List[str] = None, title: str = "比例分布图") -> str:
        """创建饼图"""
        plt.figure(figsize=(8, 8))

        if labels is None:
            labels = [f"类别{i+1}" for i in range(len(data))]

        # 计算百分比
        total = sum(data)
        percentages = [d/total*100 for d in data]

        # 创建饼图
        wedges, texts, autotexts = plt.pie(data, labels=labels, autopct='%1.1f%%',
                                          colors=self.color_palette[:len(data)],
                                          startangle=90)

        # 设置文本样式
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        plt.title(title, fontsize=16, fontweight='bold')
        plt.axis('equal')

        return self._fig_to_base64()

    def create_line_chart(self, data: List[float], labels: List[str] = None, title: str = "趋势分析图") -> str:
        """创建折线图"""
        plt.figure(figsize=(12, 6))

        if labels is None:
            labels = [f"时间点{i+1}" for i in range(len(data))]

        # 创建折线图
        line = plt.plot(labels, data, marker='o', linewidth=3, markersize=8,
                       color=self.color_palette[0], markerfacecolor=self.color_palette[1])

        # 添加数据标签
        for i, (label, value) in enumerate(zip(labels, data)):
            plt.annotate(f'{value:.1f}', (i, value), textcoords="offset points",
                        xytext=(0,10), ha='center')

        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('时间')
        plt.ylabel('数值')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        return self._fig_to_base64()

    def create_swot_analysis(self, strengths: List[str], weaknesses: List[str],
                           opportunities: List[str], threats: List[str]) -> str:
        """创建SWOT分析图"""
        fig, ax = plt.subplots(figsize=(12, 10))

        # 创建2x2网格
        ax.axis('off')

        # 设置位置和颜色
        positions = {
            'S': (0.5, 0.75),  # Strengths - 左上
            'W': (0.5, 0.25),  # Weaknesses - 左下
            'O': (0.5, 0.75),  # Opportunities - 右上
            'T': (0.5, 0.25)   # Threats - 右下
        }

        colors = {
            'S': '#lightgreen',
            'W': '#lightcoral',
            'O': '#lightblue',
            'T': '#lightyellow'
        }

        titles = {
            'S': '优势 (Strengths)',
            'W': '劣势 (Weaknesses)',
            'O': '机会 (Opportunities)',
            'T': '威胁 (Threats)'
        }

        # 绘制四个象限
        data_lists = {
            'S': strengths,
            'W': weaknesses,
            'O': opportunities,
            'T': threats
        }

        for quadrant in ['S', 'W', 'O', 'T']:
            x_pos = 0.1 if quadrant in ['S', 'W'] else 0.55
            y_pos = 0.55 if quadrant in ['S', 'O'] else 0.05

            # 绘制矩形
            rect = plt.Rectangle((x_pos, y_pos), 0.35, 0.4,
                              facecolor=colors[quadrant], edgecolor='black', linewidth=2)
            ax.add_patch(rect)

            # 添加标题
            ax.text(x_pos + 0.175, y_pos + 0.35, titles[quadrant],
                   ha='center', va='center', fontsize=14, fontweight='bold')

            # 添加内容
            content = data_lists[quadrant][:4]  # 最多显示4条
            for i, item in enumerate(content):
                ax.text(x_pos + 0.175, y_pos + 0.25 - i*0.08,
                       f"• {item[:30]}...", ha='center', va='top', fontsize=10)

        plt.title('SWOT 分析矩阵', fontsize=18, fontweight='bold', y=0.95)
        plt.tight_layout()

        return self._fig_to_base64()

    def create_risk_matrix(self, risks: List[Dict]) -> str:
        """创建风险矩阵图"""
        fig, ax = plt.subplots(figsize=(10, 10))

        # 创建5x5网格
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 5)
        ax.set_xlabel('影响程度', fontsize=14)
        ax.set_ylabel('发生概率', fontsize=14)
        ax.set_title('风险矩阵', fontsize=16, fontweight='bold')

        # 添加网格线
        for i in range(1, 5):
            ax.axhline(y=i, color='gray', linestyle='--', alpha=0.3)
            ax.axvline(x=i, color='gray', linestyle='--', alpha=0.3)

        # 设置颜色区域
        colors = ['green', 'yellow', 'orange', 'red']
        for i in range(4):
            for j in range(4):
                color_idx = min(3, i + j)  # 根据位置确定颜色
                rect = plt.Rectangle((i, j), 1, 1, facecolor=colors[color_idx], alpha=0.3)
                ax.add_patch(rect)

        # 添加风险点
        for i, risk in enumerate(risks[:10]):  # 最多显示10个风险
            impact = risk.get('impact', 3)
            probability = risk.get('probability', 3)
            name = risk.get('name', f'风险{i+1}')

            ax.plot(impact, probability, 'ko', markersize=8)
            ax.annotate(name[:15], (impact, probability),
                       xytext=(5, 5), textcoords='offset points', fontsize=8)

        # 添加图例
        legend_elements = [
            plt.Rectangle((0, 0), 1, 1, fc='green', alpha=0.3, label='低风险'),
            plt.Rectangle((0, 0), 1, 1, fc='yellow', alpha=0.3, label='中低风险'),
            plt.Rectangle((0, 0), 1, 1, fc='orange', alpha=0.3, label='中高风险'),
            plt.Rectangle((0, 0), 1, 1, fc='red', alpha=0.3, label='高风险')
        ]
        ax.legend(handles=legend_elements, loc='upper left')

        plt.tight_layout()
        return self._fig_to_base64()

    def create_dashboard(self, conversation_data: List[Dict]) -> str:
        """创建综合仪表板"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('项目分析综合仪表板', fontsize=20, fontweight='bold')

        # 统计数据
        total_messages = len([m for m in conversation_data if m['role'] == 'assistant'])
        agents = list(set([m['agent_name'] for m in conversation_data if m['role'] == 'assistant']))

        # 1. 消息分布饼图 (左上)
        agent_message_counts = {}
        for message in conversation_data:
            if message['role'] == 'assistant':
                agent = message['agent_name']
                agent_message_counts[agent] = agent_message_counts.get(agent, 0) + 1

        if agent_message_counts:
            axes[0, 0].pie(agent_message_counts.values(), labels=agent_message_counts.keys(),
                          autopct='%1.1f%%', colors=self.color_palette[:len(agent_message_counts)])
            axes[0, 0].set_title('各咨询师发言占比', fontweight='bold')

        # 2. 讨论轮次趋势 (右上)
        rounds = []
        for message in conversation_data:
            if message['role'] == 'assistant':
                rounds.append(message.get('round', 1))

        if rounds:
            round_counts = pd.Series(rounds).value_counts().sort_index()
            axes[0, 1].plot(round_counts.index, round_counts.values, marker='o', linewidth=3)
            axes[0, 1].set_title('讨论轮次分布', fontweight='bold')
            axes[0, 1].set_xlabel('轮次')
            axes[0, 1].set_ylabel('消息数量')
            axes[0, 1].grid(True, alpha=0.3)

        # 3. 关键指标 (左下)
        # 提取所有数字数据
        all_numbers = []
        for message in conversation_data:
            if message['role'] == 'assistant':
                numbers = re.findall(r'\d+(?:\.\d+)?', message['content'])
                all_numbers.extend([float(n) for n in numbers])

        metrics = {
            '总消息数': total_messages,
            '参与咨询师': len(agents),
            '数据点数量': len(all_numbers),
            '讨论轮次': max(rounds) if rounds else 0
        }

        y_pos = range(len(metrics))
        axes[1, 0].barh(y_pos, list(metrics.values()), color=self.color_palette[:4])
        axes[1, 0].set_yticks(y_pos)
        axes[1, 0].set_yticklabels(list(metrics.keys()))
        axes[1, 0].set_title('关键指标统计', fontweight='bold')

        # 在柱子上添加数值
        for i, v in enumerate(metrics.values()):
            axes[1, 0].text(v + 0.5, i, str(v), va='center')

        # 4. 数据分布 (右下)
        if all_numbers:
            axes[1, 1].hist(all_numbers, bins=20, color=self.color_palette[2], alpha=0.7, edgecolor='black')
            axes[1, 1].set_title('数据分布直方图', fontweight='bold')
            axes[1, 1].set_xlabel('数值')
            axes[1, 1].set_ylabel('频次')
            axes[1, 1].grid(True, alpha=0.3)
        else:
            axes[1, 1].text(0.5, 0.5, '暂无数值数据', ha='center', va='center',
                          transform=axes[1, 1].transAxes, fontsize=14)
            axes[1, 1].set_title('数据分布直方图', fontweight='bold')

        plt.tight_layout()
        return self._fig_to_base64()

    def _fig_to_base64(self) -> str:
        """将matplotlib图表转换为base64字符串"""
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        return f"data:image/png;base64,{image_base64}"

    def extract_data_from_text(self, text: str) -> Dict[str, Any]:
        """从文本中提取结构化数据"""
        # 提取数字
        numbers = re.findall(r'\d+(?:\.\d+)?', text)
        numbers = [float(n) for n in numbers]

        # 提取百分比
        percentages = re.findall(r'\d+(?:\.\d+)?%', text)

        # 提取关键词
        keywords = re.findall(r'[A-Z]{2,}|[A-Z][a-z]+(?:[A-Z][a-z]+)*', text)

        # 检测数据类型
        data_type = 'unknown'
        if '%' in text or any('percent' in text.lower() for word in ['percent', '比例', '占比']):
            data_type = 'percentage'
        elif any(word in text.lower() for word in ['增长', 'growth', 'trend', '趋势']):
            data_type = 'trend'
        elif len(numbers) >= 3:
            data_type = 'comparison'

        return {
            'numbers': numbers,
            'percentages': percentages,
            'keywords': keywords,
            'data_type': data_type,
            'word_count': len(text.split())
        }