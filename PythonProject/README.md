  # AI教学智能体核心能力底座

> 多模态AI互动式教学智能体的核心基础设施层

## 项目简介

本项目是"多模态AI互动式教学智能体"的核心基础设施层，负责封装所有AI相关能力，为上层业务逻辑提供统一、稳定、高效的AI服务接口。

### 核心功能

- **大语言模型服务(LLM)** - 支持OpenAI、智谱AI、通义千问多厂商切换
- **向量化服务(Embedding)** - 支持OpenAI Embedding和本地模型
- **向量数据库(Vector DB)** - 基于FAISS的向量存储与检索
- **RAG检索** - 知识库检索增强生成
- **文件解析** - PDF、Word、PPT、图片、视频多格式解析
- **语音识别(ASR)** - Whisper语音转文字
- **视觉理解(Vision)** - 图片/视频内容理解
- **对话上下文管理** - 多轮对话支持
- **教学要素提取** - 结构化提取教学目标、知识点、重点难点
- **质量检查** - 课件逻辑结构、内容相关性、图文平衡检查
- **反馈分析** - 修改意见理解与差异分析
- **动画/游戏生成** - Manim动画脚本和HTML5互动游戏

## 技术栈

| 类别 | 技术选型 |
|------|----------|
| 编程语言 | Python 3.10+ |
| Web框架 | FastAPI (可选) |
| 大模型框架 | LangChain |
| 大模型提供商 | OpenAI、智谱AI、通义千问 |
| 向量化模型 | OpenAI Embeddings / BAAI/bge-large-zh |
| 向量数据库 | FAISS |
| 语音识别 | Whisper |

## 目录结构

```
PythonProject/
├── app/
│   ├── __init__.py
│   ├── config.py                      # 配置管理
│   │
│   ├── services/                      # AI能力封装
│   │   ├── __init__.py
│   │   ├── llm_service.py            # 大语言模型
│   │   ├── embedding_service.py       # 向量化服务
│   │   ├── vector_db_service.py      # 向量数据库
│   │   ├── asr_service.py            # 语音识别
│   │   ├── vision_service.py         # 图像/视频理解
│   │   ├── context_service.py        # 对话上下文管理
│   │   ├── animation_service.py      # 动画生成
│   │   ├── game_service.py          # 小游戏生成
│   │   └── file_parsers/            # 文件解析器
│   │       ├── __init__.py
│   │       ├── pdf_parser.py
│   │       ├── docx_parser.py
│   │       ├── pptx_parser.py
│   │       ├── image_parser.py
│   │       └── video_parser.py
│   │
│   ├── core/                         # AI核心逻辑
│   │   ├── __init__.py
│   │   ├── rag_retriever.py          # RAG检索
│   │   ├── multimodal_processor.py  # 多模态处理
│   │   ├── intent_extractor.py      # 教学要素提取
│   │   ├── quality_checker.py       # 质量检查
│   │   └── feedback_analyzer.py     # 反馈分析
│   │
│   └── utils/                        # 工具函数
│       ├── __init__.py
│       ├── file_utils.py
│       ├── text_utils.py
│       └── logger.py
│
├── data/                             # 数据存储
│   ├── uploads/                      # 用户上传文件
│   ├── knowledge_base/               # 本地知识库
│   │   ├── raw/                      # 原始资料
│   │   ├── processed/                # 处理后数据
│   │   └── index/                   # 向量索引
│   └── sessions/                     # 对话历史
│
├── scripts/                          # 工具脚本
│   └── init_knowledge_base.py        # 知识库初始化
│
├── tests/                            # 测试
│   ├── test_services/
│   └── test_core/
│
├── requirements.txt                  # 依赖
├── .env.example                      # 环境变量模板
└── README.md                         # 说明文档
```

## 快速开始

### 1. 安装依赖

```bash
cd PythonProject
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入你的 API Key
```

### 3. 初始化知识库(可选)

