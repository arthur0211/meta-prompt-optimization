"""Página de otimização de prompt."""

import streamlit as st
import difflib

from src.models.cluster import ErrorCluster
from src.services.optimizer_service import OptimizerService
from src.ui.sidebar import get_gemini_client


def render_optimizer_page():
    """Renderiza a página de otimização."""
    st.title("🚀 Otimização de Prompt")

    # Verificar se há cliente configurado
    client = get_gemini_client()
    if not client:
        st.warning("⚠️ Configure a API Gemini no sidebar primeiro.")
        return

    # Verificar se há clusters
    if "clusters" not in st.session_state:
        st.warning("⚠️ Gere o relatório de clusters primeiro.")
        return

    clusters: list[ErrorCluster] = st.session_state["clusters"]
    examples = st.session_state.get("examples", [])

    st.info(f"📊 {len(clusters)} clusters disponíveis para otimização")

    # Prompt base
    st.subheader("Prompt Base")
    base_prompt = st.text_area(
        "Prompt de Sistema",
        value=st.session_state.get("base_prompt", ""),
        placeholder="Digite o prompt base que você deseja otimizar...",
        height=200,
        help="Este é o prompt atual que será otimizado baseado nos clusters de erro",
    )
    st.session_state["base_prompt"] = base_prompt

    if not base_prompt:
        st.warning("⚠️ Defina o prompt base antes de otimizar.")
        return

    # Botão de otimização
    if st.button("✨ Otimizar Prompt", type="primary"):
        with st.spinner("Otimizando prompt... Isso pode levar alguns minutos."):
            try:
                optimizer_service = OptimizerService(client)
                optimized_version = optimizer_service.optimize(
                    base_prompt, clusters, examples
                )

                st.session_state["optimized_prompt"] = optimized_version
                st.success("✅ Prompt otimizado com sucesso!")

            except Exception as e:
                st.error(f"❌ Erro na otimização: {str(e)}")

    # Mostrar resultado se existir
    if "optimized_prompt" in st.session_state:
        optimized = st.session_state["optimized_prompt"]

        st.subheader("Prompt Otimizado")

        # Tabs para diferentes visualizações
        tab1, tab2, tab3 = st.tabs(["Diff", "Prompt Completo", "Few-Shots"])

        with tab1:
            st.write("**Comparação: Base vs Otimizado**")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Prompt Base**")
                st.text_area("", base_prompt, height=400, key="base_diff", disabled=True)

            with col2:
                st.write("**Prompt Otimizado**")
                st.text_area("", optimized.prompt_text, height=400, key="optimized_diff", disabled=True)

            # Diff visual simples
            st.write("**Mudanças Identificadas:**")
            base_lines = base_prompt.splitlines()
            optimized_lines = optimized.prompt_text.splitlines()
            diff = difflib.unified_diff(
                base_lines, optimized_lines, lineterm="", n=3
            )
            diff_text = "\n".join(diff)
            if diff_text:
                st.code(diff_text, language="diff")
            else:
                st.info("Nenhuma mudança detectada (pode ser uma limitação do diff simples)")

        with tab2:
            st.write("**Prompt Otimizado Completo**")
            st.text_area("", optimized.prompt_text, height=500, key="full_prompt")

            # Botão de copiar e export
            col1, col2 = st.columns(2)

            with col1:
                if st.button("📋 Copiar para Área de Transferência"):
                    st.code(optimized.prompt_text, language=None)
                    st.success("✅ Prompt copiado! (Use Ctrl+C no campo acima)")

            with col2:
                import json
                prompt_data = {
                    "version_id": optimized.version_id,
                    "prompt_text": optimized.prompt_text,
                    "origin": optimized.origin,
                    "change_log": optimized.change_log,
                    "few_shots": [fs.model_dump() for fs in optimized.few_shots],
                }
                json_data = json.dumps(prompt_data, indent=2, ensure_ascii=False)
                st.download_button(
                    "📥 Download Prompt (JSON)",
                    json_data,
                    file_name=f"optimized_prompt_{optimized.version_id}.json",
                    mime="application/json",
                )

        with tab3:
            st.write("**Few-Shots Sugeridos**")

            if optimized.few_shots:
                for i, few_shot in enumerate(optimized.few_shots, 1):
                    with st.expander(f"Few-Shot {i}: {few_shot.label}"):
                        st.write("**Input:**")
                        st.text_area("", few_shot.input, height=100, key=f"fs_input_{i}", disabled=True)

                        st.write("**Saída Esperada:**")
                        st.text_area("", few_shot.good_output, height=100, key=f"fs_output_{i}", disabled=True)

                        if few_shot.comment:
                            st.write("**Comentário:**")
                            st.write(few_shot.comment)
            else:
                st.info("Nenhum few-shot sugerido.")

        # Change log
        st.subheader("Change Log")
        if optimized.change_log:
            for change in optimized.change_log:
                st.write(f"- {change}")
        else:
            st.info("Nenhuma mudança documentada.")

