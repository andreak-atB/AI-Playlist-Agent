"""Checkpoint 3 comparison: combine the two rating sheets, summarise, and plot.

Run from the project root:

    uv run python src/02_checkpoint3_comparison.py

Inputs (written by the two runs, not edited here):

    results/workflow/ratings_template.csv
    results/workflow/recommendations.csv
    results/autonomous/ratings_template.csv
    results/autonomous/recommendations.csv

Outputs:

    results/checkpoint3_ratings_combined.csv
    results/checkpoint3_summary.csv
    results/checkpoint3_fit_comparison.png

The comparison is descriptive: one run per condition, 10 tracks each.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

RUNS = {
    "supervised": RESULTS / "workflow",
    "autonomous": RESULTS / "autonomous",
}

COLORS = {
    "shared": "#8c8c8c",
    "supervised": "#2f6f9f",
    "autonomous": "#c4622d",
}

FEATURES = ["energy", "valence", "acousticness", "tempo"]


def load_run(name: str, folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    ratings = pd.read_csv(folder / "ratings_template.csv")
    recs = pd.read_csv(folder / "recommendations.csv")

    if len(ratings) != 10:
        raise SystemExit(f"{name}: expected 10 rating rows, found {len(ratings)}")
    if len(recs) != 10:
        raise SystemExit(f"{name}: expected 10 recommendation rows, found {len(recs)}")

    missing = ratings[["fit_1_5", "keep_yes_no"]].isna().any(axis=1)
    if missing.any():
        raise SystemExit(f"{name}: blank fit/keep on rows {list(ratings.index[missing])}")

    fits = ratings["fit_1_5"]
    if not fits.between(1, 5).all() or (fits % 1 != 0).any():
        raise SystemExit(f"{name}: fit must be whole numbers 1-5")

    keeps = ratings["keep_yes_no"].astype(str).str.strip().str.lower()
    if not keeps.isin(["yes", "no"]).all():
        raise SystemExit(f"{name}: keep must be yes or no")

    if list(ratings["track_id"]) != list(recs["track_id"]):
        raise SystemExit(f"{name}: rating track order does not match recommendations.csv")

    ratings = ratings.copy()
    ratings["keep_yes_no"] = keeps
    ratings["fit_1_5"] = fits.astype(int)

    meta = recs[["track_id", *[f for f in FEATURES if f in recs.columns]]].copy()
    meta["distance_as_reported"] = recs["distance"]
    if "nearest_seed" in recs.columns:
        meta["nearest_seed"] = recs["nearest_seed"]

    merged = ratings.merge(meta, on="track_id", how="left", validate="one_to_one")
    merged.insert(0, "condition", name)
    merged["keep"] = (merged["keep_yes_no"] == "yes").astype(int)
    return merged, recs


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for condition in ["supervised", "autonomous"]:
        part = df[df["condition"] == condition]
        for subset in ["all", "shared", "unique"]:
            if subset == "all":
                chunk = part
            elif subset == "shared":
                chunk = part[part["selection"] == "shared"]
            else:
                chunk = part[part["selection"] == "unique"]
            rows.append(
                {
                    "condition": condition,
                    "subset": subset,
                    "n_tracks": len(chunk),
                    "mean_fit": round(float(chunk["fit_1_5"].mean()), 3),
                    "sd_fit": round(float(chunk["fit_1_5"].std(ddof=1)), 3),
                    "keep_n": int(chunk["keep"].sum()),
                    "keep_rate": round(float(chunk["keep"].mean()), 3),
                }
            )
    return pd.DataFrame(rows)


def plot(df: pd.DataFrame, out: Path) -> None:
    shared_ids = set(df.loc[df["selection"] == "shared", "track_id"])
    sup = df[df["condition"] == "supervised"].set_index("track_id")
    aut = df[df["condition"] == "autonomous"].set_index("track_id")

    groups = [
        (
            "Shared\n(n=5)",
            [sup.loc[t, "fit_1_5"] for t in sorted(shared_ids)],
            [sup.loc[t, "keep"] for t in sorted(shared_ids)],
            COLORS["shared"],
        ),
        (
            "Supervised-only\n(n=5)",
            [sup.loc[t, "fit_1_5"] for t in sup.index if t not in shared_ids],
            [sup.loc[t, "keep"] for t in sup.index if t not in shared_ids],
            COLORS["supervised"],
        ),
        (
            "Autonomous-only\n(n=5)",
            [aut.loc[t, "fit_1_5"] for t in aut.index if t not in shared_ids],
            [aut.loc[t, "keep"] for t in aut.index if t not in shared_ids],
            COLORS["autonomous"],
        ),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.4))
    plt.rcParams.update({"font.size": 10})

    for x, (label, fits, keeps, color) in enumerate(groups):
        n = len(fits)
        offsets = [((i - (n - 1) / 2) * 0.22) for i in range(n)]
        ax1.scatter(
            [x + o for o in offsets],
            fits,
            s=70,
            color=color,
            edgecolor="white",
            linewidth=0.8,
            zorder=3,
        )
        mean_fit = sum(fits) / n
        ax1.hlines(mean_fit, x - 0.3, x + 0.3, color=color, linewidth=2.5, zorder=4)
        ax1.annotate(
            f"{mean_fit:.1f}",
            (x + 0.32, mean_fit),
            va="center",
            ha="left",
            fontsize=9,
            color=color,
        )

        rate = sum(keeps) / n
        ax2.bar(x, rate, width=0.55, color=color, alpha=0.85)
        ax2.annotate(
            f"{sum(keeps)}/{n}",
            (x, rate + 0.03),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax1.set_title("A. Fit rating (1-5)")
    ax1.set_ylabel("Fit")
    ax1.set_ylim(0.8, 5.4)
    ax1.set_yticks([1, 2, 3, 4, 5])
    ax1.set_xticks(range(3))
    ax1.set_xticklabels([g[0] for g in groups])
    ax1.grid(axis="y", color="#dddddd", linewidth=0.8, zorder=0)
    ax1.set_axisbelow(True)

    ax2.set_title("B. Keep rate")
    ax2.set_ylabel("Share kept")
    ax2.set_ylim(0, 1.05)
    ax2.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax2.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax2.set_xticks(range(3))
    ax2.set_xticklabels([g[0] for g in groups])
    ax2.grid(axis="y", color="#dddddd", linewidth=0.8, zorder=0)
    ax2.set_axisbelow(True)

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.text(
        0.01,
        -0.02,
        "Shared = the 5 tracks recommended by both runs. One run per condition; descriptive only.",
        fontsize=8,
        color="#555555",
    )
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    frames = []
    for name, folder in RUNS.items():
        merged, _ = load_run(name, folder)
        frames.append(merged)

    df = pd.concat(frames, ignore_index=True)

    shared = set(df.loc[df["condition"] == "supervised", "track_id"]) & set(
        df.loc[df["condition"] == "autonomous", "track_id"]
    )
    df["selection"] = df["track_id"].apply(lambda t: "shared" if t in shared else "unique")

    # Verify the shared tracks were rated identically before treating them as one group.
    sup_shared = (
        df[(df["condition"] == "supervised") & (df["selection"] == "shared")]
        .set_index("track_id")[["fit_1_5", "keep_yes_no"]]
        .sort_index()
    )
    aut_shared = (
        df[(df["condition"] == "autonomous") & (df["selection"] == "shared")]
        .set_index("track_id")[["fit_1_5", "keep_yes_no"]]
        .sort_index()
    )
    identical = sup_shared.equals(aut_shared)

    df["comments"] = df["comments"].fillna("")
    df = df.sort_values(["condition", "track_order"]).reset_index(drop=True)

    combined_cols = [
        "condition",
        "selection",
        "track_order",
        "track_id",
        "track_name",
        "artists",
        "fit_1_5",
        "keep_yes_no",
        "keep",
        "comments",
        *[f for f in FEATURES if f in df.columns],
        "distance_as_reported",
        "nearest_seed",
    ]
    combined = df[[c for c in combined_cols if c in df.columns]]
    combined.to_csv(RESULTS / "checkpoint3_ratings_combined.csv", index=False)

    summary = summarise(df)
    summary.to_csv(RESULTS / "checkpoint3_summary.csv", index=False)

    plot(df, RESULTS / "checkpoint3_fit_comparison.png")

    print(f"combined ratings: {len(combined)} rows -> results/checkpoint3_ratings_combined.csv")
    print(f"shared tracks: {len(shared)}; shared ratings identical: {identical}")
    print()
    print(summary.to_string(index=False))
    print()
    for condition in ["supervised", "autonomous"]:
        part = df[df["condition"] == condition]
        print(
            f"{condition}: {len(part)} tracks, mean fit {part['fit_1_5'].mean():.2f}, "
            f"keep {int(part['keep'].sum())}/{len(part)}"
        )


if __name__ == "__main__":
    main()
