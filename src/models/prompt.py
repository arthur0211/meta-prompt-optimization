"""Modelos relacionados a versões de prompts."""

from typing import Optional
from pydantic import BaseModel, Field


class FewShot(BaseModel):
    """Exemplo few-shot sugerido."""

    label: str = Field(..., description="Label do exemplo")
    input: str = Field(..., description="Input do exemplo")
    good_output: str = Field(..., description="Saída esperada/correta")
    comment: Optional[str] = Field(None, description="Comentário sobre o exemplo")

    class Config:
        """Configuração do modelo."""

        frozen = True


class PromptVersion(BaseModel):
    """Versão de um prompt (base ou otimizado)."""

    version_id: str = Field(..., description="ID da versão")
    prompt_text: str = Field(..., description="Texto do prompt")
    origin: str = Field(..., description="Origem: 'base' ou 'optimized'")
    change_log: list[str] = Field(
        default_factory=list, description="Lista de mudanças realizadas"
    )
    few_shots: list[FewShot] = Field(
        default_factory=list, description="Few-shots sugeridos"
    )

    class Config:
        """Configuração do modelo."""

        frozen = True

