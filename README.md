# Sell This Pen Optimizer (Direct OpenAI)

This project optimizes a <=140-character sales pitch by simulating 15 synthetic buyer personas with direct OpenAI calls and ranking by:

1. median willingness-to-pay (primary),
2. buy-rate (tiebreaker),
3. mean price,
4. lower price variance.

Challenge page: https://www.optimizationarena.com/persuasion

## Setup

Make sure `.env` contains your key:

`OPENAI_API_KEY=...`

Dependencies are managed with `uv`.

## Files

- `main.py`: CLI entrypoint.
- `sell_this_pen/personas.py`: fixed synthetic persona panel (15 buyers).
- `sell_this_pen/llm.py`: OpenAI client wrapper with retry/backoff/throttling.
- `sell_this_pen/evaluator.py`: per-pitch persona evaluation (`buy`, `max_price`, `reason`).
- `sell_this_pen/optimizer.py`: iterative search (seed -> mutate/recombine -> rank).
- `config/pen_facts.yaml`: editable product facts grounded in what buyers can see.
- `config/optimizer.yaml`: optimization + model + throttling settings.
- `out/`: generated run artifacts.

## Run

Normal run:

```bash
uv run python main.py
```

Smoke test (quick wiring check):

```bash
uv run python main.py --smoke
```

Verbose smoke test (shows per-request progress):

```bash
uv run python main.py --smoke --verbose
```

Custom run:

```bash
uv run python main.py --rounds 4 --candidates 16 --seed 7 --out-dir out
```

If you hit 429s (rate limits), slow it down via `config/optimizer.yaml`:

- `request_pause_seconds` (pause before every API call)
- `api_max_attempts`
- `backoff_initial_seconds`
- `backoff_multiplier`

## Output

Each run writes:

- `out/<run_id>.json` with round-by-round details, full persona responses, final ranking.
- `out/<run_id>_leaderboard.csv` with compact ranking metrics.

The terminal also prints:

- best pitch and score,
- top N ranked pitches,
- artifact paths.

## Edit Pen Facts

Update `config/pen_facts.yaml` whenever you have better product visibility (e.g., new SVG/image). The optimizer uses these facts in every evaluation and candidate generation prompt.

## Key Config Knobs

`config/optimizer.yaml` important fields:

- Search: `rounds`, `candidates_per_round`, `survivor_ratio`, `mutations_per_round`, `recombinations_per_round`
- Scoring constraints: `max_pitch_chars`, `early_subset_size`
- OpenAI: `model`, `temperature`, `max_completion_tokens`, `timeout_seconds`
- Reliability/throttling: `api_max_attempts`, `request_pause_seconds`, `backoff_initial_seconds`, `backoff_multiplier`

## Validation Checklist

Use this sequence:

1. `uv run python main.py --smoke`
2. confirm all pitches shown are <=140 chars.
3. inspect JSON artifact and verify final-round candidates each have 15 persona evaluations.
4. run full optimization (`uv run python main.py`).
