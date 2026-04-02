"""
API依赖项
提供共享的依赖注入功能
"""
from app.core.chat_manager import ChatManager
from app.core.courseware_generator import CoursewareGenerator

# 全局ChatManager实例
_chat_manager = None
# 全局CoursewareGenerator实例
_courseware_generator = None

def get_chat_manager() -> ChatManager:
    """
    获取ChatManager实例
    使用单例模式确保全局只有一个实例
    
    Returns:
        ChatManager: 对话管理器实例
    """
    global _chat_manager
    if _chat_manager is None:
        _chat_manager = ChatManager()
    return _chat_manager

def get_courseware_generator() -> CoursewareGenerator:
    """
    获取CoursewareGenerator实例
    使用单例模式确保全局只有一个实例
    
    Returns:
        CoursewareGenerator: 课件生成器实例
    """
    global _courseware_generator
    if _courseware_generator is None:
        _courseware_generator = CoursewareGenerator()
    return _courseware_generator