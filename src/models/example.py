"""Modelo para registros de exemplo do dataset."""

from typing import Any, Optional
from pydantic import BaseModel, Field


class ExampleRecord(BaseModel):
    """Registro de um exemplo do dataset."""

    id: str = Field(..., description="Identificador único do exemplo")
    input: str = Field(..., description="Input do exemplo")
    model_output: str = Field(..., description="Saída do modelo")
    ground_truth: Optional[str] = Field(None, description="Ground truth (opcional)")
    human_feedback: Optional[str] = Field(None, description="Feedback humano (opcional)")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Metadados extras")

    class Config:
        """Configuração do modelo."""

        frozen = True

