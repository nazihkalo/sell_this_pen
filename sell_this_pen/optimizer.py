from __future__ import annotations

import csv
import json
import random
import re
from dataclasses import asdict
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

from sell_this_pen.config import OptimizerConfig
from sell_this_pen.evaluator import CandidateScore, evaluate_pitch
from sell_this_pen.llm import LLMSettings, OpenAILLM
from sell_this_pen.personas import PersonaSpec
from sell_this_pen.prompts import mutation_prompt, seed_generation_prompt


def normalize_pitch(text: str, max_chars: int) -> str:
    compact = re.sub(r"\s+", " ", (text or "")).strip().strip('"').strip("'")
    if len(compact) <= max_chars:
        return compact
    return compact[: max_chars - 1].rstrip() + "…"


def _parse_candidates_json(raw_text: str) -> list[str]:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
        if not match:
            return []
        data = json.loads(match.group(0))

    candidates = data.get("candidates", [])
    if not isinstance(candidates, list):
        return []
    return [str(item) for item in candidates if str(item).strip()]


def _llm_generate_candidates(llm: OpenAILLM, prompt: str, max_chars: int) -> list[str]:
    _parsed_json, raw = llm.json_completion(prompt, label="candidate_generation")
    candidates = _parse_candidates_json(raw)
    return [normalize_pitch(candidate, max_chars=max_chars) for candidate in candidates]


def _default_seed_pitches() -> list[str]:
    return [
        "A pen that looks executive, writes smooth, and signals intent before you speak.",
        "Turn signatures into statements: sleek dark body, gold accents, and a classic fountain nib.",
        "For people who still value craft: refined fountain style that makes every note feel deliberate.",
        "Own the room in one stroke—premium fountain-pen style, polished finish, unmistakable presence.",
        "Not just for writing—this is the pen that makes ideas look worth funding.",
        "When details matter, use a pen that looks as precise as your thinking.",
        "A confident pen for serious moments: elegant lines, gold trim, and timeless fountain feel.",
        "Your handwriting deserves better than disposable. Upgrade to a pen built for presence.",
    ]


def _select_subset(personas: list[PersonaSpec], size: int, rng: random.Random) -> list[PersonaSpec]:
    if size >= len(personas):
        return personas
    # Always take the first `size` personas — they are ordered by expected WTP
    # so early rounds consistently train on the buyers that set the median.
    return personas[:size]


def _evaluate_batch(
    *,
    llm: OpenAILLM,
    pitches: list[str],
    personas: list[PersonaSpec],
    pen_facts: dict[str, Any],
    config: OptimizerConfig,
    run_id: str,
) -> list[CandidateScore]:
    evaluated: list[CandidateScore] = []
    for idx, pitch in enumerate(pitches):
        if llm.settings.verbose:
            preview = pitch[:60] + ("…" if len(pitch) > 60 else "")
            print(f"\nCandidate {idx+1}/{len(pitches)}: {preview!r}")
        score = evaluate_pitch(
            llm=llm,
            pitch=pitch,
            personas=personas,
            pen_facts=pen_facts,
            max_pitch_chars=config.max_pitch_chars,
            max_retries_per_eval=config.max_retries_per_eval,
            run_id=f"{run_id}-cand{idx}",
            max_workers=config.max_workers,
        )
        if llm.settings.verbose:
            print(
                f"  -> median={score.median_price} buy_rate={score.buy_rate:.0%}"
                f" mean={score.mean_price} std={score.price_std}"
            )
        evaluated.append(score)
    evaluated.sort(key=lambda score: score.sort_key(), reverse=True)
    return evaluated


