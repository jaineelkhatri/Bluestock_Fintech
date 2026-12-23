"""Exercise ten real HTTP screener requests concurrently and record their timings."""

from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

import requests

from src.screener.engine import ROOT


def run(base="http://127.0.0.1:8000"):
    """Return per-request timing and total wall time."""

    def fetch(index):
        started = perf_counter()
        response = requests.get(
            f"{base}/api/v1/screener",
            params={"min_roe": 15 + index, "max_de": 1},
            timeout=10,
        )
        response.raise_for_status()
        return index + 1, perf_counter() - started, len(response.json())

    start = perf_counter()
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(fetch, range(10)))
    return results, perf_counter() - start


def main():
    """Record measured performance for the final review."""
    results, total = run()
    summary = [
        "# Sprint 6 local performance",
        "",
        f"All ten live screener requests completed in {total:.3f} seconds wall-clock time.",
        "",
        "| Request | Time (seconds) | Matching companies |",
        "|---:|---:|---:|",
    ]
    summary.extend(
        f"| {index} | {elapsed:.3f} | {count} |" for index, elapsed, count in results
    )
    summary.extend(
        [
            "",
            "Profile timing and acceptance results are recorded in the acceptance checklist.",
        ]
    )
    (ROOT / "output/perf_notes.md").write_text(
        "\n".join(summary) + "\n", encoding="utf-8"
    )
    print(f"10 requests in {total:.3f}s")
    if total >= 10:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
