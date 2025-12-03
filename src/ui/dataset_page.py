"""Página de upload e mapeamento de dataset."""

import pandas as pd
import streamlit as st

from src.models.example import ExampleRecord
from src.models.judge import ScenarioType


def render_dataset_page():
    """Renderiza a página de dataset."""
    st.title("📊 Dataset")

    # Verificar se há experimento configurado
    if "scenario" not in st.session_state:
        st.warning("⚠️ Configure o experimento no sidebar primeiro.")
        return

    scenario = ScenarioType(st.session_state["scenario"])

    # Upload de arquivo
    st.subheader("Upload de Dataset")
    uploaded_file = st.file_uploader(
        "Selecione um arquivo CSV",
        type=["csv"],
        help="Upload um arquivo CSV com as colunas: input, model_output, ground_truth (opcional), human_feedback (opcional)",
    )

    if uploaded_file is not None:
        try:
            # Ler CSV
            df = pd.read_csv(uploaded_file)
            st.session_state["raw_dataset"] = df

            st.success(f"✅ Dataset carregado: {len(df)} linhas, {len(df.columns)} colunas")

            # Mostrar preview
            st.subheader("Preview do Dataset")
            st.dataframe(df.head(10), use_container_width=True)

            # Mapeamento de colunas
            st.subheader("Mapeamento de Colunas")
            st.info(
                "Mapeie as colunas do seu CSV para os campos esperados pelo sistema."
            )

            col1, col2 = st.columns(2)

            with col1:
                input_col = st.selectbox(
                    "Coluna: Input",
                    options=[""] + list(df.columns),
                    index=0 if "input" in df.columns else 0,
                )
                model_output_col = st.selectbox(
                    "Coluna: Model Output",
                    options=[""] + list(df.columns),
                    index=0 if "model_output" in df.columns else 0,
                )

            with col2:
                ground_truth_col = st.selectbox(
                    "Coluna: Ground Truth (opcional)",
                    options=[""] + list(df.columns),
                    index=0 if "ground_truth" in df.columns else 0,
                )
                human_feedback_col = st.selectbox(
                    "Coluna: Human Feedback (opcional)",
                    options=[""] + list(df.columns),
                    index=0 if "human_feedback" in df.columns else 0,
                )

            # Validação
            if not input_col or not model_output_col:
                st.error("❌ Input e Model Output são obrigatórios!")
                return

            # Validar cenário
            if scenario == ScenarioType.SCENARIO_1:
                if not ground_truth_col:
                    st.error("❌ Cenário 1 requer Ground Truth!")
                    return
            elif scenario == ScenarioType.SCENARIO_2:
                if not ground_truth_col or not human_feedback_col:
                    st.error("❌ Cenário 2 requer Ground Truth e Human Feedback!")
                    return
            elif scenario == ScenarioType.SCENARIO_3:
                if not human_feedback_col:
                    st.error("❌ Cenário 3 requer Human Feedback!")
                    return

            # Botão de processar
            if st.button("Processar Dataset", type="primary"):
                with st.spinner("Processando dataset..."):
                    examples = _process_dataset(
                        df,
                        input_col,
                        model_output_col,
                        ground_truth_col,
                        human_feedback_col,
                    )

                    st.session_state["examples"] = examples
                    st.session_state["column_mapping"] = {
                        "input": input_col,
                        "model_output": model_output_col,
                        "ground_truth": ground_truth_col,
                        "human_feedback": human_feedback_col,
                    }

                    st.success(f"✅ Dataset processado: {len(examples)} exemplos")

        except Exception as e:
            st.error(f"❌ Erro ao processar arquivo: {str(e)}")

    # Mostrar dataset processado se existir
    if "examples" in st.session_state:
        st.subheader("Dataset Processado")
        examples = st.session_state["examples"]
        st.info(f"Total de exemplos: {len(examples)}")

        # Mostrar alguns exemplos
        if st.expander("Ver exemplos processados"):
            for i, example in enumerate(examples[:5]):
                st.write(f"**Exemplo {i+1}** (ID: {example.id})")
                st.write(f"- Input: {example.input[:200]}...")
                st.write(f"- Output: {example.model_output[:200]}...")
                if example.ground_truth:
                    st.write(f"- Ground Truth: {example.ground_truth[:200]}...")
                if example.human_feedback:
                    st.write(f"- Feedback: {example.human_feedback[:200]}...")
                st.divider()


def _process_dataset(
    df: pd.DataFrame,
    input_col: str,
    model_output_col: str,
    ground_truth_col: str,
    human_feedback_col: str,
) -> list[ExampleRecord]:
    """
    Processa o DataFrame em lista de ExampleRecord.

    Args:
        df: DataFrame com os dados
        input_col: Nome da coluna de input
        model_output_col: Nome da coluna de model output
        ground_truth_col: Nome da coluna de ground truth (pode ser vazio)
        human_feedback_col: Nome da coluna de human feedback (pode ser vazio)

    Returns:
        Lista de ExampleRecord
    """
    examples = []

    for idx, row in df.iterrows():
        # Converter valores NaN para None
        input_val = str(row[input_col]) if pd.notna(row[input_col]) else ""
        model_output_val = (
            str(row[model_output_col]) if pd.notna(row[model_output_col]) else ""
        )
        ground_truth_val = (
            str(row[ground_truth_col]) if ground_truth_col and pd.notna(row[ground_truth_col]) else None
        )
        human_feedback_val = (
            str(row[human_feedback_col])
            if human_feedback_col and pd.notna(row[human_feedback_col])
            else None
        )

        # Coletar metadados extras
        metadata = {}
        for col in df.columns:
            if col not in [input_col, model_output_col, ground_truth_col, human_feedback_col]:
                if pd.notna(row[col]):
                    metadata[col] = str(row[col])

        example = ExampleRecord(
            id=f"ex_{idx}",
            input=input_val,
            model_output=model_output_val,
            ground_truth=ground_truth_val,
            human_feedback=human_feedback_val,
            metadata=metadata,
        )

        examples.append(example)

    return examples

