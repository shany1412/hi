"""LLM Service - Unified LLM interface supporting multiple providers."""

import json
import time
from typing import Any, Dict, List, Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.outputs import ChatGeneration

from app.config import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LLMService:
    """Unified LLM service supporting OpenAI, Zhipu, and Qwen."""

    def __init__(self):
        """Initialize LLM service with configuration."""
        self.settings = get_settings()
        self._client = None
        self._init_client()

    def _init_client(self):
        """Initialize the LLM client based on provider configuration."""
        provider = self.settings.LLM_PROVIDER.lower()
        model = self.settings.LLM_MODEL

        logger.info(f"Initializing LLM client: provider={provider}, model={model}")

        try:
            if provider == "openai":
                self._client = ChatOpenAI(
                    model=model,
                    api_key=self.settings.OPENAI_API_KEY,
                    temperature=0.7,
                    max_tokens=4000,
                )
            elif provider == "zhipu":
                self._client = ChatOpenAI(
                    model=model,
                    api_key=self.settings.ZHIPU_API_KEY,
                    base_url="https://open.bigmodel.cn/api/paas/v4",
                    temperature=0.7,
                    max_tokens=4000,
                )
            elif provider == "qwen":
                self._client = ChatOpenAI(
                    model=model,
                    api_key=self.settings.QWEN_API_KEY,
                    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                    temperature=0.7,
                    max_tokens=4000,
                )
            else:
                raise ValueError(f"Unsupported LLM provider: {provider}")

            logger.info(f"LLM client initialized successfully for {provider}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {e}")
            raise

    def _retry_with_backoff(self, func, max_retries: int = 3) -> Any:
        """Execute function with exponential backoff retry."""
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                wait_time = 2 ** attempt
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Attempt {attempt + 1} failed: {e}. "
                        f"Retrying in {wait_time}s..."
                    )
                    time.sleep(wait_time)
                else:
                    logger.error(f"All {max_retries} attempts failed: {e}")
                    raise

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Send a chat request and get the response text.

        Args:
            messages: List of message dicts with 'role' and 'content' keys.
                     Example: [{"role": "system", "content": "You are helpful"},
                              {"role": "user", "content": "Hello"}]
            temperature: Sampling temperature (0-2). Higher = more creative.
            max_tokens: Maximum tokens in response.

        Returns:
            The response text content.
        """
        if not messages:
            raise ValueError("Messages cannot be empty")

        def _call():
            langchain_messages = self._convert_messages(messages)

            if temperature is not None:
                self._client.temperature = temperature
            if max_tokens is not None:
                self._client.max_tokens = max_tokens

            response = self._client.invoke(langchain_messages)
            return response.content

        logger.info(f"Sending chat request with {len(messages)} messages")
        result = self._retry_with_backoff(_call)
        logger.info(f"Chat response received: {len(result)} chars")
        return result

    def chat_with_json(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Send a chat request and force JSON response.

        Args:
            messages: List of message dicts with 'role' and 'content' keys.
            temperature: Sampling temperature (0-2).
            max_tokens: Maximum tokens in response.

        Returns:
            Parsed JSON response as a dictionary.
        """
        if not messages:
            raise ValueError("Messages cannot be empty")

        system_msg = messages[0] if messages[0].get("role") == "system" else None
        user_msg = messages[-1] if messages[-1].get("role") == "user" else None

        json_prompt = (
            "你必须返回有效的JSON格式，不要包含任何其他文字或解释。"
            "JSON必须是可以被json.loads()解析的。"
            "确保使用双引号，不要使用单引号。"
        )

        if system_msg:
            modified_messages = [
                {"role": "system", "content": system_msg["content"] + "\n\n" + json_prompt}
            ] + [m for m in messages if m != system_msg and m != user_msg]
            if user_msg:
                modified_messages.append(user_msg)
        else:
            modified_messages = [
                {"role": "system", "content": json_prompt}
            ] + messages

        response_text = self.chat(modified_messages, temperature, max_tokens)

        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        elif response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        response_text = response_text.strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw response: {response_text}")
            raise ValueError(f"Response is not valid JSON: {response_text[:200]}")

    def _convert_messages(self, messages: List[Dict[str, str]]) -> List:
        """Convert message dicts to LangChain message objects."""
        langchain_messages = []
        for msg in messages:
            role = msg.get("role", "user").lower()
            content = msg.get("content", "")

            if role == "system":
                langchain_messages.append(SystemMessage(content=content))
            elif role in ["user", "human"]:
                langchain_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                langchain_messages.append(AIMessage(content=content))
            else:
                langchain_messages.append(HumanMessage(content=content))

        return langchain_messages

    def get_model_name(self) -> str:
        """Get the current model name."""
        return self.settings.LLM_MODEL

    def get_provider(self) -> str:
        """Get the current provider name."""
        return self.settings.LLM_PROVIDER