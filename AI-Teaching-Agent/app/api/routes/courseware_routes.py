"""
课件接口路由
处理课件生成相关的API请求
"""
from fastapi import APIRouter, HTTPException
from app.models.courseware_models import CoursewareGenerateRequest, ApiResponse
from app.api.dependencies import get_chat_manager, get_courseware_generator
from app.utils.logger import logger

router = APIRouter()

@router.post("/generate/{session_id}", response_model=ApiResponse)
async def generate_courseware(session_id: str):
    """
    课件生成接口
    根据确认的需求生成课件

    Args:
        session_id: 会话ID

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Generating courseware for session: {session_id}")

        chat_manager = get_chat_manager()
        courseware_generator = get_courseware_generator()

        # 加载会话数据
        session_data = chat_manager.load_session(session_id)

        # 检查需求是否已确认
        confirmed_requirements = session_data.get("confirmed_requirements", {})
        if not confirmed_requirements.get("confirmed", False):
            raise HTTPException(status_code=400, detail="需求尚未确认，无法生成课件")

        # 生成课件
        result = await courseware_generator.generate_courseware(session_id, confirmed_requirements)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])

        return ApiResponse(
            code=0,
            msg="success",
            data=result
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Courseware generate error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/preview/{session_id}/{file_type}", response_model=ApiResponse)
async def preview_courseware(session_id: str, file_type: str):
    """
    预览课件接口
    返回课件文件流或HTML预览

    Args:
        session_id: 会话ID
        file_type: 文件类型 (pptx/docx/html)

    Returns:
        统一API响应
    """
    try:
        # 这里简化实现，实际应该返回文件流或预览URL
        return ApiResponse(
            code=0,
            msg="success",
            data={"preview_url": f"/generated/{session_id}/preview.{file_type}"}
        )

    except Exception as e:
        logger.error(f"Preview courseware error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/modify/{session_id}", response_model=ApiResponse)
async def modify_courseware(session_id: str, modification_request: str, file_type: str = "pptx"):
    """
    修改课件接口

    Args:
        session_id: 会话ID
        modification_request: 修改请求
        file_type: 文件类型

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Modifying courseware for session: {session_id}")

        courseware_generator = get_courseware_generator()

        result = await courseware_generator.modify_courseware(session_id, modification_request, file_type)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])

        return ApiResponse(
            code=0,
            msg="success",
            data=result
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Modify courseware error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/export/{session_id}/{file_type}")
async def export_courseware(session_id: str, file_type: str):
    """
    下载课件接口

    Args:
        session_id: 会话ID
        file_type: 文件类型

    Returns:
        文件流
    """
    try:
        # 这里应该返回实际的文件流
        from fastapi.responses import FileResponse
        file_path = f"data/generated/{session_id}/file.{file_type}"
        return FileResponse(file_path, filename=f"courseware.{file_type}")

    except Exception as e:
        logger.error(f"Export courseware error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))