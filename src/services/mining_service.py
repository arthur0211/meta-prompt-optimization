"""Serviço de mineração de padrões de erro."""

import json
from typing import List

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput
from src.models.cluster import ErrorCluster
from src.services.gemini_client import GeminiClient, GeminiClientError
from src.prompts.miner_prompts import MINER_PROMPT


class MiningService:
    """Serviço para mineração de clusters de erro."""

    def __init__(self, client: GeminiClient):
        """
        Inicializa o serviço.

        Args:
            client: Cliente Gemini configurado
        """
        self.client = client

    def generate_report(
        self,
        judge_outputs: List[JudgeOutput],
        examples: List[ExampleRecord],
    ) -> List[ErrorCluster]:
        """
        Gera relatório de clusters de erro.

        Args:
            judge_outputs: Outputs do Judge
            examples: Lista de exemplos original

        Returns:
            Lista de clusters de erro

        Raises:
            GeminiClientError: Se houver erro na chamada à API
        """
        # Criar dicionário de exemplos por ID
        examples_dict = {ex.id: ex for ex in examples}

        # Construir resumo dos outputs do judge
        judge_summary = self._build_judge_summary(judge_outputs, examples_dict)

        # Chamar Gemini
        user_content = f"""Avaliações do Judge:

{judge_summary}"""

        # Usar schema estruturado
        response = self.client.generate(
            system_prompt=MINER_PROMPT,
            user_content=user_content,
            response_schema=self._create_clusters_schema(),
        )

        # Parsear resposta
        try:
            if isinstance(response, dict):
                clusters_data = response.get("global_clusters", [])
            elif isinstance(response, str):
                data = json.loads(response)
                clusters_data = data.get("global_clusters", [])
            else:
                # Tentar acessar como objeto
                clusters_data = getattr(response, "global_clusters", [])

            clusters = [
                ErrorCluster.model_validate(cluster_data)
                for cluster_data in clusters_data
            ]
        except Exception as e:
            raise GeminiClientError(f"Erro ao parsear clusters: {e}") from e

        return clusters

    def _build_judge_summary(
        self,
        judge_outputs: List[JudgeOutput],
        examples_dict: dict[str, ExampleRecord],
    ) -> str:
        """Constrói resumo dos outputs do judge."""
        summary_parts = []

        for output in judge_outputs:
            example = examples_dict.get(output.example_id)
            if not example:
                continue

            summary_parts.append(
                f"""
ID: {output.example_id}
Label: {output.label}
Razão: {output.reason_short}
Aspectos: {', '.join(output.aspect_labels)}
Severidade: {output.severity}
Input (snippet): {example.input[:200]}...
Output (snippet): {example.model_output[:200]}...
---"""
            )

        return "\n".join(summary_parts)

    def _create_clusters_schema(self):
        """Cria schema Pydantic para resposta de clusters."""
        from pydantic import BaseModel, Field

        class ClustersResponse(BaseModel):
            """Resposta com clusters."""

            global_clusters: List[dict] = Field(
                ..., description="Lista de clusters"
            )

        return ClustersResponse

