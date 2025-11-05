import os
import json
import time
from typing import Dict, List, Optional
from zhipuai import ZhipuAI
from config import Config

class GLMClient:
    """GLM API客户端"""

    def __init__(self):
        """初始化GLM客户端"""
        self.client = ZhipuAI(api_key=Config.GLM_API_KEY)
        self.model = Config.GLM_MODEL

    def chat_completion(self, messages: List[Dict],
                       temperature: float = 0.7,
                       max_tokens: int = 2000) -> str:
        """
        调用GLM聊天完成API

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数，控制回复的随机性
            max_tokens: 最大token数

        Returns:
            模型回复文本
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )

            # 获取消息内容
            message = response.choices[0].message
            content = message.content

            # 如果content为空，尝试使用reasoning_content
            if not content and hasattr(message, 'reasoning_content') and message.reasoning_content:
                content = message.reasoning_content

            # 如果仍然为空，提供默认响应
            if not content:
                content = "模型响应为空，请尝试调整参数或重新提问。"

            return content

        except Exception as e:
            print(f"GLM API调用失败: {str(e)}")
            # 重试机制
            time.sleep(2)
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
            except Exception as retry_error:
                print(f"重试失败: {str(retry_error)}")
                return f"抱歉，当前无法获取回复。错误信息：{str(retry_error)}"

    def chat_with_system_prompt(self, system_prompt: str, user_message: str,
                               temperature: float = 0.7, stream: bool = False):
        """
        使用系统提示词进行对话

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息
            temperature: 温度参数
            stream: 是否使用流式输出

        Returns:
            模型回复文本或生成器
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        if stream:
            return self.chat_completion_stream(messages, temperature)
        else:
            return self.chat_completion(messages, temperature)

    def chat_completion_stream(self, messages: List[Dict],
                              temperature: float = 0.7,
                              max_tokens: int = 2000):
        """
        流式调用GLM聊天完成API

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Yields:
            流式文本块
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )

            for chunk in response:
                if chunk.choices and chunk.choices[0].delta:
                    delta = chunk.choices[0].delta
                    if hasattr(delta, 'content') and delta.content:
                        yield delta.content

        except Exception as e:
            print(f"GLM API流式调用失败: {str(e)}")
            yield f"流式调用出错: {str(e)}"

    def analyze_text(self, text: str, analysis_type: str = "综合分析") -> str:
        """
        文本分析功能

        Args:
            text: 待分析文本
            analysis_type: 分析类型

        Returns:
            分析结果
        """
        system_prompt = f"""你是一个专业的管理咨询师，请对以下内容进行{analysis_type}。
要求：
1. 分析要深入、准确
2. 提供具体的建议或结论
3. 使用专业的管理咨询语言
4. 确保分析逻辑清晰"""

        return self.chat_with_system_prompt(system_prompt, text)

    def validate_api_connection(self) -> bool:
        """验证API连接是否正常"""
        try:
            test_response = self.chat_completion([
                {"role": "user", "content": "请回复'连接正常'"}
            ], temperature=0.1, max_tokens=10)

            # 只要获得非空响应就认为连接正常
            return test_response is not None and len(test_response.strip()) > 0
        except Exception as e:
            print(f"API连接验证失败: {str(e)}")
            return False

class GLMClientMock:
    """GLM客户端Mock类，用于测试"""

    def __init__(self):
        self.model = "mock"

    def chat_completion(self, messages: List[Dict],
                       temperature: float = 0.7,
                       max_tokens: int = 2000) -> str:
        """模拟聊天完成"""
        return f"这是一个模拟回复。收到{len(messages)}条消息。"

    def chat_with_system_prompt(self, system_prompt: str, user_message: str,
                               temperature: float = 0.7) -> str:
        """模拟带系统提示词的对话"""
        return f"模拟回复：系统提示词长度{len(system_prompt)}，用户消息长度{len(user_message)}"

    def analyze_text(self, text: str, analysis_type: str = "综合分析") -> str:
        """模拟文本分析"""
        return f"模拟{analysis_type}结果：文本长度{len(text)}字符"

    def validate_api_connection(self) -> bool:
        """模拟API连接验证"""
        return True