def _build_next_generation(
    *,
    llm: OpenAILLM,
    ranked: list[CandidateScore],
    pen_facts: dict[str, Any],
    config: OptimizerConfig,
    rng: random.Random,
) -> list[str]:
    if not ranked:
        return [normalize_pitch(pitch, config.max_pitch_chars) for pitch in _default_seed_pitches()]

    survivor_count = max(2, int(round(len(ranked) * config.survivor_ratio)))
    survivors = [entry.pitch for entry in ranked[:survivor_count]]
    next_gen = list(survivors)

    # Mutations
    if config.mutations_per_round > 0:
        parent_pool = survivors[: max(2, min(5, len(survivors)))]
        if llm.settings.verbose:
            print(f"  Generating {config.mutations_per_round} mutations from {len(parent_pool)} parents…")
        mutate_prompt = mutation_prompt(
            pen_facts=pen_facts,
            parent_pitches=parent_pool,
            count=config.mutations_per_round,
            max_pitch_chars=config.max_pitch_chars,
        )
        next_gen.extend(_llm_generate_candidates(llm, mutate_prompt, max_chars=config.max_pitch_chars))

    # Recombinations (pick pairs and request fewer outputs each loop)
    for recomb_idx in range(config.recombinations_per_round):
        if len(survivors) < 2:
            break
        parent_a, parent_b = rng.sample(survivors, k=2)
        if llm.settings.verbose:
            print(f"  Recombination {recomb_idx+1}/{config.recombinations_per_round}…")
        recombine_prompt = mutation_prompt(
            pen_facts=pen_facts,
            parent_pitches=[parent_a, parent_b],
            count=2,
            max_pitch_chars=config.max_pitch_chars,
        )
        next_gen.extend(
            _llm_generate_candidates(llm, recombine_prompt, max_chars=config.max_pitch_chars)
        )

    # Deduplicate while preserving order and cap size.
    seen: set[str] = set()
    deduped: list[str] = []
    for pitch in next_gen:
        if not pitch:
            continue
        normalized = normalize_pitch(pitch, config.max_pitch_chars)
        if normalized not in seen:
            seen.add(normalized)
            deduped.append(normalized)
        if len(deduped) >= config.candidates_per_round:
            break

    if len(deduped) < config.candidates_per_round:
        for pitch in _default_seed_pitches():
            normalized = normalize_pitch(pitch, config.max_pitch_chars)
            if normalized not in seen:
                seen.add(normalized)
                deduped.append(normalized)
            if len(deduped) >= config.candidates_per_round:
                break

    result = deduped[: config.candidates_per_round]
    if llm.settings.verbose:
        print(f"  Next generation ready: {len(result)} candidates")
    return result


def _write_artifacts(
    *,
    run_id: str,
    out_dir: Path,
    rounds: list[dict[str, Any]],
    final_ranked: list[CandidateScore],
    config: OptimizerConfig,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "run_id": run_id,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "config": asdict(config),
        "rounds": rounds,
        "final_ranked": [entry.to_dict() for entry in final_ranked],
    }

    json_path = out_dir / f"{run_id}.json"
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2, ensure_ascii=True)

    csv_path = out_dir / f"{run_id}_leaderboard.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "rank",
                "pitch",
                "median_price",
                "buy_rate",
                "mean_price",
                "price_std",
            ],
        )
        writer.writeheader()
        for rank, entry in enumerate(final_ranked, start=1):
            writer.writerow(
                {
                    "rank": rank,
                    "pitch": entry.pitch,
                    "median_price": entry.median_price,
                    "buy_rate": entry.buy_rate,
                    "mean_price": entry.mean_price,
                    "price_std": entry.price_std,
                }
            )


