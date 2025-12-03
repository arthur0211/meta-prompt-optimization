"""Testes para modelos Pydantic."""

import pytest

from src.models.example import ExampleRecord
from src.models.judge import JudgeOutput, Severity, ScenarioType
from src.models.cluster import ErrorCluster, Prevalence
from src.models.prompt import PromptVersion, FewShot


def test_example_record():
    """Testa criação de ExampleRecord."""
    example = ExampleRecord(
        id="test_1",
        input="Test input",
        model_output="Test output",
    )
    assert example.id == "test_1"
    assert example.input == "Test input"
    assert example.model_output == "Test output"
    assert example.ground_truth is None
    assert example.human_feedback is None


def test_judge_output():
    """Testa criação de JudgeOutput."""
    output = JudgeOutput(
        example_id="ex_1",
        label="CORRETA",
        reason_short="Test reason",
        aspect_labels=["factualidade"],
        severity=Severity.STYLE,
    )
    assert output.example_id == "ex_1"
    assert output.label == "CORRETA"
    assert output.severity == Severity.STYLE


def test_error_cluster():
    """Testa criação de ErrorCluster."""
    cluster = ErrorCluster(
        name="Test Cluster",
        priority=3,
        severity="blocking",
        estimated_prevalence=Prevalence.MEDIA,
        problem_summary="Test problem",
    )
    assert cluster.name == "Test Cluster"
    assert cluster.priority == 3
    assert cluster.estimated_prevalence == Prevalence.MEDIA


def test_prompt_version():
    """Testa criação de PromptVersion."""
    version = PromptVersion(
        version_id="v1",
        prompt_text="Test prompt",
        origin="base",
    )
    assert version.version_id == "v1"
    assert version.prompt_text == "Test prompt"
    assert version.origin == "base"
    assert len(version.change_log) == 0
    assert len(version.few_shots) == 0

