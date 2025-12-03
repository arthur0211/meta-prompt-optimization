"""Página de relatório (Miner)."""

import streamlit as st

from src.models.judge import JudgeOutput
from src.models.cluster import ErrorCluster
from src.services.mining_service import MiningService
from src.ui.sidebar import get_gemini_client


def render_report_page():
    """Renderiza a página de relatório."""
    st.title("📋 Relatório (Miner)")

    # Verificar se há cliente configurado
    client = get_gemini_client()
    if not client:
        st.warning("⚠️ Configure a API Gemini no sidebar primeiro.")
        return

    # Verificar se há outputs do judge
    if "judge_outputs" not in st.session_state:
        st.warning("⚠️ Execute a avaliação (Judge) primeiro.")
        return

    judge_outputs: list[JudgeOutput] = st.session_state["judge_outputs"]
    examples = st.session_state.get("examples", [])

    st.info(f"📊 Analisando {len(judge_outputs)} avaliações...")

    # Botão de gerar relatório
    if st.button("🔍 Gerar Relatório de Clusters", type="primary"):
        with st.spinner("Gerando relatório... Isso pode levar alguns minutos."):
            try:
                mining_service = MiningService(client)
                clusters = mining_service.generate_report(judge_outputs, examples)

                st.session_state["clusters"] = clusters
                st.success(f"✅ Relatório gerado: {len(clusters)} clusters identificados")

            except Exception as e:
                st.error(f"❌ Erro ao gerar relatório: {str(e)}")

    # Mostrar clusters se existirem
    if "clusters" in st.session_state:
        clusters: list[ErrorCluster] = st.session_state["clusters"]
        examples_dict = {ex.id: ex for ex in examples}
        judge_outputs_dict = {out.example_id: out for out in judge_outputs}

        st.subheader("Clusters de Erro")

        # Ordenar por prioridade (maior primeiro)
        sorted_clusters = sorted(clusters, key=lambda c: c.priority, reverse=True)

        for cluster in sorted_clusters:
            with st.expander(
                f"🔴 {cluster.name} | Prioridade: {cluster.priority}/5 | Severidade: {cluster.severity} | Prevalência: {cluster.estimated_prevalence.value}",
                expanded=cluster.priority >= 4,
            ):
                st.write(f"**Resumo do Problema:**")
                st.write(cluster.problem_summary)

                if cluster.rules:
                    st.write("**Regras Sugeridas:**")
                    for rule in cluster.rules:
                        st.write(f"- {rule}")

                # Exemplos representativos
                if cluster.representative_example_ids:
                    st.write("**Exemplos Representativos:**")
                    for ex_id in cluster.representative_example_ids[:5]:  # Limitar a 5
                        example = examples_dict.get(ex_id)
                        judge_output = judge_outputs_dict.get(ex_id)

                        if example and judge_output:
                            st.divider()
                            st.write(f"**Exemplo {ex_id}**")
                            st.write(f"**Label:** {judge_output.label} | **Severidade:** {judge_output.severity.value}")
                            st.write(f"**Razão:** {judge_output.reason_short}")

                            col1, col2 = st.columns(2)

                            with col1:
                                st.write("**Input:**")
                                st.text_area(
                                    "",
                                    example.input[:500] + ("..." if len(example.input) > 500 else ""),
                                    height=100,
                                    key=f"input_{ex_id}",
                                    disabled=True,
                                )

                            with col2:
                                st.write("**Output:**")
                                st.text_area(
                                    "",
                                    example.model_output[:500] + ("..." if len(example.model_output) > 500 else ""),
                                    height=100,
                                    key=f"output_{ex_id}",
                                    disabled=True,
                                )

        # Resumo estatístico
        st.subheader("Resumo Estatístico")

        col1, col2, col3 = st.columns(3)

        with col1:
            blocking_count = sum(1 for c in clusters if c.severity == "blocking")
            st.metric("Clusters Blocking", blocking_count)

        with col2:
            high_priority_count = sum(1 for c in clusters if c.priority >= 4)
            st.metric("Alta Prioridade (≥4)", high_priority_count)

        with col3:
            total_rules = sum(len(c.rules) for c in clusters)
            st.metric("Total de Regras", total_rules)

        # Export
        st.subheader("Export")
        import json
        clusters_json = json.dumps(
            [c.model_dump() for c in clusters], indent=2, ensure_ascii=False
        )
        st.download_button(
            "📥 Download Relatório (JSON)",
            clusters_json,
            file_name="clusters_report.json",
            mime="application/json",
        )

