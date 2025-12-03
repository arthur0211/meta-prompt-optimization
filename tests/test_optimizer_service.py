"""Testes para OptimizerService."""

import pytest
from unittest.mock import Mock

from src.models.cluster import ErrorCluster, Prevalence
from src.models.prompt import PromptVersion
from src.services.optimizer_service import OptimizerService
from tests.conftest import sample_examples


def test_optimizer_service_init(mock_gemini_client):
    """Testa inicialização do serviço."""
    service = OptimizerService(mock_gemini_client)
    assert service.client == mock_gemini_client


def test_build_clusters_summary(mock_gemini_client):
    """Testa construção de resumo de clusters."""
    clusters = [
        ErrorCluster(
            name="Test Cluster",
            priority=3,
            severity="blocking",
            estimated_prevalence=Prevalence.MEDIA,
            problem_summary="Test problem",
            rules=["Rule 1"],
            representative_example_ids=[],
        )
    ]

    service = OptimizerService(mock_gemini_client)
    summary = service._build_clusters_summary(clusters)

    assert "Test Cluster" in summary
    assert "Test problem" in summary
    assert "Rule 1" in summary

