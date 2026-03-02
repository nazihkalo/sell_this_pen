from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class OptimizerConfig:
    rounds: int
    candidates_per_round: int
    survivor_ratio: float
    mutations_per_round: int
    recombinations_per_round: int
    early_subset_size: int
    max_pitch_chars: int
    max_retries_per_eval: int
    seed: int
    top_n_display: int
    out_dir: str
    use_seed_generation: bool
    request_pause_seconds: float
    max_workers: int
    model: str
    temperature: float
    max_completion_tokens: int
    timeout_seconds: float
    api_max_attempts: int
    backoff_initial_seconds: float
    backoff_multiplier: float
    verbose: bool


def read_yaml(path: str | Path) -> dict[str, Any]:
    resolved = Path(path).expanduser().resolve()
    with resolved.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected a mapping in {resolved}, got {type(data).__name__}.")
    return data


def load_pen_facts(path: str | Path) -> dict[str, Any]:
    return read_yaml(path)


def load_optimizer_config(path: str | Path) -> OptimizerConfig:
    raw = read_yaml(path)
    return OptimizerConfig(
        rounds=int(raw.get("rounds", 3)),
        candidates_per_round=int(raw.get("candidates_per_round", 12)),
        survivor_ratio=float(raw.get("survivor_ratio", 0.4)),
        mutations_per_round=int(raw.get("mutations_per_round", 8)),
        recombinations_per_round=int(raw.get("recombinations_per_round", 4)),
        early_subset_size=int(raw.get("early_subset_size", 6)),
        max_pitch_chars=int(raw.get("max_pitch_chars", 140)),
        max_retries_per_eval=int(raw.get("max_retries_per_eval", 2)),
        seed=int(raw.get("seed", 42)),
        top_n_display=int(raw.get("top_n_display", 5)),
        out_dir=str(raw.get("out_dir", "out")),
        use_seed_generation=bool(raw.get("use_seed_generation", True)),
        request_pause_seconds=float(raw.get("request_pause_seconds", 0.0)),
        max_workers=int(raw.get("max_workers", 15)),
        model=str(raw.get("model", "gpt-4o-mini")),
        temperature=float(raw.get("temperature", 0.7)),
        max_completion_tokens=int(raw.get("max_completion_tokens", 350)),
        timeout_seconds=float(raw.get("timeout_seconds", 60)),
        api_max_attempts=int(raw.get("api_max_attempts", 6)),
        backoff_initial_seconds=float(raw.get("backoff_initial_seconds", 2)),
        backoff_multiplier=float(raw.get("backoff_multiplier", 2)),
        verbose=bool(raw.get("verbose", False)),
    )

