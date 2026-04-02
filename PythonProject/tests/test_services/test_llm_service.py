"""Tests for LLM Service."""

import pytest
from unittest.mock import Mock, patch, MagicMock


class TestLLMService:
    """Test cases for LLMService."""

    def test_llm_service_initialization(self):
        """Test LLM service can be initialized."""
        from app.services.llm_service import LLMService

        with patch("app.services.llm_service.get_settings") as mock_settings:
            mock_settings.return_value.LLM_PROVIDER = "openai"
            mock_settings.return_value.LLM_MODEL = "gpt-4"
            mock_settings.return_value.OPENAI_API_KEY = "test-key"

            with patch("app.services.llm_service.ChatOpenAI"):
                service = LLMService()
                assert service is not None
                assert service.get_provider() == "openai"
                assert service.get_model_name() == "gpt-4"

    @patch("app.services.llm_service.ChatOpenAI")
    def test_chat_returns_text(self, mock_chat):
        """Test chat method returns text response."""
        from app.services.llm_service import LLMService

        mock_response = Mock()
        mock_response.content = "这是一个测试回答"

        mock_client = Mock()
        mock_client.invoke.return_value = mock_response

        mock_chat.return_value = mock_client

        with patch("app.services.llm_service.get_settings") as mock_settings:
            mock_settings.return_value.LLM_PROVIDER = "openai"
            mock_settings.return_value.LLM_MODEL = "gpt-4"
            mock_settings.return_value.OPENAI_API_KEY = "test-key"

            service = LLMService()
            service._client = mock_client

            messages = [{"role": "user", "content": "你好"}]
            response = service.chat(messages)

            assert response == "这是一个测试回答"
            assert isinstance(response, str)

    @patch("app.services.llm_service.ChatOpenAI")
    def test_chat_with_json(self, mock_chat):
        """Test chat_with_json returns parsed JSON."""
        from app.services.llm_service import LLMService

        mock_response = Mock()
        mock_response.content = '{"key": "value", "number": 42}'

        mock_client = Mock()
        mock_client.invoke.return_value = mock_response

        mock_chat.return_value = mock_client

        with patch("app.services.llm_service.get_settings") as mock_settings:
            mock_settings.return_value.LLM_PROVIDER = "openai"
            mock_settings.return_value.LLM_MODEL = "gpt-4"
            mock_settings.return_value.OPENAI_API_KEY = "test-key"

            service = LLMService()
            service._client = mock_client

            messages = [{"role": "user", "content": "返回JSON"}]
            response = service.chat_with_json(messages)

            assert response["key"] == "value"
            assert response["number"] == 42

    def test_chat_empty_messages_raises_error(self):
        """Test that empty messages raises ValueError."""
        from app.services.llm_service import LLMService

        with patch("app.services.llm_service.get_settings") as mock_settings:
            mock_settings.return_value.LLM_PROVIDER = "openai"
            mock_settings.return_value.LLM_MODEL = "gpt-4"
            mock_settings.return_value.OPENAI_API_KEY = "test-key"

            with patch("app.services.llm_service.ChatOpenAI"):
                service = LLMService()

                with pytest.raises(ValueError):
                    service.chat([])

    def test_message_conversion(self):
        """Test message format conversion."""
        from app.services.llm_service import LLMService

        with patch("app.services.llm_service.get_settings") as mock_settings:
            mock_settings.return_value.LLM_PROVIDER = "openai"
            mock_settings.return_value.LLM_MODEL = "gpt-4"
            mock_settings.return_value.OPENAI_API_KEY = "test-key"

            with patch("app.services.llm_service.ChatOpenAI"):
                service = LLMService()

                messages = [
                    {"role": "system", "content": "你是一个助手"},
                    {"role": "user", "content": "你好"},
                ]

                converted = service._convert_messages(messages)

                assert len(converted) == 2
                assert converted[0].type == "system"
                assert converted[1].type == "human"


class TestLLMServiceIntegration:
    """Integration tests for LLM Service (requires API key)."""

    @pytest.mark.integration
    def test_llm_service_with_real_api(self):
        """Test with real API (requires OPENAI_API_KEY in .env)."""
        from app.services.llm_service import LLMService
        from app.config import get_settings

        settings = get_settings()

        if not settings.OPENAI_API_KEY:
            pytest.skip("OPENAI_API_KEY not configured")

        service = LLMService()

        messages = [{"role": "user", "content": "1+1等于几？"}]
        response = service.chat(messages)

        assert "2" in response or "二" in response
        assert isinstance(response, str)
        assert len(response) > 0