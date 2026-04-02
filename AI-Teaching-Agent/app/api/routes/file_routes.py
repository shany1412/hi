"""
文件接口路由
处理文件上传相关的API请求
"""
import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.file_models import ApiResponse
from app.config import settings
from app.utils.logger import logger

router = APIRouter()

@router.post("/upload", response_model=ApiResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    上传参考资料接口
    返回file_id

    Args:
        file: 上传的文件

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Received file upload: {file.filename}")

        # 验证文件类型
        allowed_extensions = {'.pdf', '.docx', '.pptx', '.txt', '.jpg', '.png', '.mp4'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="不支持的文件类型")

        # 保存文件
        upload_dir = settings.UPLOADS_DIR
        os.makedirs(upload_dir, exist_ok=True)

        import uuid
        file_id = str(uuid.uuid4())
        file_path = os.path.join(upload_dir, f"{file_id}{file_ext}")

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File saved: {file_path}")

        return ApiResponse(
            code=0,
            msg="success",
            data={"file_id": file_id, "file_path": file_path}
        )

    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{file_id}/parse", response_model=ApiResponse)
async def parse_file(file_id: str):
    """
    触发解析参考资料接口
    异步解析文件

    Args:
        file_id: 文件ID

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Parsing file: {file_id}")

        # 这里应该异步处理文件解析
        # 暂时返回成功状态
        return ApiResponse(
            code=0,
            msg="success",
            data={"status": "parsing", "file_id": file_id}
        )

    except Exception as e:
        logger.error(f"File parse error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{file_id}/parsed-content", response_model=ApiResponse)
async def get_parsed_content(file_id: str):
    """
    获取解析后的内容摘要接口

    Args:
        file_id: 文件ID

    Returns:
        统一API响应
    """
    try:
        # 这里应该返回解析后的内容
        # 暂时返回模拟数据
        return ApiResponse(
            code=0,
            msg="success",
            data={
                "file_id": file_id,
                "content_summary": "这是解析后的内容摘要",
                "status": "completed"
            }
        )

    except Exception as e:
        logger.error(f"Get parsed content error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))