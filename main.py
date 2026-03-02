from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from sell_this_pen.config import load_optimizer_config, load_pen_facts
from sell_this_pen.optimizer import optimize_prompt
from sell_this_pen.personas import synthetic_personas


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Optimize a 140-char sell-this-pen pitch.")
    parser.add_argument(
        "--optimizer-config",
        default="config/optimizer.yaml",
        help="Path to optimizer YAML config.",
    )
    parser.add_argument(
        "--pen-facts",
        default="config/pen_facts.yaml",
        help="Path to pen facts YAML config.",
    )
    parser.add_argument("--rounds", type=int, default=None, help="Override number of rounds.")
    parser.add_argument(
        "--candidates",
        type=int,
        default=None,
        help="Override candidates per round.",
    )
    parser.add_argument("--seed", type=int, default=None, help="Override RNG seed.")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose progress and API attempt logging.",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Override output directory for artifacts.",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Quick validation mode: rounds=1, candidates=6.",
    )
    return parser.parse_args()


def load_dotenv_file(path: str = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def main() -> None:
    load_dotenv_file()
    args = parse_args()
    optimizer_config = load_optimizer_config(args.optimizer_config)
    if args.verbose:
        optimizer_config.verbose = True
    pen_facts = load_pen_facts(args.pen_facts)
    personas = synthetic_personas()

    rounds = args.rounds
    candidates = args.candidates
    if args.smoke:
        rounds = 1
        candidates = 6

    result = optimize_prompt(
        personas=personas,
        pen_facts=pen_facts,
        config=optimizer_config,
        rounds_override=rounds,
        candidates_override=candidates,
        seed_override=args.seed,
        out_dir_override=args.out_dir,
    )

    best = result.get("best")
    if best:
        print("\nBest pitch")
        print("---------")
        print(best["pitch"])
        print(
            f"median={best['median_price']} | buy_rate={best['buy_rate']} | mean={best['mean_price']} | std={best['price_std']}"
        )

    print("\nTop ranked")
    print("----------")
    for idx, entry in enumerate(result.get("top_ranked", []), start=1):
        print(
            f"{idx}. {entry['pitch']} | median={entry['median_price']} | buy_rate={entry['buy_rate']} | mean={entry['mean_price']}"
        )

    run_id = result.get("run_id")
    out_dir = Path(result.get("out_dir", "out"))
    print("\nArtifacts")
    print("---------")
    print(out_dir / f"{run_id}.json")
    print(out_dir / f"{run_id}_leaderboard.csv")
    print("\nFull summary JSON")
    print("-----------------")
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
