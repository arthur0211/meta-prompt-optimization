"""Testes para JudgeService."""

import pytest
from unittest.mock import Mock, patch

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, ScenarioType, Severity
from src.services.judge_service import JudgeService
from tests.conftest import sample_examples


def test_judge_service_init(mock_gemini_client):
    """Testa inicialização do serviço."""
    service = JudgeService(mock_gemini_client)
    assert service.client == mock_gemini_client


@patch.object(JudgeService, "_evaluate_single")
def test_evaluate_batch(mock_evaluate_single, mock_gemini_client, sample_examples):
    """Testa avaliação de lote."""
    mock_output = JudgeOutput(
        example_id="ex_1",
        label="CORRETA",
        reason_short="Test",
        aspect_labels=[],
        severity=Severity.STYLE,
    )
    mock_evaluate_single.return_value = mock_output

    service = JudgeService(mock_gemini_client)
    results = service.evaluate_batch(
        sample_examples, ScenarioType.SCENARIO_1, "Test criteria", sample_size=2
    )

    assert len(results) == 2
    assert all(isinstance(r, JudgeOutput) for r in results)


def test_build_content_scenario_1(mock_gemini_client, sample_examples):
    """Testa construção de conteúdo para cenário 1."""
    service = JudgeService(mock_gemini_client)
    content = service._build_content_scenario_1(sample_examples[0], "Test criteria")

    assert "Test criteria" in content
    assert sample_examples[0].input in content
    assert sample_examples[0].model_output in content
    assert sample_examples[0].ground_truth in content

