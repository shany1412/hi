from app.services.llm_service import LLMService

llm = LLMService()

print(f"当前使用的模型: {llm.get_model_name()}")
print(f"当前使用的提供商: {llm.get_provider()}")
print("-" * 50)

response = llm.chat([
    {"role": "system", "content": "你是一个教学助手"},
    {"role": "user", "content": "请用一句话解释勾股定理"}
])

print("回答:", response)