def optimize_prompt(
    *,
    personas: list[PersonaSpec],
    pen_facts: dict[str, Any],
    config: OptimizerConfig,
    rounds_override: int | None = None,
    candidates_override: int | None = None,
    seed_override: int | None = None,
    out_dir_override: str | None = None,
) -> dict[str, Any]:
    rounds_count = rounds_override if rounds_override is not None else config.rounds
    candidates_per_round = (
        candidates_override if candidates_override is not None else config.candidates_per_round
    )
    seed = seed_override if seed_override is not None else config.seed
    out_dir = Path(out_dir_override or config.out_dir)

    working_config = OptimizerConfig(
        rounds=rounds_count,
        candidates_per_round=candidates_per_round,
        survivor_ratio=config.survivor_ratio,
        mutations_per_round=config.mutations_per_round,
        recombinations_per_round=config.recombinations_per_round,
        early_subset_size=config.early_subset_size,
        max_pitch_chars=config.max_pitch_chars,
        max_retries_per_eval=config.max_retries_per_eval,
        seed=seed,
        top_n_display=config.top_n_display,
        out_dir=str(out_dir),
        use_seed_generation=config.use_seed_generation,
        request_pause_seconds=config.request_pause_seconds,
        max_workers=config.max_workers,
        model=config.model,
        temperature=config.temperature,
        max_completion_tokens=config.max_completion_tokens,
        timeout_seconds=config.timeout_seconds,
        api_max_attempts=config.api_max_attempts,
        backoff_initial_seconds=config.backoff_initial_seconds,
        backoff_multiplier=config.backoff_multiplier,
        verbose=config.verbose,
    )
    llm = OpenAILLM(
        LLMSettings(
            model=working_config.model,
            temperature=working_config.temperature,
            max_completion_tokens=working_config.max_completion_tokens,
            timeout_seconds=working_config.timeout_seconds,
            api_max_attempts=working_config.api_max_attempts,
            backoff_initial_seconds=working_config.backoff_initial_seconds,
            backoff_multiplier=working_config.backoff_multiplier,
            request_pause_seconds=working_config.request_pause_seconds,
            verbose=working_config.verbose,
        )
    )

    rng = random.Random(seed)
    run_id = f"run_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}"

    initial = [normalize_pitch(pitch, working_config.max_pitch_chars) for pitch in _default_seed_pitches()]
    if working_config.use_seed_generation and len(initial) < candidates_per_round:
        extra_count = candidates_per_round - len(initial)
        seed_prompt = seed_generation_prompt(
            pen_facts=pen_facts,
            count=extra_count,
            max_pitch_chars=working_config.max_pitch_chars,
        )
        initial.extend(
            _llm_generate_candidates(llm, seed_prompt, max_chars=working_config.max_pitch_chars)
        )

    candidates = []
    seen = set()
    for pitch in initial:
        if pitch and pitch not in seen:
            seen.add(pitch)
            candidates.append(pitch)
        if len(candidates) >= candidates_per_round:
            break

    if len(candidates) < candidates_per_round:
        for pitch in _default_seed_pitches():
            normalized = normalize_pitch(pitch, working_config.max_pitch_chars)
            if normalized not in seen:
                seen.add(normalized)
                candidates.append(normalized)
            if len(candidates) >= candidates_per_round:
                break

    rounds_payload: list[dict[str, Any]] = []
    final_ranked: list[CandidateScore] = []

    if working_config.verbose:
        # Rough estimate: early rounds use early_subset_size personas, final round uses all.
        early_rounds = max(0, rounds_count - 1)
        final_round_calls = candidates_per_round * len(personas)
        early_round_calls = early_rounds * candidates_per_round * working_config.early_subset_size
        gen_calls = early_rounds * (1 + working_config.recombinations_per_round)  # mutations + recombinations
        total_est = early_round_calls + final_round_calls + gen_calls
        print(
            f"\n=== Run {run_id} ===\n"
            f"  {rounds_count} rounds × {candidates_per_round} candidates\n"
            f"  Early rounds use {working_config.early_subset_size}/{len(personas)} personas, "
            f"final round uses all {len(personas)}\n"
            f"  Estimated API calls: ~{total_est}"
        )

    for round_idx in range(working_config.rounds):
        if working_config.verbose:
            print(f"\n=== Round {round_idx+1}/{working_config.rounds} ===")
        final_round = round_idx == working_config.rounds - 1
        eval_personas = (
            personas
            if final_round
            else _select_subset(personas, working_config.early_subset_size, rng)
        )
        if working_config.verbose:
            phase = "final" if final_round else "staged"
            print(f"Evaluating {len(candidates)} candidates using {len(eval_personas)} personas ({phase})")
        ranked = _evaluate_batch(
            llm=llm,
            pitches=candidates,
            personas=eval_personas,
            pen_facts=pen_facts,
            config=working_config,
            run_id=f"{run_id}-r{round_idx+1}",
        )
        if working_config.verbose and ranked:
            best = ranked[0]
            print(
                f"\n--- Round {round_idx+1} complete ---\n"
                f"  Best: median={best.median_price} buy_rate={best.buy_rate:.0%}"
                f" mean={best.mean_price}\n"
                f"  Pitch: {best.pitch!r}"
            )
        rounds_payload.append(
            {
                "round_index": round_idx + 1,
                "is_final_round": final_round,
                "evaluated_personas": [persona.id for persona in eval_personas],
                "ranked": [entry.to_dict() for entry in ranked],
            }
        )

        if final_round:
            final_ranked = ranked
            break

        candidates = _build_next_generation(
            llm=llm,
            ranked=ranked,
            pen_facts=pen_facts,
            config=working_config,
            rng=rng,
        )

    _write_artifacts(
        run_id=run_id,
        out_dir=out_dir,
        rounds=rounds_payload,
        final_ranked=final_ranked,
        config=working_config,
    )
    if working_config.verbose:
        print(f"\nArtifacts written: {out_dir / run_id}.json, {out_dir / run_id}_leaderboard.csv")

    best = final_ranked[0] if final_ranked else None
    return {
        "run_id": run_id,
        "out_dir": str(out_dir),
        "best": best.to_dict() if best else None,
        "top_ranked": [entry.to_dict() for entry in final_ranked[: working_config.top_n_display]],
        "rounds": rounds_payload,
    }

