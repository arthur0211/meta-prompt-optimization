"""Aplicação principal Streamlit."""

import streamlit as st

from src.ui.sidebar import render_sidebar
from src.ui.dataset_page import render_dataset_page
from src.ui.judge_page import render_judge_page
from src.ui.report_page import render_report_page
from src.ui.optimizer_page import render_optimizer_page
from src.ui.comparison_page import render_comparison_page

# Configuração da página
st.set_page_config(
    page_title="Meta Prompt Optimization",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Título principal
st.title("🚀 Meta Prompt Optimization")
st.markdown(
    "Sistema de otimização de prompts usando **Gemini 3 Pro** como LLM-as-a-Judge, Miner e Otimizador."
)

# Sidebar
render_sidebar()

# Tabs principais
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Dataset", "⚖️ Avaliação", "📋 Relatório", "🚀 Otimização", "📊 Comparação"]
)

with tab1:
    render_dataset_page()

with tab2:
    render_judge_page()

with tab3:
    render_report_page()

with tab4:
    render_optimizer_page()

with tab5:
    render_comparison_page()

# Footer
st.divider()
st.markdown(
    "<small>Meta Prompt Optimization - Desenvolvido com Gemini 3 Pro</small>",
    unsafe_allow_html=True,
)

