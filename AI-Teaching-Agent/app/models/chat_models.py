"""
聊天接口模型
定义聊天相关的请求和响应模型
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class ChatRequest(BaseModel):
    """聊天请求模型"""
    session_id: str
    message: str

class ConfirmedRequirements(BaseModel):
    """确认需求模型"""
    topic: str = ""
    knowledge_points: List[str] = []
    teaching_logic: str = ""
    key_points: List[str] = []
    difficult_points: List[str] = []
    duration: str = ""
    style: str = ""
    interactive_design: str = ""
    reference_materials: List[Dict[str, Any]] = []
    confirmed: bool = False

class ChatResponseData(BaseModel):
    """聊天响应数据模型"""
    reply: str
    confirmed_requirements: ConfirmedRequirements
    pending_questions: List[str]
    info_complete: bool

class ApiResponse(BaseModel):
    """统一API响应模型"""
    code: int
    msg: str
    data: Optional[dict] = None