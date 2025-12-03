"""Cliente wrapper para Gemini API."""

import json
import traceback
from typing import Optional, TypeVar, Type
from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from src.config import GEMINI_MODEL, THINKING_LEVEL_HIGH, THINKING_LEVEL_LOW

try:
    from src.utils.logger import get_logger
    logger = get_logger(__name__)
except ImportError:
    import logging
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s - %(message)s"))
        logger.addHandler(handler)


T = TypeVar("T", bound=BaseModel)


class GeminiClientError(Exception):
    """Erro customizado para o Gemini Client."""

    pass


class GeminiClient:
    """Wrapper síncrono para chamadas à Gemini API."""

    def __init__(self, api_key: str):
        """
        Inicializa o cliente Gemini.

        Args:
            api_key: Chave de API do Gemini
        """
        logger.info(f"Inicializando GeminiClient com modelo {GEMINI_MODEL}")
        logger.debug(f"API Key (primeiros 10 chars): {api_key[:10]}...")
        
        self.api_key = api_key
        try:
            self.client = genai.Client(api_key=api_key)
            logger.info("Cliente Gemini criado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao criar cliente Gemini: {e}")
            logger.error(traceback.format_exc())
            raise
        self.model = GEMINI_MODEL

    def validate_connection(self) -> bool:
        """
        Valida a conexão com a API fazendo uma chamada simples.

        Returns:
            True se a conexão for válida, False caso contrário
        """
        logger.info(f"Validando conexão com modelo {self.model}")
        try:
            logger.debug("Fazendo chamada de teste à API...")
            # Conforme documentação oficial: contents pode ser string simples
            # https://ai.google.dev/gemini-api/docs/gemini-3
            response = self.client.models.generate_content(
                model=self.model,
                contents="Test",
                config=types.GenerateContentConfig(
                    max_output_tokens=10,
                    thinking_level=THINKING_LEVEL_LOW,
                ),
            )
            
            if response.text is not None:
                logger.info("✅ Validação bem-sucedida - API respondeu corretamente")
                return True
            else:
                logger.warning("⚠️ API respondeu mas sem texto na resposta")
                return False
                
        except Exception as e:
            error_type = type(e).__name__
            error_message = str(e)
            logger.error(f"❌ Erro na validação da conexão: {error_type}: {error_message}")
            logger.error(f"Traceback completo:\n{traceback.format_exc()}")
            
            # Logar detalhes específicos de erros comuns
            if "API_KEY_INVALID" in error_message or "401" in error_message:
                logger.error("🔑 Erro de autenticação - API key pode estar inválida")
            elif "403" in error_message:
                logger.error("🚫 Erro de permissão - API key pode não ter acesso ao modelo")
            elif "429" in error_message:
                logger.error("⏱️ Rate limit excedido")
            elif "404" in error_message:
                logger.error(f"🔍 Modelo não encontrado: {self.model}")
            
            return False

    def generate(
        self,
        system_prompt: str,
        user_content: str,
        response_schema: Optional[Type[T]] = None,
        thinking_level: str = THINKING_LEVEL_HIGH,
    ) -> str | T:
        """
        Gera conteúdo usando Gemini 3 Pro.

        Args:
            system_prompt: Prompt do sistema
            user_content: Conteúdo do usuário
            response_schema: Schema Pydantic opcional para resposta estruturada
            thinking_level: Nível de pensamento ("low" ou "high")

        Returns:
            Resposta como string ou objeto Pydantic se response_schema for fornecido

        Raises:
            GeminiClientError: Se houver erro na chamada ou parsing
        """
        try:
            # Configuração base
            config = types.GenerateContentConfig(
                thinking_level=thinking_level,
            )

            # Se houver schema, usar JSON mode
            if response_schema:
                config.response_mime_type = "application/json"
                config.response_schema = self._pydantic_to_json_schema(response_schema)

            # Montar mensagens - usar formato simples conforme documentação
            # Combinar system_prompt e user_content em uma única string
            full_content = f"{system_prompt}\n\n{user_content}" if system_prompt else user_content
            contents = full_content

            # Fazer chamada
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config,
            )

            if not response.text:
                raise GeminiClientError("Resposta vazia da API")

            # Se houver schema, fazer parse
            if response_schema:
                try:
                    json_data = json.loads(response.text)
                    return response_schema.model_validate(json_data)
                except (json.JSONDecodeError, ValidationError) as e:
                    raise GeminiClientError(f"Erro ao fazer parse da resposta: {e}")

            return response.text

        except Exception as e:
            if isinstance(e, GeminiClientError):
                raise
            raise GeminiClientError(f"Erro na chamada à API: {e}") from e

    def _pydantic_to_json_schema(self, schema: Type[BaseModel]) -> dict:
        """
        Converte schema Pydantic para JSON Schema compatível com Gemini.

        Args:
            schema: Classe Pydantic

        Returns:
            Dicionário com JSON Schema
        """
        return schema.model_json_schema()

