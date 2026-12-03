"""Checkpoint 4 repeat check: track overlap between the two runs and the repeat.

Run from the project root:

    uv run python src/03_repeat_comparison.py

Inputs (written by the runs, not edited here):

    results/workflow/recommendations.csv
    results/autonomous/recommendations.csv
    results/repeat/playlist.csv

Outputs:

    results/repeat_comparison.csv
    results/repeat_overlap_summary.csv

This is a consistency check, not a quality comparison: the repeat has no ratings.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

SOURCES = {
    "supervised": RESULTS / "workflow" / "recommendations.csv",
    "autonomous": RESULTS / "autonomous" / "recommendations.csv",
    "repeat": RESULTS / "repeat" / "playlist.csv",
}


def main() -> None:
    frames = {}
    for name, path in SOURCES.items():
        frame = pd.read_csv(path, encoding="utf-8")
        frame["track_id"] = frame["track_id"].astype(str)
        print(f"{name}: {len(frame)} rows, {frame['track_id'].nunique()} distinct track_ids")
        frames[name] = frame

    ids = {name: set(frame["track_id"]) for name, frame in frames.items()}

    # One row per track that appears in at least one run.
    union = sorted(set().union(*ids.values()))
    rows = []
    meta = (
        pd.concat([frame.set_index("track_id")[["track_name", "artists"]] for frame in frames.values()])
        .reset_index()
        .drop_duplicates("track_id")
        .set_index("track_id")
    )
    for track_id in union:
        rows.append(
            {
                "track_id": track_id,
                "track_name": meta.loc[track_id, "track_name"],
                "artists": meta.loc[track_id, "artists"],
                "in_supervised": track_id in ids["supervised"],
                "in_autonomous": track_id in ids["autonomous"],
                "in_repeat": track_id in ids["repeat"],
                "n_runs": sum(track_id in s for s in ids.values()),
            }
        )
    comparison = pd.DataFrame(rows).sort_values(
        ["n_runs", "in_repeat", "in_autonomous", "in_supervised", "track_name"],
        ascending=[False, False, False, False, True],
    )
    comparison.to_csv(RESULTS / "repeat_comparison.csv", index=False, encoding="utf-8")
    print(f"rows in comparison (union of the three playlists): {len(comparison)}")

    pairs = [
        ("supervised", "autonomous"),
        ("supervised", "repeat"),
        ("autonomous", "repeat"),
    ]
    summary_rows = []
    for a, b in pairs:
        shared = ids[a] & ids[b]
        summary_rows.append(
            {
                "pair": f"{a} vs {b}",
                "n_a": len(ids[a]),
                "n_b": len(ids[b]),
                "shared": len(shared),
                "shared_ids": ";".join(sorted(shared)),
            }
        )
    summary_rows.append(
        {
            "pair": "all three",
            "n_a": 3,
            "n_b": 0,
            "shared": len(ids["supervised"] & ids["autonomous"] & ids["repeat"]),
            "shared_ids": ";".join(sorted(ids["supervised"] & ids["autonomous"] & ids["repeat"])),
        }
    )
    summary = pd.DataFrame(summary_rows)
    summary.to_csv(RESULTS / "repeat_overlap_summary.csv", index=False, encoding="utf-8")
    print(summary[["pair", "shared"]].to_string(index=False))


if __name__ == "__main__":
    main()
