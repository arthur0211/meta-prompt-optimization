"""Serviço de avaliação e comparação de prompts."""

from typing import List, Dict
from pydantic import BaseModel, Field

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, ScenarioType
from src.services.judge_service import JudgeService


class ComparisonResult(BaseModel):
    """Resultado da comparação entre prompts."""

    base_pass_count: int = Field(..., description="Contagem PASS do prompt base")
    base_fail_count: int = Field(..., description="Contagem FAIL do prompt base")
    optimized_pass_count: int = Field(
        ..., description="Contagem PASS do prompt otimizado"
    )
    optimized_fail_count: int = Field(
        ..., description="Contagem FAIL do prompt otimizado"
    )
    base_aspect_counts: Dict[str, int] = Field(
        default_factory=dict, description="Contagem por aspecto (base)"
    )
    optimized_aspect_counts: Dict[str, int] = Field(
        default_factory=dict, description="Contagem por aspecto (otimizado)"
    )
    label_changes: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Lista de mudanças de label (ex: [{'example_id': '1', 'from': 'FAIL', 'to': 'PASS'}])",
    )


class EvaluationService:
    """Serviço para avaliação e comparação de prompts."""

    def __init__(self, judge_service: JudgeService):
        """
        Inicializa o serviço.

        Args:
            judge_service: Serviço de judge para reavaliação
        """
        self.judge_service = judge_service

    def compare_prompts(
        self,
        base_prompt: str,
        optimized_prompt: str,
        examples: List[ExampleRecord],
        scenario: ScenarioType,
        criteria: str,
        sample_size: int = 100,
    ) -> ComparisonResult:
        """
        Compara dois prompts executando judge em ambos.

        Args:
            base_prompt: Prompt base
            optimized_prompt: Prompt otimizado
            examples: Lista de exemplos para validação
            scenario: Cenário de dados
            criteria: Critérios de avaliação
            sample_size: Tamanho da amostra de validação

        Returns:
            Resultado da comparação
        """
        # Amostrar exemplos para validação
        import random

        if len(examples) > sample_size:
            validation_examples = random.sample(examples, sample_size)
        else:
            validation_examples = examples

        # Avaliar com prompt base (nota: no MVP, não executamos o prompt novamente,
        # apenas reavaliamos os outputs existentes. Para comparação real, seria
        # necessário executar o modelo com ambos os prompts, mas isso está fora do escopo do MVP)
        # Por enquanto, vamos assumir que temos outputs do judge já feitos anteriormente
        # e vamos comparar com novos outputs do prompt otimizado

        # Para o MVP, vamos fazer uma comparação simplificada:
        # - Reavaliar os mesmos exemplos (assumindo que os outputs do modelo mudariam
        #   se executássemos com o prompt otimizado, mas como não temos isso, vamos
        #   apenas simular ou usar os outputs existentes)

        # Por simplicidade no MVP, vamos retornar uma estrutura que pode ser preenchida
        # com dados reais quando os prompts forem executados

        # Contar labels base (assumindo que já temos judge_outputs anteriores)
        # Isso será preenchido pela UI quando houver dados reais

        return ComparisonResult(
            base_pass_count=0,
            base_fail_count=0,
            optimized_pass_count=0,
            optimized_fail_count=0,
            base_aspect_counts={},
            optimized_aspect_counts={},
            label_changes=[],
        )

    def _count_labels(
        self, judge_outputs: List[JudgeOutput], positive_labels: List[str]
    ) -> tuple[int, int]:
        """
        Conta labels PASS/FAIL.

        Args:
            judge_outputs: Outputs do judge
            positive_labels: Labels consideradas como PASS

        Returns:
            Tupla (pass_count, fail_count)
        """
        pass_count = sum(
            1 for output in judge_outputs if output.label in positive_labels
        )
        fail_count = len(judge_outputs) - pass_count
        return pass_count, fail_count

    def _count_aspects(self, judge_outputs: List[JudgeOutput]) -> Dict[str, int]:
        """
        Conta ocorrências de cada aspecto.

        Args:
            judge_outputs: Outputs do judge

        Returns:
            Dicionário com contagem por aspecto
        """
        aspect_counts: Dict[str, int] = {}
        for output in judge_outputs:
            for aspect in output.aspect_labels:
                aspect_counts[aspect] = aspect_counts.get(aspect, 0) + 1
        return aspect_counts

    def _find_label_changes(
        self,
        base_outputs: List[JudgeOutput],
        optimized_outputs: List[JudgeOutput],
        positive_labels: List[str],
    ) -> List[Dict[str, str]]:
        """
        Encontra mudanças de label entre base e otimizado.

        Args:
            base_outputs: Outputs do prompt base
            optimized_outputs: Outputs do prompt otimizado
            positive_labels: Labels consideradas como PASS

        Returns:
            Lista de mudanças
        """
        base_dict = {out.example_id: out for out in base_outputs}
        optimized_dict = {out.example_id: out for out in optimized_outputs}

        changes = []
        for example_id in base_dict:
            if example_id not in optimized_dict:
                continue

            base_label = base_dict[example_id].label
            optimized_label = optimized_dict[example_id].label

            base_is_pass = base_label in positive_labels
            optimized_is_pass = optimized_label in positive_labels

            if base_is_pass != optimized_is_pass:
                changes.append(
                    {
                        "example_id": example_id,
                        "from": "PASS" if base_is_pass else "FAIL",
                        "to": "PASS" if optimized_is_pass else "FAIL",
                    }
                )

        return changes

