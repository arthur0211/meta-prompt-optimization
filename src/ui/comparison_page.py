"""Página de comparação antes/depois."""

import streamlit as st
import pandas as pd

from src.models.judge import JudgeOutput, ScenarioType
from src.models.prompt import PromptVersion
from src.services.evaluation_service import EvaluationService
from src.services.judge_service import JudgeService
from src.ui.sidebar import get_gemini_client


def render_comparison_page():
    """Renderiza a página de comparação."""
    st.title("📊 Comparação Antes/Depois")

    # Verificar se há cliente configurado
    client = get_gemini_client()
    if not client:
        st.warning("⚠️ Configure a API Gemini no sidebar primeiro.")
        return

    # Verificar se há prompt otimizado
    if "optimized_prompt" not in st.session_state:
        st.warning("⚠️ Otimize o prompt primeiro.")
        return

    if "judge_outputs" not in st.session_state:
        st.warning("⚠️ Execute a avaliação (Judge) primeiro.")
        return

    optimized: PromptVersion = st.session_state["optimized_prompt"]
    base_prompt = st.session_state.get("base_prompt", "")
    examples = st.session_state.get("examples", [])
    scenario = ScenarioType(st.session_state.get("scenario", "1"))
    criteria = st.session_state.get("criteria", "")
    base_judge_outputs: list[JudgeOutput] = st.session_state["judge_outputs"]

    st.info(
        "💡 **Nota**: Para uma comparação completa, seria necessário executar o modelo com ambos os prompts. "
        "No MVP, estamos comparando os resultados do judge baseado nos outputs existentes."
    )

    # Determinar labels positivas
    if scenario == ScenarioType.SCENARIO_1:
        positive_labels = ["CORRETA"]
    elif scenario == ScenarioType.SCENARIO_2:
        positive_labels = ["ACEITÁVEL"]
    else:
        positive_labels = ["ADEQUADA"]

    # Estatísticas do prompt base
    st.subheader("Resultados do Prompt Base")
    base_pass_count = sum(
        1 for out in base_judge_outputs if out.label in positive_labels
    )
    base_fail_count = len(base_judge_outputs) - base_pass_count

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total", len(base_judge_outputs))
    with col2:
        st.metric("PASS", base_pass_count)
    with col3:
        st.metric("FAIL", base_fail_count)

    # Gráfico de distribuição (base)
    st.write("**Distribuição de Labels (Base)**")
    base_labels_df = pd.DataFrame(
        {"label": [out.label for out in base_judge_outputs]}
    )
    st.bar_chart(base_labels_df["label"].value_counts())

    # Contagem por aspecto (base)
    base_aspect_counts = {}
    for out in base_judge_outputs:
        for aspect in out.aspect_labels:
            base_aspect_counts[aspect] = base_aspect_counts.get(aspect, 0) + 1

    if base_aspect_counts:
        st.write("**Contagem por Aspecto (Base)**")
        aspect_df = pd.DataFrame(
            list(base_aspect_counts.items()), columns=["Aspecto", "Contagem"]
        )
        st.bar_chart(aspect_df.set_index("Aspecto"))

    st.divider()

    # Nota sobre comparação
    st.info(
        "⚠️ **Limitação do MVP**: Para uma comparação real, seria necessário:\n"
        "1. Executar o modelo com o prompt otimizado em uma amostra de validação\n"
        "2. Reavaliar os novos outputs com o Judge\n"
        "3. Comparar os resultados\n\n"
        "Por enquanto, mostramos apenas os resultados do prompt base. "
        "O prompt otimizado está disponível na página de Otimização."
    )

    # Mostrar prompt otimizado
    st.subheader("Prompt Otimizado Gerado")
    with st.expander("Ver prompt otimizado"):
        st.text_area("", optimized.prompt_text, height=300, key="optimized_view", disabled=True)

    # Mostrar change log
    if optimized.change_log:
        st.subheader("Mudanças Propostas")
        for change in optimized.change_log:
            st.write(f"- {change}")

    # Few-shots sugeridos
    if optimized.few_shots:
        st.subheader("Few-Shots Sugeridos")
        st.info(f"{len(optimized.few_shots)} few-shots foram sugeridos para melhorar o prompt.")

