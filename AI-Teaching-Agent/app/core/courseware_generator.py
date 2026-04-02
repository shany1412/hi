"""
课件生成模块
调用A层生成引擎生成课件
"""
import os
import uuid
from typing import Dict, Any
from app.services.ai_client import ai_client
from app.config import settings
from app.utils.logger import logger

class CoursewareGenerator:
    """课件生成器"""

    def __init__(self):
        """初始化生成器"""
        self.generated_dir = settings.GENERATED_DIR
        os.makedirs(self.generated_dir, exist_ok=True)

    async def generate_courseware(self, session_id: str, confirmed_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成课件

        Args:
            session_id: 会话ID
            confirmed_requirements: 确认的需求

        Returns:
            生成结果
        """
        try:
            # 创建会话目录
            session_dir = os.path.join(self.generated_dir, session_id)
            os.makedirs(session_dir, exist_ok=True)

            files = {}

            # 生成PPT
            pptx_data = await ai_client.generate_pptx(confirmed_requirements)
            pptx_filename = f"{uuid.uuid4()}.pptx"
            pptx_path = os.path.join(session_dir, pptx_filename)
            with open(pptx_path, "wb") as f:
                f.write(pptx_data)
            files["pptx"] = pptx_filename

            # 生成DOCX
            docx_data = await ai_client.generate_docx(confirmed_requirements)
            docx_filename = f"{uuid.uuid4()}.docx"
            docx_path = os.path.join(session_dir, docx_filename)
            with open(docx_path, "wb") as f:
                f.write(docx_data)
            files["docx"] = docx_filename

            # 如果有互动设计需求，生成互动内容
            if confirmed_requirements.get("interactive_design"):
                interactive_data = await ai_client.generate_interactive(confirmed_requirements)
                interactive_filename = f"{uuid.uuid4()}.html"
                interactive_path = os.path.join(session_dir, interactive_filename)
                with open(interactive_path, "wb") as f:
                    f.write(interactive_data)
                files["interactive"] = interactive_filename

            logger.info(f"Generated courseware for session {session_id}: {files}")

            return {
                "success": True,
                "files": files,
                "session_dir": session_dir
            }

        except Exception as e:
            logger.error(f"Failed to generate courseware: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "files": {}
            }

    async def modify_courseware(self, session_id: str, modification_request: str, file_type: str = "pptx") -> Dict[str, Any]:
        """
        修改课件

        Args:
            session_id: 会话ID
            modification_request: 修改请求
            file_type: 文件类型 (pptx/docx)

        Returns:
            修改结果
        """
        try:
            session_dir = os.path.join(self.generated_dir, session_id)
            if not os.path.exists(session_dir):
                return {"success": False, "error": "Session directory not found"}

            # 查找现有文件（简化处理，取最新的）
            files = os.listdir(session_dir)
            target_files = [f for f in files if f.endswith(f".{file_type}")]
            if not target_files:
                return {"success": False, "error": f"No {file_type} file found"}

            original_path = os.path.join(session_dir, target_files[0])

            if file_type == "pptx":
                modified_data = await ai_client.modify_pptx(original_path, modification_request)
            elif file_type == "docx":
                modified_data = await ai_client.modify_docx(original_path, modification_request)
            else:
                return {"success": False, "error": "Unsupported file type"}

            # 保存修改后的文件
            modified_filename = f"modified_{uuid.uuid4()}.{file_type}"
            modified_path = os.path.join(session_dir, modified_filename)
            with open(modified_path, "wb") as f:
                f.write(modified_data)

            return {
                "success": True,
                "modified_file": modified_filename
            }

        except Exception as e:
            logger.error(f"Failed to modify courseware: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

# 全局课件生成器实例
courseware_generator = CoursewareGenerator()