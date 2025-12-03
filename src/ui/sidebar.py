"""Componente de sidebar para configuração."""

import streamlit as st
import traceback

from src.services.gemini_client import GeminiClient, GeminiClientError
from src.config import GEMINI_MODEL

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


def render_sidebar():
    """Renderiza o sidebar com configurações."""
    st.sidebar.title("⚙️ Configuração")

    # Seção de API
    st.sidebar.subheader("🔑 API Gemini")
    api_key = st.sidebar.text_input(
        "Chave de API",
        type="password",
        value=st.session_state.get("api_key", ""),
        help="Obtenha sua chave em https://ai.google.dev/",
    )

    if api_key:
        st.session_state["api_key"] = api_key

        # Botão de teste
        if st.sidebar.button("Testar Conexão"):
            with st.sidebar:
                with st.spinner("Testando conexão..."):
                    logger.info("Iniciando teste de conexão...")
                    logger.debug(f"API Key length: {len(api_key)}")
                    logger.debug(f"API Key prefix: {api_key[:10]}...")
                    
                    try:
                        logger.info("Criando GeminiClient...")
                        client = GeminiClient(api_key)
                        logger.info("GeminiClient criado, validando conexão...")
                        
                        if client.validate_connection():
                            logger.info("✅ Validação bem-sucedida!")
                            st.success("✅ Conexão válida!")
                            st.session_state["gemini_client"] = client
                        else:
                            logger.error("❌ Validação falhou")
                            error_details = st.expander("🔍 Detalhes do erro (clique para expandir)")
                            with error_details:
                                st.code(
                                    "Verifique os logs em logs/app_YYYYMMDD.log\n"
                                    "Erros comuns:\n"
                                    "- API key inválida ou expirada\n"
                                    "- Modelo não disponível na sua região\n"
                                    "- Rate limit excedido\n"
                                    "- Problemas de rede",
                                    language=None
                                )
                            st.error("❌ Falha na validação")
                            
                    except Exception as e:
                        error_type = type(e).__name__
                        error_message = str(e)
                        logger.error(f"❌ Exceção durante teste: {error_type}: {error_message}")
                        logger.error(f"Traceback:\n{traceback.format_exc()}")
                        
                        st.error(f"❌ Erro: {error_message}")
                        error_details = st.expander("🔍 Detalhes técnicos (clique para expandir)")
                        with error_details:
                            st.code(
                                f"Tipo: {error_type}\n"
                                f"Mensagem: {error_message}\n\n"
                                f"Verifique os logs em: logs/app_*.log",
                                language=None
                            )

    # Status da conexão
    if "gemini_client" in st.session_state:
        st.sidebar.success(f"✅ Conectado ({GEMINI_MODEL})")
    else:
        st.sidebar.warning("⚠️ Configure a API para continuar")

    st.sidebar.divider()

    # Seção de experimento
    st.sidebar.subheader("🧪 Experimento")

    experiment_name = st.sidebar.text_input(
        "Nome do Experimento",
        value=st.session_state.get("experiment_name", "Experimento 1"),
    )
    st.session_state["experiment_name"] = experiment_name

    scenario = st.sidebar.selectbox(
        "Cenário de Dados",
        options=["1", "2", "3"],
        index=0,
        format_func=lambda x: {
            "1": "1 - Ground truth sem feedback",
            "2": "2 - Ground truth + feedback",
            "3": "3 - Apenas feedback humano",
        }[x],
        help="Selecione o tipo de dados do seu dataset",
    )
    st.session_state["scenario"] = scenario

    st.sidebar.divider()

    # Informações
    st.sidebar.info(
        "💡 **Dica**: Configure a API primeiro, depois defina o experimento e faça upload do dataset."
    )


def get_gemini_client() -> GeminiClient | None:
    """
    Retorna o cliente Gemini configurado ou None.

    Returns:
        Cliente Gemini ou None se não estiver configurado
    """
    return st.session_state.get("gemini_client")

