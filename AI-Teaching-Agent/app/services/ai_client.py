"""
AI客户端模块
直接使用本地服务，替代HTTP调用
"""
import os
import json
from typing import Dict, Any, List, Optional
from app.config import settings
from app.utils.logger import logger
from app.services.llm_service import LLMService
from app.services.ppt_generator import PPTGenerator
from app.services.embedding_service import EmbeddingService
from app.services.vector_db_service import VectorDBService

class AIClient:
    """AI客户端类，直接使用本地服务"""

    def __init__(self):
        self.debug = settings.DEBUG
        self.llm_service = LLMService()
        self.ppt_generator = PPTGenerator()
        self.embedding_service = EmbeddingService()
        self.vector_db_service = VectorDBService()

    async def chat_completion(self, messages: List[Dict[str, str]], stream: bool = False) -> str:
        """普通对话，返回文本"""
        if self.debug:
            return "这是模拟的对话回复。"

        try:
            response = self.llm_service.chat(messages)
            return response
        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            return "对话服务暂时不可用。"

    async def extract_teaching_intent(self, conversation_history: List[Dict[str, str]], current_message: str) -> Dict[str, Any]:
        """教学意图提取，返回结构化JSON"""
        if self.debug:
            # 简单的轮询机制，每次调用返回不同的内容
            import random
            
            # 随机选择一个主题
            topics = [
                {
                    "topic": "离散数学（命题逻辑）",
                    "knowledge_points": ["命题定义", "逻辑连接词", "真值表", "命题推理"],
                    "teaching_logic": "从基础概念到推理方法",
                    "key_points": ["命题真值", "逻辑等价", "推理规则"],
                    "difficult_points": ["量词逻辑", "自然推理系统"],
                    "duration": "45分钟",
                    "style": "学术极简风",
                    "interactive_design": "课堂小练习",
                    "reference_materials": []
                },
                {
                    "topic": "函数",
                    "knowledge_points": ["函数定义", "函数性质", "函数图像", "函数应用"],
                    "teaching_logic": "先定义后性质，再到应用",
                    "key_points": ["定义域", "值域", "单调性", "奇偶性"],
                    "difficult_points": ["复合函数", "反函数"],
                    "duration": "45分钟",
                    "style": "生动形象",
                    "interactive_design": "函数图像绘制游戏",
                    "reference_materials": []
                },
                {
                    "topic": "英语语法",
                    "knowledge_points": ["时态", "语态", "从句", "虚拟语气"],
                    "teaching_logic": "从基础时态到复杂句式",
                    "key_points": ["现在完成时", "被动语态", "定语从句"],
                    "difficult_points": ["虚拟语气", "非谓语动词"],
                    "duration": "45分钟",
                    "style": "互动式教学",
                    "interactive_design": "语法练习游戏",
                    "reference_materials": []
                },
                {
                    "topic": "物理学（力学）",
                    "knowledge_points": ["牛顿运动定律", "动量守恒", "能量守恒", "圆周运动"],
                    "teaching_logic": "从基本概念到应用",
                    "key_points": ["牛顿第二定律", "动能定理"],
                    "difficult_points": ["向心力", "动量守恒定律应用"],
                    "duration": "45分钟",
                    "style": "实验导向",
                    "interactive_design": "物理模拟实验",
                    "reference_materials": []
                }
            ]
            
            # 随机返回一个主题
            return random.choice(topics)

        try:
            # 构建消息列表
            messages = [
                {
                    "role": "system",
                    "content": "你是一个教学意图提取助手，需要从对话历史和当前消息中提取教学相关的意图信息。"
                }
            ] + conversation_history + [
                {
                    "role": "user",
                    "content": f"从以下消息中提取教学意图：{current_message}"
                }
            ]
            
            # 调用LLM服务获取JSON响应
            result = self.llm_service.chat_with_json(messages)
            return result
        except Exception as e:
            logger.error(f"Intent extraction failed: {e}")
            return {}

    async def rag_query(self, query: str, context: Optional[Dict] = None) -> str:
        """本地知识库检索"""
        if self.debug:
            return "这是模拟的RAG检索结果。"

        try:
            # 这里可以实现本地RAG检索逻辑
            # 暂时返回模拟结果
            return f"RAG检索结果: {query}"
        except Exception as e:
            logger.error(f"RAG query failed: {e}")
            return ""

    async def parse_reference(self, file_content: bytes, file_type: str) -> Dict[str, Any]:
        """解析参考资料"""
        if self.debug:
            return {"content": "模拟解析的内容", "type": file_type}

        try:
            # 这里可以实现文件解析逻辑
            # 暂时返回模拟结果
            return {"content": "解析的内容", "type": file_type}
        except Exception as e:
            logger.error(f"Parse reference failed: {e}")
            return {}

    async def generate_pptx(self, instruction_set: Dict[str, Any]) -> bytes:
        """生成PPT，返回文件二进制数据"""
        if self.debug:
            # 返回模拟的PPT数据
            return b"mock pptx data"

        try:
            # 调用本地PPT生成服务
            result = await self.ppt_generator.generate_pptx(instruction_set)
            return result
        except Exception as e:
            logger.error(f"Generate PPTX failed: {e}")
            raise

    async def generate_docx(self, instruction_set: Dict[str, Any]) -> bytes:
        """生成Word教案，返回文件二进制数据"""
        if self.debug:
            return b"mock docx data"

        try:
            # 调用本地DOCX生成服务
            # 暂时返回模拟结果
            return b"mock docx data"
        except Exception as e:
            logger.error(f"Generate DOCX failed: {e}")
            raise

    async def generate_interactive(self, interactive_spec: Dict[str, Any]) -> bytes:
        """生成动画/小游戏，返回HTML/GIF/MP4数据"""
        if self.debug:
            return b"<html>mock interactive</html>"

        try:
            # 调用本地互动内容生成服务
            # 暂时返回模拟结果
            return b"<html>interactive content</html>"
        except Exception as e:
            logger.error(f"Generate interactive failed: {e}")
            raise

    async def modify_pptx(self, original_pptx_path: str, modification_request: str) -> bytes:
        """修改PPT，返回新文件二进制数据"""
        if self.debug:
            return b"modified mock pptx data"

        try:
            # 调用本地PPT修改服务
            # 暂时返回模拟结果
            return b"modified mock pptx data"
        except Exception as e:
            logger.error(f"Modify PPTX failed: {e}")
            raise

    async def modify_docx(self, original_docx_path: str, modification_request: str) -> bytes:
        """修改教案，返回新文件二进制数据"""
        if self.debug:
            return b"modified mock docx data"

        try:
            # 调用本地DOCX修改服务
            # 暂时返回模拟结果
            return b"modified mock docx data"
        except Exception as e:
            logger.error(f"Modify DOCX failed: {e}")
            raise

# 全局AI客户端实例
ai_client = AIClient()