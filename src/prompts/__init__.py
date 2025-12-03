"""Templates de prompts para Judge, Miner e Optimizer."""

from .judge_prompts import (
    JUDGE_PROMPT_SCENARIO_1,
    JUDGE_PROMPT_SCENARIO_2,
    JUDGE_PROMPT_SCENARIO_3,
)
from .miner_prompts import MINER_PROMPT
from .optimizer_prompts import OPTIMIZER_PROMPT

__all__ = [
    "JUDGE_PROMPT_SCENARIO_1",
    "JUDGE_PROMPT_SCENARIO_2",
    "JUDGE_PROMPT_SCENARIO_3",
    "MINER_PROMPT",
    "OPTIMIZER_PROMPT",
]

