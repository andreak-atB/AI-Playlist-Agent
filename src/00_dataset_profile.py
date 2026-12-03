"""Build the first dataset profile and audit tables.

Run from the project root:
    uv run python src/00_dataset_profile.py

Reads only data/raw/spotify_tracks.csv and writes summary tables to results/.
"""

import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)


def primary_artist(series: pd.Series) -> pd.Series:
    """Return the first artist credit, normalized for comparison."""
    return series.fillna("").str.split(";").str[0].str.strip().str.lower()


def work_key(frame: pd.DataFrame) -> pd.Series:
    """Normalized title + primary artist: the playlist-level song identity."""
    return (
        frame["track_name"].fillna("").str.lower().str.strip()
        + "|"
        + primary_artist(frame["artists"])
    )


def log_step(name: str, before: int, after: int, reason: str) -> None:
    print(f"{name}: {before:,} -> {after:,} rows ({before - after:,} removed) | {reason}")


def main() -> None:
    frame = pd.read_csv(RAW)
    print(f"Raw: {len(frame):,} rows, {len(frame.columns)} columns")

    missing_mask = frame[["track_name", "artists", "album_name"]].isna().any(axis=1)
    without_missing = frame.loc[~missing_mask].copy()
    log_step(
        "Drop missing metadata",
        len(frame),
        len(without_missing),
        "row has no title, artist, or album and cannot be identified",
    )

    deduplicated = without_missing.drop_duplicates("track_id").copy()
    log_step(
        "Deduplicate by track_id",
        len(without_missing),
        len(deduplicated),
        "same recording repeated across genre rows",
    )

    clean = deduplicated.loc[deduplicated["explicit"] == False].copy()  # noqa: E712
    log_step(
        "Keep explicit == False",
        len(deduplicated),
        len(clean),
        "clean-only requirement",
    )

    clean["work_key"] = work_key(clean)
    print(f"Distinct title + primary artist works in clean catalogue: {clean['work_key'].nunique():,}")

    # Duplicate investigation -------------------------------------------------
    by_id = frame.groupby("track_id")
    popularity_conflicts = int((by_id["popularity"].nunique() > 1).sum())

    fields = [
        "track_name",
        "artists",
        "album_name",
        "popularity",
        "duration_ms",
        "explicit",
        "danceability",
        "energy",
        "key",
        "loudness",
        "mode",
        "speechiness",
        "acousticness",
        "instrumentalness",
        "liveness",
        "valence",
        "tempo",
        "time_signature",
    ]
    conflict_rows = [
        {"field": field, "n_track_ids": int((by_id[field].nunique() > 1).sum())}
        for field in fields
    ]
    conflict_table = pd.DataFrame(conflict_rows)
    conflict_table.loc[conflict_table["n_track_ids"] > 0].to_csv(
        OUT / "00_duplicate_conflicts.csv", index=False
    )

    title_artist_key = work_key(frame)
    title_artist_counts = (
        frame.assign(work_key=title_artist_key).groupby("work_key")["track_id"].nunique()
    )
    title_artist_groups = int((title_artist_counts > 1).sum())
    title_artist_extra = int(
        title_artist_counts[title_artist_counts > 1].sum()
        - len(title_artist_counts[title_artist_counts > 1])
    )

    title_artist_duration_key = title_artist_key + "|" + frame["duration_ms"].astype(str)
    title_artist_duration_counts = (
        frame.assign(work_key=title_artist_duration_key)
        .groupby("work_key")["track_id"]
        .nunique()
    )
    title_artist_duration_groups = int((title_artist_duration_counts > 1).sum())
    title_artist_duration_extra = int(
        title_artist_duration_counts[title_artist_duration_counts > 1].sum()
        - len(title_artist_duration_counts[title_artist_duration_counts > 1])
    )

    # Profile metrics ---------------------------------------------------------
    metrics = {
        "raw_sha256": hashlib.sha256(RAW.read_bytes()).hexdigest(),
        "raw_rows": len(frame),
        "raw_columns": len(frame.columns),
        "unique_track_ids": int(frame["track_id"].nunique()),
        "duplicate_extra_rows": int(len(frame) - frame["track_id"].nunique()),
        "max_rows_per_track_id": int(by_id.size().max()),
        "missing_metadata_rows": int(missing_mask.sum()),
        "clean_tracks": len(clean),
        "clean_primary_artist_works": int(clean["work_key"].nunique()),
        "multi_genre_tracks": int((by_id["track_genre"].nunique() > 1).sum()),
        "max_genres_per_track": int(by_id["track_genre"].nunique().max()),
        "popularity_conflict_track_ids": popularity_conflicts,
        "title_artist_groups_multiple_ids": title_artist_groups,
        "title_artist_extra_rows": title_artist_extra,
        "title_artist_duration_groups_multiple_ids": title_artist_duration_groups,
        "title_artist_duration_extra_rows": title_artist_duration_extra,
    }
    pd.DataFrame(
        [{"metric": key, "value": value} for key, value in metrics.items()]
    ).to_csv(OUT / "00_dataset_profile.csv", index=False)

    cleaning_steps = pd.DataFrame(
        [
            {"step": "raw", "rows": len(frame), "reason": "starting point"},
            {
                "step": "drop missing metadata",
                "rows": len(without_missing),
                "reason": "row has no title, artist, or album",
            },
            {
                "step": "deduplicate by track_id",
                "rows": len(deduplicated),
                "reason": "same recording repeated across genre rows",
            },
            {
                "step": "keep explicit == False",
                "rows": len(clean),
                "reason": "clean-only requirement",
            },
        ]
    )
    cleaning_steps.to_csv(OUT / "00_cleaning_counts.csv", index=False)

    # Feature summary ---------------------------------------------------------
    features = [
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
    feature_summary = (
        clean[features]
        .describe()
        .T[["mean", "50%", "std", "min", "max"]]
        .round(3)
        .rename(columns={"50%": "median"})
    )
    feature_summary.index.name = "feature"
    feature_summary.to_csv(OUT / "00_feature_summary.csv")

    # Popularity as a secondary signal ---------------------------------------
    popularity_max = frame.groupby("track_id")["popularity"].max().rename("popularity_max")
    with_popularity = clean.set_index("track_id").join(popularity_max)
    correlations = (
        with_popularity[features + ["popularity_max"]]
        .corr(method="spearman")["popularity_max"]
        .drop("popularity_max")
        .round(3)
        .rename("spearman_rho")
    )
    correlations.index.name = "feature"
    correlations.to_csv(OUT / "00_popularity_correlations.csv")

    # Data-quality notes ------------------------------------------------------
    zero_checks = ["duration_ms", "tempo", "time_signature", "energy", "acousticness"]
    zero_table = pd.DataFrame(
        [
            {"column": column, "zero_count": int((clean[column] == 0).sum())}
            for column in zero_checks
        ]
    )
    zero_table.to_csv(OUT / "00_zero_counts.csv", index=False)

    print("\nSaved tables:")
    for name in [
        "00_dataset_profile.csv",
        "00_cleaning_counts.csv",
        "00_duplicate_conflicts.csv",
        "00_feature_summary.csv",
        "00_popularity_correlations.csv",
        "00_zero_counts.csv",
    ]:
        print(f"  results/{name}")


if __name__ == "__main__":
    main()
