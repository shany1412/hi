"""
对话管理模块
实现多轮对话控制和信息收集
"""
import json
import os
from typing import Dict, Any, List
from app.core.intent_understanding import intent_understanding
from app.config import settings
from app.utils.logger import logger

class ChatManager:
    """对话管理类"""

    def __init__(self):
        """初始化对话管理器"""
        self.sessions_dir = settings.SESSIONS_DIR
        os.makedirs(self.sessions_dir, exist_ok=True)

    def load_session(self, session_id: str) -> Dict[str, Any]:
        """
        加载会话数据

        Args:
            session_id: 会话ID

        Returns:
            会话数据字典
        """
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        if os.path.exists(session_file):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load session {session_id}: {str(e)}")

        # 返回默认会话数据
        return {
            "session_id": session_id,
            "messages": [],
            "confirmed_requirements": {},
            "pending_questions": []
        }

    def save_session(self, session_data: Dict[str, Any]):
        """
        保存会话数据

        Args:
            session_data: 会话数据
        """
        session_id = session_data["session_id"]
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")

        try:
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Session {session_id} saved")
        except Exception as e:
            logger.error(f"Failed to save session {session_id}: {str(e)}")

    def is_info_complete(self, requirements: Dict[str, Any]) -> bool:
        """
        判断信息是否完整

        Args:
            requirements: 需求数据

        Returns:
            是否完整
        """
        required_fields = ["topic", "knowledge_points", "teaching_logic", "duration"]
        # 检查所有必填字段是否存在且非空
        for field in required_fields:
            value = requirements.get(field)
            if not value or (isinstance(value, (str, list)) and not value):
                return False
        return True

    def generate_clarification_questions(self, requirements: Dict[str, Any]) -> List[str]:
        """
        生成澄清问题

        Args:
            requirements: 当前需求数据

        Returns:
            澄清问题列表
        """
        questions = []
        if not requirements.get("topic"):
            questions.append("请告诉我您要讲授的主题或知识点是什么？")
        if not requirements.get("knowledge_points"):
            questions.append("这个主题包含哪些具体的知识点？")
        if not requirements.get("teaching_logic"):
            questions.append("您希望按照什么顺序来讲解这些内容？")
        if not requirements.get("duration"):
            questions.append("这节课的时长是多少？")
        if not requirements.get("style"):
            questions.append("您希望课件的风格是什么样的？（例如：简约、生动、学术等）")
        return questions

    async def process_message(self, session_id: str, message: str) -> Dict[str, Any]:
        """
        处理用户消息

        Args:
            session_id: 会话ID
            message: 用户消息

        Returns:
            响应数据
        """
        try:
            # 加载会话
            session_data = self.load_session(session_id)

            # 确保pending_questions存在
            if "pending_questions" not in session_data:
                session_data["pending_questions"] = []

            # 添加用户消息到历史
            session_data["messages"].append({
                "role": "user",
                "content": message,
                "timestamp": None  # 可以添加时间戳
            })

            # 确保confirmed_requirements存在
            if "confirmed_requirements" not in session_data:
                session_data["confirmed_requirements"] = {}

            # 检查是否有待处理的问题
            if session_data["pending_questions"]:
                # 处理用户对澄清问题的回答
                # 这里简化处理，假设用户回答了所有问题
                session_data["pending_questions"] = []
                # 重新提取意图
                current_intent = await intent_understanding.understand_intent(
                    message, 
                    session_data["messages"]
                )
                # 合并到confirmed_requirements
                for key, value in current_intent.items():
                    if value:
                        session_data["confirmed_requirements"][key] = value
            else:
                # 正常意图提取
                current_intent = await intent_understanding.understand_intent(
                    message, 
                    session_data["messages"]
                )
                # 合并信息
                for key, value in current_intent.items():
                    if value:
                        session_data["confirmed_requirements"][key] = value

            # 检查信息完整性
            info_complete = self.is_info_complete(session_data["confirmed_requirements"])

            if info_complete:
                reply = "信息收集完成！您可以确认需求并开始生成课件。"
            else:
                # 生成澄清问题
                questions = self.generate_clarification_questions(session_data["confirmed_requirements"])
                session_data["pending_questions"] = questions
                reply = "为了更好地为您生成课件，请回答以下问题：\n" + "\n".join(f"{i+1}. {q}" for i, q in enumerate(questions))

            # 添加AI回复到历史
            session_data["messages"].append({
                "role": "assistant",
                "content": reply,
                "timestamp": None
            })

            # 保存会话
            self.save_session(session_data)

            logger.info(f"Processed message for session {session_id}, complete: {info_complete}")

            return {
                "reply": reply,
                "confirmed_requirements": session_data["confirmed_requirements"],
                "pending_questions": session_data["pending_questions"],
                "info_complete": info_complete
            }

        except Exception as e:
            logger.error(f"Failed to process message: {str(e)}")
            return {
                "reply": "处理消息时出现错误，请重试。",
                "confirmed_requirements": {},
                "pending_questions": [],
                "info_complete": False
            }

    async def confirm_requirements(self, session_id: str) -> Dict[str, Any]:
        """
        确认需求

        Args:
            session_id: 会话ID

        Returns:
            确认后的需求
        """
        session_data = self.load_session(session_id)
        # 标记为已确认，可以添加时间戳等
        session_data["confirmed_requirements"]["confirmed"] = True
        self.save_session(session_data)
        return session_data["confirmed_requirements"]

# 全局对话管理器实例
chat_manager = ChatManager()