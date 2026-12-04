#!/usr/bin/env python3
"""Print git trailer flags for this session's token value since the last run, subagents included.

Token value is what the tokens would cost at API list prices. A subscription bills a flat fee instead.
"""
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home() / ".claude"

# USD per million tokens at API list prices: input, output, cache read.
# Unknown models price as Opus.
PRICES = {
    "claude-fable-5-2": (8.00, 40.00, 0.20),
    "claude-fable-5-1": (10.00, 50.00, 1.00),
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-sonnet-5": (2.00, 10.00, 0.20),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
}


def cost(model, u):
    inp, out, read = PRICES.get(model, PRICES["claude-opus-5-5"])
    writes = u.get("cache_creation") or {}
    return (
        u.get("input_tokens", 0) * inp
        + u.get("output_tokens", 0) * out
        + u.get("cache_read_input_tokens", 0) * read
        + writes.get("ephemeral_5m_input_tokens", 0) * inp * 1.25
        + writes.get("ephemeral_1h_input_tokens", 0) * inp * 2
    ) / 1e6


session = os.environ.get("CLAUDE_CODE_SESSION_ID") or sys.exit("CLAUDE_CODE_SESSION_ID is not set")
marker = HOME / "token-value" / session

# The marker holds counted message ids, not a time.
# Transcript lines land late and out of order across files, so a time cut-off misses or repeats replies.
counted = set(marker.read_text().split()) if marker.exists() else set()

replies = {}
for main in (HOME / "projects").glob(f"*/{session}.jsonl"):
    # rglob reaches workflow agents in subagents/workflows/*/.
    for path in [main, *main.with_suffix("").rglob("subagents/**/*.jsonl")]:
        for line in path.open():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue  # Claude Code may be mid-write on the last line
            msg = row.get("message")
            if isinstance(msg, dict) and msg.get("usage") and msg.get("id") not in counted:
                replies[msg["id"]] = (msg.get("model", ""), msg["usage"], row["timestamp"])

by_model = Counter()
for model, u, _ in replies.values():
    by_model[model] += cost(model, u)
dollars = sum(by_model.values())

# "claude-opus-5-5" reads as "Opus 5.5".
top = by_model.most_common(1)[0][0] if by_model else "none"
family, *version = top.removeprefix("claude-").split("-")
model = f"{family.title()} {'.'.join(version)}".strip()

# Sum of gaps between replies.
# A gap up to 15 minutes is reading time and counts.
# A longer gap means the user walked away and counts as zero.
times = sorted(datetime.fromisoformat(ts) for _, _, ts in replies.values())
times.append(datetime.now(timezone.utc))
gaps = [(b - a).total_seconds() for a, b in zip(times, times[1:])]
seconds = sum(g for g in gaps if g <= 15 * 60)
minutes = int(seconds // 60) if len(times) > 1 else 0
spent = f"{minutes // 60}h{minutes % 60}m" if minutes >= 60 else f"{minutes}m"

marker.parent.mkdir(exist_ok=True)
marker.write_text("\n".join(counted | replies.keys()))
# Single quotes keep the shell from reading $0 as a variable.
print(f"--trailer 'Token-Value: ${dollars:.2f}' --trailer 'Model: {model}' --trailer 'Time-Spent: {spent}'")
