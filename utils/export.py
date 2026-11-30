"""Export utilities — missing tests, no logging, unpinned deps."""

import pickle  # noqa: S403 — unsafe deserialisation for demo
import subprocess


def run_export_script(script_name: str) -> str:
    # command injection: script_name comes from user input
    result = subprocess.run(f"python scripts/{script_name}", shell=True, capture_output=True)  # noqa: S602,S607
    return result.stdout.decode()


def load_cached_report(path: str):
    with open(path, "rb") as f:
        # insecure deserialisation
        return pickle.load(f)  # noqa: S301


def generate_csv(rows):
    # TODO: add proper escaping for CSV injection
    lines = []
    for row in rows:
        lines.append(",".join(str(v) for v in row))
    return "\n".join(lines)
