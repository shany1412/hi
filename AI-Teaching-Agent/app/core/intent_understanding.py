"""
意图理解模块
调用AI服务进行意图理解和信息提取
"""
from typing import Dict, Any, List
from app.services.ai_client import ai_client
from app.utils.logger import logger

class IntentUnderstanding:
    """意图理解类"""

    async def understand_intent(self, message: str, conversation_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        理解用户意图

        Args:
            message: 用户输入消息
            conversation_history: 对话历史

        Returns:
            意图数据字典
        """
        try:
            if conversation_history is None:
                conversation_history = []

            # 调用AI客户端提取教学意图
            result = await ai_client.extract_teaching_intent(conversation_history, message)

            logger.info(f"Intent understanding result: {result}")
            return result

        except Exception as e:
            logger.error(f"Intent understanding failed: {str(e)}")
            return {
                "topic": "",
                "knowledge_points": [],
                "teaching_logic": "",
                "key_points": [],
                "difficult_points": [],
                "duration": "",
                "style": "",
                "interactive_design": "",
                "reference_materials": []
            }

# 全局意图理解实例
intent_understanding = IntentUnderstanding()