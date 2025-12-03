"""Modelos relacionados a clusters de erro."""

from enum import Enum
from pydantic import BaseModel, Field


class Prevalence(str, Enum):
    """Prevalência estimada do cluster."""

    BAIXA = "baixa"
    MEDIA = "média"
    ALTA = "alta"


class ErrorCluster(BaseModel):
    """Cluster de erros identificado pelo Miner."""

    name: str = Field(..., description="Nome do cluster")
    priority: int = Field(..., ge=1, le=5, description="Prioridade (1-5)")
    severity: str = Field(..., description="Severidade: blocking, important, style")
    estimated_prevalence: Prevalence = Field(..., description="Prevalência estimada")
    problem_summary: str = Field(..., description="Resumo do problema")
    rules: list[str] = Field(default_factory=list, description="Regras sugeridas")
    representative_example_ids: list[str] = Field(
        default_factory=list, description="IDs dos exemplos representativos"
    )

    class Config:
        """Configuração do modelo."""

        frozen = True

