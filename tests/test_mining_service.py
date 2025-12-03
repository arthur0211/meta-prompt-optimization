"""Testes para MiningService."""

import pytest
from unittest.mock import Mock, patch

from src.models.judge import JudgeOutput, Severity
from src.models.cluster import ErrorCluster, Prevalence
from src.services.mining_service import MiningService
from tests.conftest import sample_judge_outputs, sample_examples


def test_mining_service_init(mock_gemini_client):
    """Testa inicialização do serviço."""
    service = MiningService(mock_gemini_client)
    assert service.client == mock_gemini_client


@patch.object(MiningService, "_create_clusters_schema")
def test_generate_report(mock_schema, mock_gemini_client, sample_judge_outputs, sample_examples):
    """Testa geração de relatório."""
    # Mock da resposta
    mock_response_data = {
        "global_clusters": [
            {
                "name": "Test Cluster",
                "priority": 3,
                "severity": "blocking",
                "estimated_prevalence": "média",
                "problem_summary": "Test problem",
                "rules": ["Rule 1"],
                "representative_example_ids": ["ex_1"],
            }
        ]
    }

    mock_schema_instance = Mock()
    mock_schema.return_value = mock_schema_instance

    mock_gemini_client.generate.return_value = mock_response_data

    service = MiningService(mock_gemini_client)
    clusters = service.generate_report(sample_judge_outputs, sample_examples)

    assert len(clusters) > 0
    assert all(isinstance(c, ErrorCluster) for c in clusters)

