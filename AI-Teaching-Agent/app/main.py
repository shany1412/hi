from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

# 导入业务API路由
from app.api.routes.chat_routes import router as chat_router
from app.api.routes.file_routes import router as file_router
from app.api.routes.courseware_routes import router as courseware_router

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="多模态AI互动式教学智能体"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册业务API路由
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(file_router, prefix="/api", tags=["file"])
app.include_router(courseware_router, prefix="/api", tags=["courseware"])

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.APP_VERSION}

# 根路径
@app.get("/")
async def root():
    return {"message": "AI Teaching System API", "version": settings.APP_VERSION}