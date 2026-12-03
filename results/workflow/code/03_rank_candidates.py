"""Rank the checkpoint 3 candidate pool and build the 15-track shortlist.

Run from the project root:
    uv run python src/03_rank_candidates.py

Reads the derived pool from src/02 and writes:
- data/derived/checkpoint3_workflow/ranked_candidates.csv (all pool tracks)
- results/workflow/shortlist_15.csv
- results/workflow/shortlist_skipped_same_family.csv
- results/workflow/distance_drivers.csv
- results/workflow/sensitivity_no_instrumentalness.csv (diagnostic only)

Approved method: z-scores over the pool, equal weights (tempo weight 0 only
for unknown-tempo tracks, of which the pool has none), Euclidean distance to
the three-seed centroid, one version per song family, tie-break popularity
then track_id. No playlist is selected here.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived" / "checkpoint3_workflow"
OUT = ROOT / "results" / "workflow"

FEATURES = [
    "danceability",
    "energy",
    "loudness",
    "speechiness",
    "acousticness",
    "instrumentalness",
    "liveness",
    "valence",
    "tempo",
]

SHORTLIST_SIZE = 15


def z_scores(frame: pd.DataFrame, scaling: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            feature: (frame[feature] - scaling.loc[feature, "mean"]) / scaling.loc[feature, "sd"]
            for feature in FEATURES
        },
        index=frame.index,
    )


def weighted_distance(z: pd.DataFrame, target: pd.Series, weights: pd.DataFrame) -> pd.Series:
    """Weighted root-mean-square distance in z-units."""
    delta = z.subtract(target, axis="columns")
    return np.sqrt((weights * delta.pow(2)).sum(axis=1) / weights.sum(axis=1))


def main() -> None:
    pool = pd.read_csv(DERIVED / "candidate_pool.csv")
    scaling = pd.read_csv(OUT / "feature_scaling.csv").set_index("feature")
    seeds = pd.read_csv(ROOT / "results" / "checkpoint3_seed_confirmation.csv").set_index("track_id")

    leaked_seeds = sorted(set(seeds.index) & set(pool["track_id"]))
    if leaked_seeds:
        raise SystemExit(f"Seed recordings found in the candidate pool: {leaked_seeds}")

    pool = pool.assign(pool_index=pool.index)
    z = z_scores(pool, scaling)
    seed_z = z_scores(seeds, scaling)
    centroid = seed_z.mean()

    # Equal weights, except tempo for unknown-tempo tracks (none in this pool).
    weights = pd.DataFrame(1.0, index=pool.index, columns=FEATURES)
    weights.loc[pool["tempo_unknown"].fillna(False), "tempo"] = 0.0

    pool = pool.assign(distance=weighted_distance(z, centroid, weights))
    for track_id in seeds.index:
        pool[f"distance_{track_id}"] = weighted_distance(z, seed_z.loc[track_id], weights)
    seed_distance_columns = [f"distance_{track_id}" for track_id in seeds.index]
    pool["nearest_seed"] = (
        pool[seed_distance_columns].idxmin(axis=1).str.replace("distance_", "", regex=False)
    )
    pool["distance_to_nearest_seed"] = pool[seed_distance_columns].min(axis=1)

    # Contribution of each feature to each track's squared distance.
    delta = z.subtract(centroid, axis="columns")
    contributions = weights * delta.pow(2)
    contributions = contributions.div(contributions.sum(axis=1), axis=0)
    contributions_by_index = contributions.assign(pool_index=pool["pool_index"]).set_index("pool_index")
    z_by_index = z.assign(pool_index=pool["pool_index"]).set_index("pool_index")

    pool = pool.assign(distance_4dp=pool["distance"].round(4))
    ranked = pool.sort_values(
        ["distance_4dp", "popularity_used", "track_id"], ascending=[True, False, True]
    )
    ranked["rank_all"] = np.arange(1, len(ranked) + 1)

    # One version per song family, then the first 15 families.
    seen: dict[str, str] = {}
    shortlist_rows: list[pd.Series] = []
    skipped_rows: list[dict[str, object]] = []
    for _, row in ranked.iterrows():
        family = row["song_family"]
        if family in seen:
            skipped_rows.append(
                {
                    "rank_all": int(row["rank_all"]),
                    "track_id": row["track_id"],
                    "track_name": row["track_name"],
                    "primary_artist": row["primary_artist"],
                    "song_family": family,
                    "distance": round(float(row["distance"]), 6),
                    "kept_track_id": seen[family],
                }
            )
            continue
        seen[family] = row["track_id"]
        shortlist_rows.append(row)
        if len(shortlist_rows) == SHORTLIST_SIZE:
            break

    shortlist = pd.DataFrame(shortlist_rows).reset_index(drop=True)
    shortlist.insert(0, "shortlist_rank", range(1, len(shortlist) + 1))
    shortlist["distance"] = shortlist["distance"].round(6)
    shortlist["distance_to_nearest_seed"] = shortlist["distance_to_nearest_seed"].round(6)

    driver_labels = []
    for pool_index in shortlist["pool_index"]:
        top = contributions_by_index.loc[pool_index].sort_values(ascending=False).head(3)
        driver_labels.append("; ".join(f"{feature} ({value:.0%})" for feature, value in top.items()))
    shortlist["top_distance_drivers"] = driver_labels

    for feature in FEATURES:
        shortlist[f"z_{feature}"] = z_by_index.loc[shortlist["pool_index"], feature].to_numpy()

    output_columns = [
        "shortlist_rank",
        "track_id",
        "track_name",
        "artists",
        "primary_artist",
        "album_name",
        "song_family",
        "genre_labels",
        "explicit",
        "duration_ms",
        "popularity_used",
        "distance",
        "distance_to_nearest_seed",
        "nearest_seed",
        "top_distance_drivers",
        *FEATURES,
        *[f"z_{feature}" for feature in FEATURES],
        *seed_distance_columns,
    ]
    shortlist[output_columns].round(
        {**{feature: 6 for feature in FEATURES}, **{f"z_{feature}": 4 for feature in FEATURES},
         **{column: 6 for column in seed_distance_columns}}
    ).to_csv(OUT / "shortlist_15.csv", index=False, encoding="utf-8")

    pd.DataFrame(skipped_rows).to_csv(
        OUT / "shortlist_skipped_same_family.csv", index=False, encoding="utf-8"
    )

    ranked_out = ranked.drop(columns=["distance_4dp"]).copy()
    ranked_out.to_csv(DERIVED / "ranked_candidates.csv", index=False, encoding="utf-8")

    driver_table = pd.DataFrame(
        {
            "feature": FEATURES,
            "mean_share_shortlist": [
                float(contributions_by_index.loc[shortlist["pool_index"], feature].mean())
                for feature in FEATURES
            ],
            "mean_share_pool": [float(contributions[feature].mean()) for feature in FEATURES],
        }
    ).sort_values("mean_share_shortlist", ascending=False)
    driver_table.round(4).to_csv(OUT / "distance_drivers.csv", index=False, encoding="utf-8")

    # Diagnostic only: ranking without instrumentalness. Not used for selection.
    other_features = [feature for feature in FEATURES if feature != "instrumentalness"]
    alternative_distance = weighted_distance(
        z[other_features], centroid[other_features], weights[other_features]
    )
    alternative = pool.assign(distance_no_inst=alternative_distance).sort_values(
        ["distance_no_inst", "popularity_used", "track_id"], ascending=[True, False, True]
    )
    seen_alt: set[str] = set()
    alt_rows = []
    for _, row in alternative.iterrows():
        if row["song_family"] in seen_alt:
            continue
        seen_alt.add(row["song_family"])
        alt_rows.append(row)
        if len(alt_rows) == SHORTLIST_SIZE:
            break
    alt_shortlist = pd.DataFrame(alt_rows).assign(
        in_approved_shortlist=lambda frame: frame["track_id"].isin(shortlist["track_id"])
    )
    alt_shortlist[
        ["track_id", "track_name", "primary_artist", "distance_no_inst", "in_approved_shortlist"]
    ].round(6).to_csv(OUT / "sensitivity_no_instrumentalness.csv", index=False, encoding="utf-8")
    overlap = int(alt_shortlist["track_id"].isin(shortlist["track_id"]).sum())

    print(f"Pool ranked: {len(ranked):,} tracks")
    print(f"Shortlist: {len(shortlist)} tracks from {shortlist['song_family'].nunique()} song families")
    print(f"Families skipped because a closer version was already taken: {len(skipped_rows)}")
    print(f"Distinct primary artists in shortlist: {shortlist['primary_artist'].nunique()}")
    print(f"Unknown-tempo tracks ranked: {int(pool['tempo_unknown'].sum())}")
    print(f"Diagnostic overlap with a ranking that drops instrumentalness: {overlap} of {SHORTLIST_SIZE}")
    print()
    print(
        shortlist[
            ["shortlist_rank", "track_id", "track_name", "primary_artist", "genre_labels", "distance", "nearest_seed"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
