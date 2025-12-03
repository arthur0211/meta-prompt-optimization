"""Testes para GeminiClient."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.services.gemini_client import GeminiClient, GeminiClientError


def test_gemini_client_init():
    """Testa inicialização do cliente."""
    client = GeminiClient(api_key="test_key")
    assert client.api_key == "test_key"
    assert client.model == "gemini-3-pro-preview"


@patch("src.services.gemini_client.genai.Client")
def test_validate_connection_success(mock_client_class):
    """Testa validação de conexão bem-sucedida."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.text = "Test response"
    mock_client.models.generate_content.return_value = mock_response
    mock_client_class.return_value = mock_client

    client = GeminiClient(api_key="test_key")
    client.client = mock_client

    assert client.validate_connection() is True


@patch("src.services.gemini_client.genai.Client")
def test_validate_connection_failure(mock_client_class):
    """Testa validação de conexão com falha."""
    mock_client = Mock()
    mock_client.models.generate_content.side_effect = Exception("Connection error")
    mock_client_class.return_value = mock_client

    client = GeminiClient(api_key="test_key")
    client.client = mock_client

    assert client.validate_connection() is False


@patch("src.services.gemini_client.genai.Client")
def test_generate_text(mock_client_class):
    """Testa geração de texto simples."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.text = "Generated text"
    mock_client.models.generate_content.return_value = mock_response
    mock_client_class.return_value = mock_client

    client = GeminiClient(api_key="test_key")
    client.client = mock_client

    result = client.generate("System prompt", "User content")
    assert result == "Generated text"


@patch("src.services.gemini_client.genai.Client")
def test_generate_with_schema(mock_client_class):
    """Testa geração com schema Pydantic."""
    from src.models.judge import JudgeOutput

    mock_client = Mock()
    mock_response = Mock()
    mock_response.text = '{"example_id": "ex_1", "label": "CORRETA", "reason_short": "Test", "aspect_labels": [], "severity": "style"}'
    mock_client.models.generate_content.return_value = mock_response
    mock_client_class.return_value = mock_client

    client = GeminiClient(api_key="test_key")
    client.client = mock_client

    result = client.generate(
        "System prompt", "User content", response_schema=JudgeOutput
    )
    assert isinstance(result, JudgeOutput)
    assert result.example_id == "ex_1"

