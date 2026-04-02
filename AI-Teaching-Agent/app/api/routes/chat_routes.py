"""
对话接口路由
处理聊天相关的API请求
"""
from fastapi import APIRouter, HTTPException
from app.models.chat_models import ChatRequest, ApiResponse
from app.api.dependencies import get_chat_manager
from app.utils.logger import logger

router = APIRouter()

@router.post("/send", response_model=ApiResponse)
async def send_message(request: ChatRequest):
    """
    发送消息接口
    处理用户消息，进行多轮对话和意图理解

    Args:
        request: 聊天请求

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Received chat request: session_id={request.session_id}, message={request.message}")

        # 获取对话管理器
        chat_manager = get_chat_manager()

        # 处理消息
        result = await chat_manager.process_message(request.session_id, request.message)

        # 构建响应
        response_data = {
            "reply": result["reply"],
            "confirmed_requirements": result["confirmed_requirements"],
            "pending_questions": result["pending_questions"],
            "info_complete": result["info_complete"]
        }

        logger.info(f"Chat response: {response_data}")

        return ApiResponse(
            code=0,
            msg="success",
            data=response_data
        )

    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/confirm/{session_id}", response_model=ApiResponse)
async def confirm_requirements(session_id: str):
    """
    确认需求接口
    教师确认最终需求，触发课件生成

    Args:
        session_id: 会话ID

    Returns:
        统一API响应
    """
    try:
        logger.info(f"Confirming requirements for session: {session_id}")

        chat_manager = get_chat_manager()
        session_data = chat_manager.load_session(session_id)
        
        # 确保confirmed_requirements存在
        if "confirmed_requirements" not in session_data:
            session_data["confirmed_requirements"] = {}
            
        confirmed = await chat_manager.confirm_requirements(session_id)

        return ApiResponse(
            code=0,
            msg="success",
            data={"confirmed_requirements": confirmed}
        )

    except Exception as e:
        logger.error(f"Confirm requirements error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{session_id}", response_model=ApiResponse)
async def get_chat_history(session_id: str):
    """
    获取会话历史接口

    Args:
        session_id: 会话ID

    Returns:
        统一API响应
    """
    try:
        chat_manager = get_chat_manager()
        session_data = chat_manager.load_session(session_id)

        return ApiResponse(
            code=0,
            msg="success",
            data={
                "messages": session_data["messages"],
                "confirmed_requirements": session_data["confirmed_requirements"],
                "pending_questions": session_data["pending_questions"]
            }
        )

    except Exception as e:
        logger.error(f"Get chat history error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))