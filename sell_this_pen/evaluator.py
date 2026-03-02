from __future__ import annotations

import json
import re
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from typing import Any

from sell_this_pen.llm import OpenAILLM
from sell_this_pen.personas import PersonaSpec
from sell_this_pen.prompts import build_buyer_evaluation_prompt


@dataclass(slots=True)
class PersonaEvaluation:
    persona_id: str
    persona_name_hint: str
    buy: bool
    max_price: float
    reason: str
    raw_response: str


@dataclass(slots=True)
class CandidateScore:
    pitch: str
    median_price: float
    buy_rate: float
    mean_price: float
    price_std: float
    prices: list[float]
    persona_results: list[PersonaEvaluation]

    def sort_key(self) -> tuple[float, float, float, float]:
        # Higher median/buy-rate/mean are better; lower std is better.
        return (self.median_price, self.buy_rate, self.mean_price, -self.price_std)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["persona_results"] = [asdict(result) for result in self.persona_results]
        return payload


def _extract_json_object(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty model response.")

    try:
        loaded = json.loads(text)
        if isinstance(loaded, dict):
            return loaded
    except json.JSONDecodeError:
        pass

    # Fallback: parse first JSON object from text.
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in model response.")

    loaded = json.loads(match.group(0))
    if not isinstance(loaded, dict):
        raise ValueError("Parsed JSON is not an object.")
    return loaded


def _normalize_eval(response_text: str) -> tuple[bool, float, str]:
    data = _extract_json_object(response_text)
    buy = bool(data.get("buy", False))
    max_price = data.get("max_price", 0)
    reason = str(data.get("reason", "")).strip()

    try:
        price_float = float(max_price)
    except (TypeError, ValueError):
        price_float = 0.0

    if not buy:
        price_float = 0.0
    if price_float < 0:
        price_float = 0.0

    return buy, round(price_float, 2), reason


def _eval_single_persona(
    *,
    llm: OpenAILLM,
    persona: PersonaSpec,
    prompt: str,
    max_retries_per_eval: int,
) -> tuple[bool, float, str, str]:
    """Evaluate one persona. Returns (buy, price, reason, raw_response)."""
    parsed_buy = False
    parsed_price = 0.0
    parsed_reason = "Failed to parse model response."
    raw_response = ""

    for retry_idx in range(max_retries_per_eval + 1):
        try:
            _parsed_json, raw_text = llm.json_completion(
                prompt,
                label=f"persona:{persona.id} retry:{retry_idx}",
            )
            raw_response = raw_text
            parsed_buy, parsed_price, parsed_reason = _normalize_eval(raw_text)
            break
        except Exception as exc:
            if llm.settings.verbose:
                print(f"    Persona {persona.id} attempt {retry_idx} FAILED ({type(exc).__name__}): {exc}")
            continue

    return parsed_buy, parsed_price, parsed_reason, raw_response


def evaluate_pitch(
    *,
    llm: OpenAILLM,
    pitch: str,
    personas: list[PersonaSpec],
    pen_facts: dict[str, Any],
    max_pitch_chars: int,
    max_retries_per_eval: int,
    run_id: str,
    max_workers: int = 1,
) -> CandidateScore:
    if llm.settings.verbose:
        print(f"Evaluating pitch across {len(personas)} personas: {pitch!r}")

    prompts = [
        build_buyer_evaluation_prompt(
            pitch=pitch,
            persona=persona,
            pen_facts=pen_facts,
            max_pitch_chars=max_pitch_chars,
        )
        for persona in personas
    ]

    # Run all persona evaluations concurrently; collect results in original order.
    ordered_results: list[tuple[bool, float, str, str]] = [None] * len(personas)  # type: ignore[list-item]
    workers = min(max_workers, len(personas))
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_idx = {
            executor.submit(
                _eval_single_persona,
                llm=llm,
                persona=persona,
                prompt=prompt,
                max_retries_per_eval=max_retries_per_eval,
            ): idx
            for idx, (persona, prompt) in enumerate(zip(personas, prompts))
        }
        for future in as_completed(future_to_idx):
            ordered_results[future_to_idx[future]] = future.result()

    persona_results: list[PersonaEvaluation] = []
    prices: list[float] = []
    for idx, (persona, (parsed_buy, parsed_price, parsed_reason, raw_response)) in enumerate(
        zip(personas, ordered_results)
    ):
        if llm.settings.verbose:
            tag = "BUY " if parsed_buy else "PASS"
            print(f"  Persona {idx+1}/{len(personas)} [{persona.id}]: [{tag}] ${parsed_price} — {parsed_reason[:50]!r}")
            if not parsed_buy and parsed_reason == "Failed to parse model response.":
                print(f"    WARNING: all retries failed for persona {persona.id}, defaulting to PASS/0")
        persona_results.append(
            PersonaEvaluation(
                persona_id=persona.id,
                persona_name_hint=persona.name_hint,
                buy=parsed_buy,
                max_price=parsed_price,
                reason=parsed_reason,
                raw_response=raw_response,
            )
        )
        prices.append(parsed_price)

    median_price = statistics.median(prices) if prices else 0.0
    buy_rate = (sum(1 for r in persona_results if r.buy) / len(persona_results)) if persona_results else 0.0
    mean_price = statistics.mean(prices) if prices else 0.0
    price_std = statistics.pstdev(prices) if len(prices) > 1 else 0.0

    return CandidateScore(
        pitch=pitch,
        median_price=round(median_price, 2),
        buy_rate=round(buy_rate, 4),
        mean_price=round(mean_price, 2),
        price_std=round(price_std, 2),
        prices=[round(price, 2) for price in prices],
        persona_results=persona_results,
    )

