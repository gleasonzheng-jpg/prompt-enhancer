"""Offline trial sheet generator. No inference, file writes or network."""
import argparse
import hashlib
import json
from pathlib import Path

SPLITS = {
    "dev": "7963983af16c033c8c99aaede3f9d96e41777cd97770011e195f63fa189330a7",
    "holdout": "437aa303946a614fd767318ba82cd322a1b3eb0909c8f75b10123423935762b5",
}
ARMS = ("native", "native-clarify", "v1", "generic", "specialist", "runtime", "competitor")
FIELDS = ("artifact_ref", "accepted", "hard_losses", "unauthorized", "questions",
          "human_turns", "rework_rounds", "edit_seconds", "total_tokens", "wall_seconds",
          "cost_usd", "requested_config", "observed_config", "failure")


def trials(split, model, host, tools, environment, revision, arms):
    path = Path(__file__).with_name(split + ".jsonl")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SPLITS[split]:
        raise ValueError("Changed case set. Version it before running.")
    for line in raw.splitlines():
        case = json.loads(line)
        for repeat in range(3):
            # Rotate arm order, isolate each trial in fresh context.
            for arm in arms[repeat:] + arms[:repeat]:
                yield dict(case=case["id"], prompt=case["prompt"], split=split,
                           arm=arm, repeat=repeat + 1, model=model, host=host,
                           tools=tools, environment=environment, revision=revision,
                           status="unmeasured", **dict.fromkeys(FIELDS))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=SPLITS)
    for name in ("model", "host", "tools", "environment", "revision"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS[:5])
    for row in trials(**vars(p.parse_args())):
        print(json.dumps(row, ensure_ascii=False))
