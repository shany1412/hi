"""
文件接口模型
定义文件上传相关的请求和响应模型
"""
from pydantic import BaseModel
from typing import Optional

class FileUploadResponseData(BaseModel):
    """文件上传响应数据模型"""
    file_path: str

class ApiResponse(BaseModel):
    """统一API响应模型"""
    code: int
    msg: str
    data: Optional[dict] = None