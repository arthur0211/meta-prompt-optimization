"""Serviço de otimização de prompts."""

import json
from typing import List
from datetime import datetime

from src.models.example import ExampleRecord
from src.models.cluster import ErrorCluster
from src.models.prompt import PromptVersion, FewShot
from src.services.gemini_client import GeminiClient, GeminiClientError
from src.prompts.optimizer_prompts import OPTIMIZER_PROMPT


class OptimizerService:
    """Serviço para otimização de prompts."""

    def __init__(self, client: GeminiClient):
        """
        Inicializa o serviço.

        Args:
            client: Cliente Gemini configurado
        """
        self.client = client

    def optimize(
        self,
        base_prompt: str,
        clusters: List[ErrorCluster],
        examples: List[ExampleRecord],
    ) -> PromptVersion:
        """
        Otimiza um prompt baseado em clusters de erro.

        Args:
            base_prompt: Prompt base atual
            clusters: Clusters de erro identificados
            examples: Lista de exemplos (para few-shots)

        Returns:
            Versão otimizada do prompt

        Raises:
            GeminiClientError: Se houver erro na chamada à API
        """
        # Construir resumo de clusters
        clusters_summary = self._build_clusters_summary(clusters)

        # Selecionar exemplos representativos
        representative_examples = self._select_representative_examples(
            clusters, examples
        )
        examples_summary = self._build_examples_summary(representative_examples)

        # Chamar Gemini
        system_prompt = OPTIMIZER_PROMPT.format(
            current_prompt=base_prompt,
            clusters_summary=clusters_summary,
            representative_examples=examples_summary,
        )

        user_content = "Por favor, otimize o prompt conforme as instruções acima."

        # Usar schema estruturado
        response = self.client.generate(
            system_prompt=system_prompt,
            user_content=user_content,
            response_schema=self._create_optimizer_schema(),
        )

        # Parsear resposta
        try:
            if isinstance(response, dict):
                updated_prompt = response.get("updated_prompt", base_prompt)
                change_log = response.get("change_log", [])
                few_shots_data = response.get("suggested_few_shots", [])
            elif isinstance(response, str):
                data = json.loads(response)
                updated_prompt = data.get("updated_prompt", base_prompt)
                change_log = data.get("change_log", [])
                few_shots_data = data.get("suggested_few_shots", [])
            else:
                # Tentar acessar como objeto
                updated_prompt = getattr(response, "updated_prompt", base_prompt)
                change_log = getattr(response, "change_log", [])
                few_shots_data = getattr(response, "suggested_few_shots", [])
        except Exception as e:
            raise GeminiClientError(f"Erro ao parsear otimização: {e}") from e

        # Converter few-shots
        few_shots = [
            FewShot.model_validate(fs_data) for fs_data in few_shots_data
        ]

        # Criar versão otimizada
        version_id = f"optimized_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        return PromptVersion(
            version_id=version_id,
            prompt_text=updated_prompt,
            origin="optimized",
            change_log=change_log,
            few_shots=few_shots,
        )

    def _build_clusters_summary(self, clusters: List[ErrorCluster]) -> str:
        """Constrói resumo dos clusters."""
        summary_parts = []

        for cluster in clusters:
            summary_parts.append(
                f"""
Cluster: {cluster.name}
Prioridade: {cluster.priority}/5
Severidade: {cluster.severity}
Prevalência: {cluster.estimated_prevalence}
Resumo: {cluster.problem_summary}
Regras sugeridas:
{chr(10).join(f'  - {rule}' for rule in cluster.rules)}
---"""
            )

        return "\n".join(summary_parts)

    def _select_representative_examples(
        self,
        clusters: List[ErrorCluster],
        examples: List[ExampleRecord],
    ) -> List[ExampleRecord]:
        """Seleciona exemplos representativos dos clusters."""
        example_ids = set()
        for cluster in clusters:
            example_ids.update(cluster.representative_example_ids)

        examples_dict = {ex.id: ex for ex in examples}
        return [examples_dict[eid] for eid in example_ids if eid in examples_dict]

    def _build_examples_summary(
        self, examples: List[ExampleRecord]
    ) -> str:
        """Constrói resumo dos exemplos."""
        summary_parts = []

        for example in examples[:10]:  # Limitar a 10 exemplos
            summary_parts.append(
                f"""
ID: {example.id}
Input: {example.input[:300]}...
Output: {example.model_output[:300]}...
---"""
            )

        return "\n".join(summary_parts)

    def _create_optimizer_schema(self):
        """Cria schema Pydantic para resposta do otimizador."""
        from pydantic import BaseModel, Field

        class OptimizerResponse(BaseModel):
            """Resposta do otimizador."""

            updated_prompt: str = Field(..., description="Prompt otimizado")
            change_log: List[str] = Field(
                default_factory=list, description="Lista de mudanças"
            )
            suggested_few_shots: List[dict] = Field(
                default_factory=list, description="Few-shots sugeridos"
            )

        return OptimizerResponse

