"""Serviço de avaliação usando LLM-as-a-Judge."""

import random
from typing import List

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, ScenarioType
from src.services.gemini_client import GeminiClient, GeminiClientError
from src.prompts.judge_prompts import (
    JUDGE_PROMPT_SCENARIO_1,
    JUDGE_PROMPT_SCENARIO_2,
    JUDGE_PROMPT_SCENARIO_3,
)


class JudgeService:
    """Serviço para avaliação de exemplos usando LLM-as-a-Judge."""

    def __init__(self, client: GeminiClient):
        """
        Inicializa o serviço.

        Args:
            client: Cliente Gemini configurado
        """
        self.client = client

    def evaluate_batch(
        self,
        examples: List[ExampleRecord],
        scenario: ScenarioType,
        criteria: str,
        sample_size: int = 200,
    ) -> List[JudgeOutput]:
        """
        Avalia um lote de exemplos usando LLM-as-a-Judge.

        Args:
            examples: Lista de exemplos para avaliar
            scenario: Cenário de dados (1, 2 ou 3)
            criteria: Critérios de avaliação fornecidos pelo usuário
            sample_size: Tamanho da amostra (padrão: 200)

        Returns:
            Lista de outputs do Judge

        Raises:
            GeminiClientError: Se houver erro nas chamadas à API
        """
        # Amostrar exemplos se necessário
        if len(examples) > sample_size:
            examples = random.sample(examples, sample_size)

        judge_outputs = []

        for example in examples:
            try:
                output = self._evaluate_single(example, scenario, criteria)
                judge_outputs.append(output)
            except Exception as e:
                # Em caso de erro, criar output com erro marcado
                error_output = JudgeOutput(
                    example_id=example.id,
                    label="INCORRETA" if scenario == ScenarioType.SCENARIO_1 else "INACEITÁVEL",
                    reason_short=f"Erro na avaliação: {str(e)[:100]}",
                    aspect_labels=["erro_sistema"],
                    severity="blocking",
                )
                judge_outputs.append(error_output)

        return judge_outputs

    def _evaluate_single(
        self, example: ExampleRecord, scenario: ScenarioType, criteria: str
    ) -> JudgeOutput:
        """
        Avalia um único exemplo.

        Args:
            example: Exemplo a avaliar
            scenario: Cenário de dados
            criteria: Critérios de avaliação

        Returns:
            Output do Judge

        Raises:
            GeminiClientError: Se houver erro na chamada à API
        """
        # Selecionar prompt baseado no cenário
        if scenario == ScenarioType.SCENARIO_1:
            prompt_template = JUDGE_PROMPT_SCENARIO_1
            user_content = self._build_content_scenario_1(example, criteria)
        elif scenario == ScenarioType.SCENARIO_2:
            prompt_template = JUDGE_PROMPT_SCENARIO_2
            user_content = self._build_content_scenario_2(example, criteria)
        else:  # SCENARIO_3
            prompt_template = JUDGE_PROMPT_SCENARIO_3
            user_content = self._build_content_scenario_3(example, criteria)

        # Chamar Gemini com schema estruturado
        response = self.client.generate(
            system_prompt=prompt_template,
            user_content=user_content,
            response_schema=JudgeOutput,
        )

        # Garantir que example_id está correto
        if isinstance(response, JudgeOutput):
            response = JudgeOutput(
                example_id=example.id,
                label=response.label,
                reason_short=response.reason_short,
                aspect_labels=response.aspect_labels,
                severity=response.severity,
                evidence_from_output=response.evidence_from_output,
                evidence_from_input=response.evidence_from_input,
                evidence_from_ground_truth=response.evidence_from_ground_truth,
                evidence_from_human_feedback=response.evidence_from_human_feedback,
            )

        return response

    def _build_content_scenario_1(
        self, example: ExampleRecord, criteria: str
    ) -> str:
        """Constrói conteúdo para cenário 1."""
        return f"""Critérios de avaliação:
{criteria}

Input:
{example.input}

Saída do modelo:
{example.model_output}

Ground truth:
{example.ground_truth}"""

    def _build_content_scenario_2(
        self, example: ExampleRecord, criteria: str
    ) -> str:
        """Constrói conteúdo para cenário 2."""
        return f"""Critérios de avaliação:
{criteria}

Input:
{example.input}

Saída do modelo:
{example.model_output}

Ground truth:
{example.ground_truth}

Feedback humano:
{example.human_feedback}"""

    def _build_content_scenario_3(
        self, example: ExampleRecord, criteria: str
    ) -> str:
        """Constrói conteúdo para cenário 3."""
        content = f"""Critérios de avaliação:
{criteria}

Input:
{example.input}

Saída do modelo:
{example.model_output}

Feedback humano:
{example.human_feedback}"""

        if example.ground_truth:
            content += f"\n\nGround truth (opcional):\n{example.ground_truth}"

        return content