```bash
# 将需要导入的知识文件放到 data/knowledge_base/raw/ 目录
# 然后运行初始化脚本

python scripts/init_knowledge_base.py

# 强制重建索引
python scripts/init_knowledge_base.py --force
```

## 使用示例

### 基础服务调用

```python
# 导入所需服务
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.vector_db_service import VectorDBService
from app.core.rag_retriever import RAGRetriever
from app.core.intent_extractor import IntentExtractor

# LLM 调用
llm = LLMService()
response = llm.chat([
    {"role": "system", "content": "你是一个教学助手"},
    {"role": "user", "content": "请解释勾股定理"}
])
print(response)

# 向量化
embedding = EmbeddingService()
vector = embedding.embed_text("勾股定理")
print(f"向量维度: {len(vector)}")

# 知识检索
rag = RAGRetriever()
results = rag.retrieve("什么是勾股定理", top_k=3)
for r in results:
    print(r["text"])

# 教学要素提取
extractor = IntentExtractor()
result = extractor.extract_teaching_elements(
    "做一个勾股定理课件，重点是证明过程，风格活泼"
)
print(result)
```

### 文件处理

```python
from app.core.multimodal_processor import MultimodalProcessor

processor = MultimodalProcessor()

# 处理 PDF
result = processor.process_file("document.pdf")
print(result["text"])

# 处理图片
result = processor.process_file("image.jpg", use_vision=True)
print(result["vision_description"])
```

### 质量检查

```python
from app.core.quality_checker import QualityChecker

checker = QualityChecker()

# 综合检查
report = checker.check_all(ppt_content, teaching_intent)
print(f"质量评分: {report['score']}")
print(f"问题: {report['issues']}")
print(f"建议: {report['suggestions']}")
```

### 游戏生成

```python
from app.services.game_service import GameService

game_service = GameService()

# 生成测验游戏
html = game_service.generate_game_html(
    knowledge_point="勾股定理",
    game_type="quiz",
    question_count=5
)

# 保存到文件
game_service.save_game(html, "quiz_game.html")
```

## 配置说明

### .env 配置项

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| OPENAI_API_KEY | OpenAI API Key | - |
| ZHIPU_API_KEY | 智谱AI API Key | - |
| QWEN_API_KEY | 通义千问 API Key | - |
| LLM_PROVIDER | LLM提供商 | openai |
| LLM_MODEL | LLM模型 | gpt-4 |
| EMBEDDING_PROVIDER | Embedding提供商 | openai |
| EMBEDDING_MODEL | OpenAI Embedding模型 | text-embedding-3-small |
| LOCAL_EMBEDDING_MODEL | 本地Embedding模型 | BAAI/bge-large-zh |
| VECTOR_DIMENSION | 向量维度 | 1536 |
| WHISPER_MODEL | Whisper模型 | base |
| LOG_LEVEL | 日志级别 | INFO |

## API 接口

如需HTTP API方式调用，可参考以下接口定义：

```
/internal/llm/chat      POST  LLM对话
/internal/llm/json      POST  LLM返回JSON
/internal/embedding     POST  文本向量化
/internal/rag/retrieve  POST  知识检索
/internal/file/parse    POST  文件解析
/internal/intent/extract POST 教学要素提取
/internal/quality/check POST 质量检查
/internal/game/generate POST 游戏生成
/internal/feedback/analyze POST 修改意见分析
/health               GET  健康检查
```

## 开发指南

### 添加新的LLM提供商

在 `app/services/llm_service.py` 中添加新的提供商分支：

```python
elif provider == "new_provider":
    self._client = ChatOpenAI(
        model=model,
        api_key=self.settings.NEW_PROVIDER_API_KEY,
        base_url="https://api.newprovider.com/v1",
        ...
    )
```

### 添加新的文件解析器

在 `app/services/file_parsers/` 目录下创建新的解析器文件，并注册到 `MultimodalProcessor.FILE_TYPE_MAP`。

## 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_services/test_llm_service.py

# 运行集成测试(需要API Key)
pytest -m integration
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！