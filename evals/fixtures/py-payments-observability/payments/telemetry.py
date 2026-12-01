"""House telemetry helpers. Structured JSON log lines and in-process metrics, collected by the platform agents."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter

_counts: Counter = Counter()
_observations: dict = {}
_sink = sys.stderr


def log_event(name: str, **fields) -> None:
    _sink.write(json.dumps({"ts": round(time.time(), 3), "event": name, **fields}, default=str) + "\n")


def count(name: str, **labels) -> None:
    _counts[(name, tuple(sorted(labels.items())))] += 1


def observe(name: str, value: float, **labels) -> None:
    _observations.setdefault((name, tuple(sorted(labels.items()))), []).append(value)


def snapshot() -> dict:
    """For tests: current metric values."""
    return {"counts": dict(_counts), "observations": {k: list(v) for k, v in _observations.items()}}


def reset(sink=None) -> None:
    """For tests: clear metrics and optionally redirect log output."""
    global _sink
    _counts.clear()
    _observations.clear()
    _sink = sink or sys.stderr
