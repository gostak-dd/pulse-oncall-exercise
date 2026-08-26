"""Pulse -- on-call impact ranker.

Build it here. `python main.py` should run at every point along the way.
"""
from pathlib import Path

DATA = Path(__file__).parent / "data"
EVENTS = DATA / "incidents.jsonl"
GOLDEN = DATA / "golden.json"


def main():
    print("event log :", EVENTS, "(%d KB)" % (EVENTS.stat().st_size // 1024))
    print("golden set:", GOLDEN)
    # Milestone 1 -- read the log, print a per-engineer aggregate
    # Milestone 2 -- features -> weighted score -> ranked leaderboard
    # Milestone 3 -- enrich incident text via enrichment.EnrichmentClient
    # Milestone 4 -- score your ranking against the golden set


if __name__ == "__main__":
    main()
