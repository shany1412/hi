"""
课件接口模型
定义课件生成相关的请求和响应模型
"""
from pydantic import BaseModel
from typing import Optional

class CoursewareGenerateRequest(BaseModel):
    """课件生成请求模型"""
    session_id: str

class CoursewareGenerateResponseData(BaseModel):
    """课件生成响应数据模型"""
    ppt_path: str
    docx_path: str

class ApiResponse(BaseModel):
    """统一API响应模型"""
    code: int
    msg: str
    data: Optional[dict] = None