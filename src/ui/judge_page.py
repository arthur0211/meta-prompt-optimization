"""Página de avaliação (Judge)."""

import streamlit as st
import pandas as pd

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, ScenarioType
from src.services.judge_service import JudgeService
from src.config import DEFAULT_SAMPLE_SIZE, MIN_SAMPLE_SIZE, MAX_SAMPLE_SIZE
from src.ui.sidebar import get_gemini_client


def render_judge_page():
    """Renderiza a página de avaliação."""
    st.title("⚖️ Avaliação (Judge)")

    # Verificar se há cliente configurado
    client = get_gemini_client()
    if not client:
        st.warning("⚠️ Configure a API Gemini no sidebar primeiro.")
        return

    # Verificar se há exemplos
    if "examples" not in st.session_state:
        st.warning("⚠️ Faça upload do dataset primeiro na página Dataset.")
        return

    examples: list[ExampleRecord] = st.session_state["examples"]
    scenario = ScenarioType(st.session_state.get("scenario", "1"))

    st.info(f"📊 Total de exemplos disponíveis: {len(examples)}")

    # Configuração de avaliação
    st.subheader("Configuração de Avaliação")

    criteria = st.text_area(
        "Critérios de Avaliação",
        value=st.session_state.get("criteria", ""),
        placeholder="Ex: Uma resposta é considerada CORRETA se corresponder exatamente ao ground truth e seguir o formato especificado.",
        help="Descreva os critérios que devem ser usados para avaliar as respostas",
        height=100,
    )
    st.session_state["criteria"] = criteria

    if not criteria:
        st.warning("⚠️ Defina os critérios de avaliação antes de executar.")
        return

    sample_size = st.slider(
        "Tamanho da Amostra",
        min_value=MIN_SAMPLE_SIZE,
        max_value=min(MAX_SAMPLE_SIZE, len(examples)),
        value=min(DEFAULT_SAMPLE_SIZE, len(examples)),
        help="Número de exemplos a avaliar",
    )

    # Botão de execução
    if st.button("🚀 Executar Avaliação", type="primary"):
        if not criteria:
            st.error("❌ Defina os critérios de avaliação!")
            return

        with st.spinner("Executando avaliação... Isso pode levar alguns minutos."):
            try:
                judge_service = JudgeService(client)
                judge_outputs = judge_service.evaluate_batch(
                    examples, scenario, criteria, sample_size
                )

                st.session_state["judge_outputs"] = judge_outputs
                st.success(f"✅ Avaliação concluída: {len(judge_outputs)} exemplos avaliados")

            except Exception as e:
                st.error(f"❌ Erro na avaliação: {str(e)}")

    # Mostrar resultados se existirem
    if "judge_outputs" in st.session_state:
        judge_outputs: list[JudgeOutput] = st.session_state["judge_outputs"]
        examples_dict = {ex.id: ex for ex in examples}

        st.subheader("Resultados da Avaliação")

        # Estatísticas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total = len(judge_outputs)
            st.metric("Total Avaliado", total)

        with col2:
            # Determinar labels positivas baseado no cenário
            if scenario == ScenarioType.SCENARIO_1:
                positive_labels = ["CORRETA"]
            elif scenario == ScenarioType.SCENARIO_2:
                positive_labels = ["ACEITÁVEL"]
            else:
                positive_labels = ["ADEQUADA"]

            pass_count = sum(
                1 for out in judge_outputs if out.label in positive_labels
            )
            st.metric("PASS", pass_count)

        with col3:
            fail_count = total - pass_count
            st.metric("FAIL", fail_count)

        with col4:
            pass_rate = (pass_count / total * 100) if total > 0 else 0
            st.metric("Taxa de Sucesso", f"{pass_rate:.1f}%")

        # Gráfico de distribuição
        st.subheader("Distribuição de Labels")
        labels_df = pd.DataFrame(
            {"label": [out.label for out in judge_outputs]}
        )
        st.bar_chart(labels_df["label"].value_counts())

        # Gráfico de severidades
        st.subheader("Distribuição de Severidades")
        severities_df = pd.DataFrame(
            {"severity": [out.severity.value for out in judge_outputs]}
        )
        st.bar_chart(severities_df["severity"].value_counts())

        # Tabela de resultados
        st.subheader("Tabela de Resultados")

        # Filtros
        col1, col2, col3 = st.columns(3)

        with col1:
            filter_label = st.selectbox(
                "Filtrar por Label",
                options=["Todos"] + list(set(out.label for out in judge_outputs)),
            )

        with col2:
            filter_severity = st.selectbox(
                "Filtrar por Severidade",
                options=["Todos"]
                + list(set(out.severity.value for out in judge_outputs)),
            )

        with col3:
            filter_aspect = st.selectbox(
                "Filtrar por Aspecto",
                options=["Todos"]
                + list(
                    set(
                        aspect
                        for out in judge_outputs
                        for aspect in out.aspect_labels
                    )
                ),
            )

        # Filtrar resultados
        filtered_outputs = judge_outputs
        if filter_label != "Todos":
            filtered_outputs = [
                out for out in filtered_outputs if out.label == filter_label
            ]
        if filter_severity != "Todos":
            filtered_outputs = [
                out
                for out in filtered_outputs
                if out.severity.value == filter_severity
            ]
        if filter_aspect != "Todos":
            filtered_outputs = [
                out
                for out in filtered_outputs
                if filter_aspect in out.aspect_labels
            ]

        # Criar DataFrame para exibição
        results_data = []
        for output in filtered_outputs:
            example = examples_dict.get(output.example_id)
            results_data.append(
                {
                    "ID": output.example_id,
                    "Label": output.label,
                    "Severidade": output.severity.value,
                    "Aspectos": ", ".join(output.aspect_labels),
                    "Razão": output.reason_short,
                    "Input (snippet)": (
                        example.input[:100] + "..." if example and len(example.input) > 100 else (example.input if example else "")
                    ),
                    "Output (snippet)": (
                        example.model_output[:100] + "..."
                        if example and len(example.model_output) > 100
                        else (example.model_output if example else "")
                    ),
                }
            )

        results_df = pd.DataFrame(results_data)
        st.dataframe(results_df, use_container_width=True, hide_index=True)

        # Export
        st.subheader("Export")
        col1, col2 = st.columns(2)

        with col1:
            # Export CSV
            csv_data = _judge_outputs_to_csv(judge_outputs, examples_dict)
            st.download_button(
                "📥 Download CSV",
                csv_data,
                file_name="judge_outputs.csv",
                mime="text/csv",
            )

        with col2:
            # Export JSON
            import json
            json_data = json.dumps(
                [out.model_dump() for out in judge_outputs], indent=2, ensure_ascii=False
            )
            st.download_button(
                "📥 Download JSON",
                json_data,
                file_name="judge_outputs.json",
                mime="application/json",
            )

        # Detalhes de um exemplo
        if filtered_outputs:
            st.subheader("Detalhes de Exemplo")
            selected_id = st.selectbox(
                "Selecionar Exemplo",
                options=[out.example_id for out in filtered_outputs],
            )

            selected_output = next(
                out for out in filtered_outputs if out.example_id == selected_id
            )
            selected_example = examples_dict.get(selected_id)

            if selected_example:
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Input:**")
                    st.text_area("", selected_example.input, height=150, key="input_detail", disabled=True)

                    st.write("**Output do Modelo:**")
                    st.text_area("", selected_example.model_output, height=150, key="output_detail", disabled=True)

                with col2:
                    st.write("**Avaliação:**")
                    st.write(f"**Label:** {selected_output.label}")
                    st.write(f"**Severidade:** {selected_output.severity.value}")
                    st.write(f"**Aspectos:** {', '.join(selected_output.aspect_labels)}")
                    st.write(f"**Razão:** {selected_output.reason_short}")

                    if selected_output.evidence_from_output:
                        st.write("**Evidências (Output):**")
                        for evidence in selected_output.evidence_from_output:
                            st.code(evidence, language=None)

                    if selected_example.ground_truth:
                        st.write("**Ground Truth:**")
                        st.text_area("", selected_example.ground_truth, height=100, key="gt_detail", disabled=True)


def _judge_outputs_to_csv(judge_outputs: list[JudgeOutput], examples_dict: dict) -> str:
    """Converte judge outputs para CSV."""
    import csv
    from io import StringIO

    output = StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "example_id",
        "label",
        "severity",
        "aspect_labels",
        "reason_short",
        "input",
        "model_output",
        "ground_truth",
        "human_feedback",
    ])

    # Rows
    for out in judge_outputs:
        example = examples_dict.get(out.example_id)
        writer.writerow([
            out.example_id,
            out.label,
            out.severity.value,
            ", ".join(out.aspect_labels),
            out.reason_short,
            example.input if example else "",
            example.model_output if example else "",
            example.ground_truth if example and example.ground_truth else "",
            example.human_feedback if example and example.human_feedback else "",
        ])

    return output.getvalue()

