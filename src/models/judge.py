"""Modelos relacionados ao Judge (LLM-as-a-Judge)."""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ScenarioType(str, Enum):
    """Tipo de cenário de dados."""

    SCENARIO_1 = "1"  # Ground truth sem feedback humano
    SCENARIO_2 = "2"  # Ground truth + feedback humano
    SCENARIO_3 = "3"  # Apenas feedback humano


class Severity(str, Enum):
    """Severidade do erro."""

    BLOCKING = "blocking"
    IMPORTANT = "important"
    STYLE = "style"


class JudgeOutput(BaseModel):
    """Output do Judge para um exemplo."""

    example_id: str = Field(..., description="ID do exemplo avaliado")
    label: str = Field(
        ...,
        description="Label binária: CORRETA/INCORRETA, ACEITÁVEL/INACEITÁVEL, ou ADEQUADA/INADEQUADA",
    )
    reason_short: str = Field(..., description="Razão curta da avaliação")
    aspect_labels: list[str] = Field(
        default_factory=list,
        description="Labels de aspectos (ex: factualidade, completude, tom)",
    )
    severity: Severity = Field(..., description="Severidade do erro")
    evidence_from_output: list[str] = Field(
        default_factory=list, description="Evidências literais da saída do modelo"
    )
    evidence_from_input: list[str] = Field(
        default_factory=list, description="Evidências literais do input"
    )
    evidence_from_ground_truth: list[str] = Field(
        default_factory=list, description="Evidências literais do ground truth"
    )
    evidence_from_human_feedback: list[str] = Field(
        default_factory=list, description="Evidências literais do feedback humano"
    )

    class Config:
        """Configuração do modelo."""

        frozen = True

