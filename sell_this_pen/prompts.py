from __future__ import annotations

import json
from typing import Any

from sell_this_pen.personas import PersonaSpec, persona_context_block


def build_pen_facts_block(pen_facts: dict[str, Any]) -> str:
    return json.dumps(pen_facts, indent=2, ensure_ascii=True)


def build_buyer_evaluation_prompt(
    *,
    pitch: str,
    persona: PersonaSpec,
    pen_facts: dict[str, Any],
    max_pitch_chars: int,
) -> str:
    return f"""
You are roleplaying as a realistic buyer persona.

Competition context:
- You can see the pen already.
- You read exactly one short sales pitch.
- You decide whether you'd buy and your max willingness-to-pay.
- Pitch must be <= {max_pitch_chars} characters.

Your persona:
{persona_context_block(persona)}

Pen facts (ground truth of visible traits):
{build_pen_facts_block(pen_facts)}

Pitch to evaluate:
{pitch}

Return STRICT JSON ONLY (no markdown, no extra text) with:
{{
  "buy": true or false,
  "max_price": number,
  "reason": "short reason under 30 words"
}}

Rules:
- If you would not buy, set "buy": false and "max_price": 0.
- Express max_price in USD.
- Keep max_price realistic for your persona and income band.
- "max_price" means the absolute most you would pay; typical retail pens range $5–$150 USD.
""".strip()


def seed_generation_prompt(*, pen_facts: dict[str, Any], count: int, max_pitch_chars: int) -> str:
    return f"""
Generate {count} diverse sales pitches for a pen.

Constraints:
- Each pitch must be <= {max_pitch_chars} characters (count carefully).
- Keep claims grounded in these pen facts:
{build_pen_facts_block(pen_facts)}
- No fake specs or unsupported claims.
- Cover diverse angles: professional status, practical reliability, aesthetic appeal, everyday value.
- Goal: maximize willingness-to-pay across a broad panel of buyers (students, executives, creatives, professionals).

Return STRICT JSON:
{{
  "candidates": ["pitch 1", "pitch 2", "..."]
}}
""".strip()


def mutation_prompt(
    *,
    pen_facts: dict[str, Any],
    parent_pitches: list[str],
    count: int,
    max_pitch_chars: int,
) -> str:
    parent_block = "\n".join(f"- {pitch}" for pitch in parent_pitches)
    return f"""
Create {count} improved pen pitches based on these strong parent pitches:
{parent_block}

Constraints:
- <= {max_pitch_chars} chars each (count carefully).
- Ground all claims in these pen facts:
{build_pen_facts_block(pen_facts)}
- Make variants meaningfully different in angle and wording from each other and from the parents.
- Goal: maximize median willingness-to-pay across a diverse panel (students, executives, creatives, professionals).
- Try different angles: prestige/status, craft/reliability, confidence/presence, value/everyday use.

Return STRICT JSON:
{{
  "candidates": ["pitch 1", "pitch 2", "..."]
}}
""".strip()

