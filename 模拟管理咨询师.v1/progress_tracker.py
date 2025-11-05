#!/usr/bin/env python3
"""
实时进度反馈系统
提供对话进度的实时跟踪和反馈
"""

import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class ProgressTracker:
    """进度跟踪器"""

    def __init__(self):
        self.start_time: Optional[datetime] = None
        self.current_step: int = 0
        self.total_steps: int = 0
        self.completed_steps: List[str] = []
        self.current_task: str = ""
        self.step_times: Dict[str, float] = {}
        self.estimated_remaining: float = 0.0

    def start_progress(self, total_steps: int, task_name: str = "对话分析"):
        """开始进度跟踪"""
        self.start_time = datetime.now()
        self.total_steps = total_steps
        self.current_step = 0
        self.completed_steps = []
        self.current_task = task_name
        self.step_times = {}

    def start_step(self, step_name: str):
        """开始新步骤"""
        self.current_step += 1
        self.current_task = step_name
        self.step_times[step_name] = {"start": datetime.now()}

    def complete_step(self):
        """完成当前步骤"""
        if self.current_task in self.step_times:
            self.step_times[self.current_task]["end"] = datetime.now()
            duration = (self.step_times[self.current_task]["end"] -
                       self.step_times[self.current_task]["start"]).total_seconds()
            self.step_times[self.current_task]["duration"] = duration
            self.completed_steps.append(self.current_task)

            # 估算剩余时间
            self._estimate_remaining_time()

    def _estimate_remaining_time(self):
        """估算剩余时间"""
        if not self.completed_steps:
            self.estimated_remaining = 0
            return

        # 计算平均步骤时间
        total_time = sum(self.step_times[step]["duration"]
                        for step in self.completed_steps
                        if "duration" in self.step_times[step])

        if self.completed_steps:
            avg_time = total_time / len(self.completed_steps)
            remaining_steps = self.total_steps - self.current_step
            self.estimated_remaining = avg_time * remaining_steps
        else:
            self.estimated_remaining = 0

    def get_progress_info(self) -> Dict:
        """获取进度信息"""
        elapsed = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0

        return {
            "current_step": self.current_step,
            "total_steps": self.total_steps,
            "progress_percent": (self.current_step / self.total_steps) * 100 if self.total_steps > 0 else 0,
            "elapsed_time": elapsed,
            "estimated_remaining": self.estimated_remaining,
            "current_task": self.current_task,
            "completed_steps": self.completed_steps.copy(),
            "status": "进行中" if self.current_step < self.total_steps else "已完成"
        }

    def format_time(self, seconds: float) -> str:
        """格式化时间显示"""
        if seconds < 60:
            return f"{seconds:.0f}秒"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}分{secs}秒"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}小时{minutes}分钟"

class ConversationProgressTracker(ProgressTracker):
    """对话专用进度跟踪器"""

    def __init__(self):
        super().__init__()
        self.conversation_stages = [
            "项目经理分析",
            "高级顾问分析",
            "咨询师分析",
            "项目经理整合",
            "生成结论"
        ]

    def setup_conversation_progress(self):
        """设置对话进度"""
        self.start_progress(len(self.conversation_stages), "管理咨询师对话分析")

    def start_agent_analysis(self, agent_name: str):
        """开始角色分析"""
        step_name = f"{agent_name}分析"
        self.start_step(step_name)

    def complete_agent_analysis(self):
        """完成角色分析"""
        self.complete_step()

    def start_conclusion_generation(self):
        """开始结论生成"""
        self.start_step("生成结论")

    def complete_conclusion_generation(self):
        """完成结论生成"""
        self.complete_step()

    def get_progress_display(self) -> str:
        """获取进度显示文本"""
        info = self.get_progress_info()

        display_lines = [
            f"[进度] {info['current_step']}/{info['total_steps']} ({info['progress_percent']:.0f}%)",
            f"[已用时] {self.format_time(info['elapsed_time'])}",
            f"[预计剩余] {self.format_time(info['estimated_remaining'])}",
            f"[当前任务] {info['current_task']}",
            f"[已完成] {', '.join(info['completed_steps'][-3:])}" if info['completed_steps'] else "[已完成] 无"
        ]

        return "\n".join(display_lines)

    def get_simple_progress_bar(self) -> str:
        """获取简单进度条"""
        info = self.get_progress_info()
        progress = int(info['progress_percent'])

        # 创建进度条 - 使用GBK兼容字符
        bar_length = 20
        filled_length = int(bar_length * progress / 100)
        bar = "=" * filled_length + "-" * (bar_length - filled_length)

        return f"[{bar}] {progress}%"