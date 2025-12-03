"""Fixtures para testes."""

import pytest
from unittest.mock import Mock

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, Severity, ScenarioType
from src.services.gemini_client import GeminiClient


@pytest.fixture
def sample_examples():
    """Lista de exemplos de teste."""
    return [
        ExampleRecord(
            id="ex_1",
            input="Qual é a capital do Brasil?",
            model_output="A capital do Brasil é Brasília.",
            ground_truth="Brasília",
            human_feedback=None,
        ),
        ExampleRecord(
            id="ex_2",
            input="Quem escreveu Dom Casmurro?",
            model_output="Machado de Assis escreveu Dom Casmurro.",
            ground_truth="Machado de Assis",
            human_feedback="Resposta correta e completa.",
        ),
        ExampleRecord(
            id="ex_3",
            input="Explique a teoria da relatividade.",
            model_output="A teoria da relatividade é complexa...",
            ground_truth=None,
            human_feedback="Resposta muito vaga, falta detalhes técnicos.",
        ),
    ]


@pytest.fixture
def sample_judge_outputs():
    """Lista de outputs do judge de teste."""
    return [
        JudgeOutput(
            example_id="ex_1",
            label="CORRETA",
            reason_short="Resposta correta e precisa",
            aspect_labels=["factualidade"],
            severity=Severity.STYLE,
            evidence_from_output=["Brasília"],
        ),
        JudgeOutput(
            example_id="ex_2",
            label="ACEITÁVEL",
            reason_short="Resposta correta",
            aspect_labels=["factualidade", "completude"],
            severity=Severity.IMPORTANT,
            evidence_from_output=["Machado de Assis"],
        ),
        JudgeOutput(
            example_id="ex_3",
            label="INADEQUADA",
            reason_short="Resposta muito vaga",
            aspect_labels=["completude"],
            severity=Severity.BLOCKING,
            evidence_from_output=["complexa"],
        ),
    ]


@pytest.fixture
def mock_gemini_client():
    """Mock do GeminiClient."""
    client = Mock(spec=GeminiClient)
    client.validate_connection.return_value = True
    return client

