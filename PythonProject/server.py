"""FastAPI server for AI Teaching Agent."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.services.llm_service import LLMService

app = FastAPI(title="AI教学智能体API", version="1.0.0")

llm_service = LLMService()


class ChatRequest(BaseModel):
    messages: List[dict]
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    model: str
    provider: str


@app.get("/")
async def root():
    return {"message": "AI教学智能体API", "status": "running"}


@app.get("/info")
async def get_info():
    return {
        "model": llm_service.get_model_name(),
        "provider": llm_service.get_provider()
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        response = llm_service.chat(
            messages=request.messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        return ChatResponse(
            response=response,
            model=llm_service.get_model_name(),
            provider=llm_service.get_provider()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)