# AI教学智能体

## 项目概述

本项目是一个**多模态AI互动式教学智能体**，整合了核心AI能力和业务逻辑，为用户提供完整的教学辅助功能。

## 功能特点

### 核心AI能力
- **大语言模型服务(LLM)** - 支持OpenAI、智谱AI、通义千问多厂商切换
- **向量化服务(Embedding)** - 支持OpenAI Embedding和本地模型
- **向量数据库(Vector DB)** - 基于FAISS的向量存储与检索
- **RAG检索** - 知识库检索增强生成
- **文件解析** - PDF、Word、PPT、图片、视频多格式解析
- **语音识别(ASR)** - Whisper语音转文字
- **视觉理解(Vision)** - 图片/视频内容理解
- **动画/游戏生成** - Manim动画脚本和HTML5互动游戏

### 业务功能
- **对话管理** - 维护多轮对话状态，自动判断信息完整性
- **意图理解** - 从对话中提取结构化教学需求
- **课件生成** - 生成PPT、Word文档和互动内容
- **文件处理** - 支持上传和解析多种格式的参考资料
- **API接口** - 提供完整的RESTful API给前端
- **异步处理** - 使用Python async/await提高性能
- **灵活配置** - 使用环境变量管理配置

## 技术栈

- **编程语言**：Python 3.10+
- **Web框架**：FastAPI
- **大模型框架**：LangChain
- **大模型提供商**：OpenAI、智谱AI、通义千问
- **向量化模型**：OpenAI Embeddings / BAAI/bge-large-zh
- **向量数据库**：FAISS
- **语音识别**：Whisper
- **文件处理**：PyPDF2、python-docx、python-pptx、OpenCV

## 项目结构

```
AI-Teaching-Agent/
├── app/                    # 主应用目录
│   ├── __init__.py
│   ├── main.py             # 应用入口
│   ├── config.py           # 配置管理
│   ├── api/                # API路由
│   │   ├── __init__.py
│   │   ├── routes/         # 业务API路由
│   │   │   ├── chat_routes.py       # 对话接口
│   │   │   ├── file_routes.py       # 文件接口
│   │   │   └── courseware_routes.py # 课件接口
│   │   └── internal/       # 内部AI服务接口
│   ├── services/           # AI能力服务
│   │   ├── __init__.py
│   │   ├── llm_service.py          # 大语言模型
│   │   ├── embedding_service.py     # 向量化服务
│   │   ├── vector_db_service.py    # 向量数据库
│   │   ├── asr_service.py          # 语音识别
│   │   ├── vision_service.py       # 图像/视频理解
│   │   ├── context_service.py      # 对话上下文管理
│   │   ├── animation_service.py    # 动画生成
│   │   ├── game_service.py         # 小游戏生成
│   │   ├── ai_client.py            # A层调用客户端
│   │   └── file_parsers/           # 文件解析器
│   ├── core/               # 核心逻辑
│   │   ├── __init__.py
│   │   ├── chat_manager.py         # 对话管理
│   │   ├── intent_understanding.py # 意图理解
│   │   ├── courseware_generator.py # 课件生成
│   │   ├── rag_retriever.py        # RAG检索
│   │   ├── multimodal_processor.py # 多模态处理
│   │   ├── quality_checker.py      # 质量检查
│   │   └── feedback_analyzer.py    # 反馈分析
│   ├── models/             # 数据模型
│   │   ├── __init__.py
│   │   ├── chat_models.py
│   │   ├── file_models.py
│   │   └── courseware_models.py
│   └── utils/              # 工具函数
│       ├── __init__.py
│       ├── file_utils.py
│       ├── text_utils.py
│       └── logger.py
├── data/                   # 数据存储
│   ├── uploads/            # 用户上传文件
│   ├── knowledge_base/     # 本地知识库
│   │   ├── raw/            # 原始资料
│   │   ├── processed/      # 处理后数据
│   │   └── index/          # 向量索引
│   ├── sessions/           # 对话历史
│   └── generated/          # 生成的课件
│       ├── pptx/
│       ├── docx/
│       ├── html/
│       ├── gif/
│       └── mp4/
├── scripts/                # 工具脚本
│   └── init_knowledge_base.py # 知识库初始化
├── tests/                  # 测试
│   ├── test_services/      # 服务测试
│   ├── test_core/          # 核心逻辑测试
│   └── test_api/           # API测试
├── requirements.txt        # 依赖
├── .env.example            # 环境变量模板
├── run.py                  # 启动脚本
└── README.md               # 说明文档
```

## 安装和运行

### 1. 安装依赖

```bash
# 进入项目目录
cd AI-Teaching-Agent

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```env
# 应用配置
APP_NAME=AI Teaching System
APP_VERSION=1.0.0
DEBUG=True

# LLM API Keys
OPENAI_API_KEY=your_openai_api_key
ZHIPU_API_KEY=your_zhipu_api_key
QWEN_API_KEY=your_qwen_api_key

# LLM配置
LLM_PROVIDER=openai
LLM_MODEL=gpt-4

# Embedding配置
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
LOCAL_EMBEDDING_MODEL=BAAI/bge-large-zh
VECTOR_DIMENSION=1536

# 其他服务配置
WHISPER_MODEL=base
LOG_LEVEL=INFO
```

### 3. 初始化知识库(可选)

```bash
# 将需要导入的知识文件放到 data/knowledge_base/raw/ 目录
# 然后运行初始化脚本

python scripts/init_knowledge_base.py

# 强制重建索引
python scripts/init_knowledge_base.py --force
```

### 4. 启动服务

```bash
# 启动FastAPI服务
python run.py
```

服务将运行在 `http://localhost:8000`

## API文档

### 访问API文档

- **Swagger文档**：http://localhost:8000/docs
- **ReDoc文档**：http://localhost:8000/redoc

### 主要API接口

#### 对话接口
- `POST /api/send`：发送消息，进行意图理解
- `POST /api/confirm/{session_id}`：确认需求，触发课件生成
- `GET /api/history/{session_id}`：获取会话历史

#### 文件接口
- `POST /api/upload`：上传参考资料
- `POST /api/{file_id}/parse`：解析文件
- `GET /api/{file_id}/parsed-content`：获取解析结果

#### 课件接口
- `POST /api/generate/{session_id}`：生成课件
- `GET /api/preview/{session_id}/{type}`：预览课件
- `POST /api/modify/{session_id}`：修改课件
- `GET /api/export/{session_id}/{type}`：下载课件

#### 健康检查
- `GET /health`：检查服务健康状态

## 测试

### 运行单元测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_api.py -v
```

### 手动测试

1. **启动服务**：`python run.py`
2. **访问Swagger文档**：http://localhost:8000/docs
3. **测试对话接口**：发送消息，检查意图理解
4. **测试课件生成**：确认需求，生成课件
5. **测试文件处理**：上传文件，检查解析结果

## 许可证

本项目采用MIT许可证。

## 贡献

欢迎提交Issue和Pull Request！