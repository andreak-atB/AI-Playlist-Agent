"""Reproduce every count quoted in data/README.md.

Run from the project root:
    uv run python src/01_data_readme_checks.py

Reads only data/raw/spotify_tracks.csv and writes results/01_data_readme_checks.csv.
This script reports the raw file as it is. It does not clean, filter, or correct it.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
OUT = ROOT / "results"
OUT.mkdir(parents=True, exist_ok=True)

AUDIO_FEATURES = [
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


def work_key(frame: pd.DataFrame) -> pd.Series:
    """Normalized title + primary artist: the playlist-level song identity."""
    return (
        frame["track_name"].fillna("").str.lower().str.strip()
        + "|"
        + frame["artists"].fillna("").str.split(";").str[0].str.strip().str.lower()
    )


def main() -> None:
    frame = pd.read_csv(RAW)
    raw_column_count = len(frame.columns)
    print(f"Raw: {len(frame):,} rows, {raw_column_count} columns")
    data_columns = [column for column in frame.columns if column != "Unnamed: 0"]

    # Exact duplicate rows, ignoring the original row index.
    exact_duplicate_mask = frame.duplicated(subset=data_columns, keep=False)
    exact_duplicate_rows = frame.loc[exact_duplicate_mask]
    exact_groups = exact_duplicate_rows.groupby(data_columns, dropna=False).size()

    by_track = frame.groupby("track_id")

    # Same song title + primary artist, but more than one track_id.
    frame = frame.assign(work_key=work_key(frame))
    multi_id = frame.groupby("work_key").filter(lambda group: group["track_id"].nunique() > 1)
    signature_counts = multi_id.groupby("work_key")[["duration_ms", *AUDIO_FEATURES]].apply(
        lambda group: len(group.drop_duplicates())
    )

    # Clean catalogue, using the project's documented cleaning steps.
    without_missing = frame.dropna(subset=["track_name", "artists", "album_name"])
    print(
        f"Drop missing metadata: {len(frame):,} -> {len(without_missing):,} rows "
        f"({len(frame) - len(without_missing):,} removed) | "
        "row has no title, artist, or album"
    )

    deduplicated = without_missing.drop_duplicates("track_id")
    print(
        f"Deduplicate by track_id: {len(without_missing):,} -> {len(deduplicated):,} rows "
        f"({len(without_missing) - len(deduplicated):,} removed) | "
        "same recording repeated across genre rows"
    )

    clean = deduplicated.loc[deduplicated["explicit"] == False].copy()  # noqa: E712
    print(
        f"Keep explicit == False: {len(deduplicated):,} -> {len(clean):,} rows "
        f"({len(deduplicated) - len(clean):,} removed) | clean-only requirement"
    )

    missing_row = frame.loc[
        frame[["track_name", "artists", "album_name"]].isna().any(axis=1)
    ].iloc[0]

    metrics = {
        "raw_rows": len(frame),
        "raw_columns": raw_column_count,
        "unique_track_ids": frame["track_id"].nunique(),
        "extra_rows_repeating_track_id": len(frame) - frame["track_id"].nunique(),
        "max_rows_per_track_id": int(by_track.size().max()),
        "missing_artists": int(frame["artists"].isna().sum()),
        "missing_album_name": int(frame["album_name"].isna().sum()),
        "missing_track_name": int(frame["track_name"].isna().sum()),
        "exact_duplicate_extra_rows_excluding_index": int(
            frame.duplicated(subset=data_columns).sum()
        ),
        "exact_duplicate_groups_excluding_index": int(len(exact_groups)),
        "exact_duplicate_max_group_size": int(exact_groups.max()),
        "multi_genre_tracks": int((by_track["track_genre"].nunique() > 1).sum()),
        "max_genres_per_track": int(by_track["track_genre"].nunique().max()),
        "genres": frame["track_genre"].nunique(),
        "rows_per_genre_min": int(frame["track_genre"].value_counts().min()),
        "rows_per_genre_max": int(frame["track_genre"].value_counts().max()),
        "popularity_conflict_track_ids": int(
            (by_track["popularity"].nunique() > 1).sum()
        ),
        "explicit_false": int((frame["explicit"] == False).sum()),  # noqa: E712
        "explicit_true": int((frame["explicit"] == True).sum()),  # noqa: E712
        "mode_0_minor": int((frame["mode"] == 0).sum()),
        "mode_1_major": int((frame["mode"] == 1).sum()),
        "key_min": int(frame["key"].min()),
        "key_max": int(frame["key"].max()),
        "key_minus_one": int((frame["key"] == -1).sum()),
        "time_signature_0": int((frame["time_signature"] == 0).sum()),
        "time_signature_1": int((frame["time_signature"] == 1).sum()),
        "time_signature_3": int((frame["time_signature"] == 3).sum()),
        "time_signature_4": int((frame["time_signature"] == 4).sum()),
        "time_signature_5": int((frame["time_signature"] == 5).sum()),
        "duration_zero_rows": int((frame["duration_ms"] == 0).sum()),
        "duration_over_one_hour_rows": int((frame["duration_ms"] > 3_600_000).sum()),
        "duration_max_ms": int(frame["duration_ms"].max()),
        "loudness_positive_rows": int((frame["loudness"] > 0).sum()),
        "loudness_max_db": float(frame["loudness"].max()),
        "popularity_zero_rows": int((frame["popularity"] == 0).sum()),
        "popularity_100_rows": int((frame["popularity"] == 100).sum()),
        "danceability_zero_rows": int((frame["danceability"] == 0).sum()),
        "energy_zero_rows": int((frame["energy"] == 0).sum()),
        "speechiness_zero_rows": int((frame["speechiness"] == 0).sum()),
        "acousticness_zero_rows": int((frame["acousticness"] == 0).sum()),
        "instrumentalness_zero_rows": int((frame["instrumentalness"] == 0).sum()),
        "liveness_zero_rows": int((frame["liveness"] == 0).sum()),
        "valence_zero_rows": int((frame["valence"] == 0).sum()),
        "tempo_zero_rows": int((frame["tempo"] == 0).sum()),
        "multi_id_work_groups": int(multi_id["work_key"].nunique()),
        "multi_id_work_rows": len(multi_id),
        "multi_id_same_attributes_groups": int((signature_counts == 1).sum()),
        "multi_id_different_attributes_groups": int((signature_counts > 1).sum()),
        "clean_tracks": len(clean),
        "clean_primary_artist_works": clean["work_key"].nunique(),
        "missing_row_index": int(missing_row["Unnamed: 0"]),
        "missing_row_track_id": missing_row["track_id"],
        "missing_row_genre": missing_row["track_genre"],
        "missing_row_duration_ms": int(missing_row["duration_ms"]),
        "missing_row_popularity": int(missing_row["popularity"]),
    }

    for column in [
        "danceability",
        "energy",
        "loudness",
        "speechiness",
        "acousticness",
        "instrumentalness",
        "liveness",
        "valence",
        "tempo",
    ]:
        metrics[f"{column}_min"] = float(frame[column].min())
        metrics[f"{column}_max"] = float(frame[column].max())

    metrics["index_min"] = int(frame["Unnamed: 0"].min())
    metrics["index_max"] = int(frame["Unnamed: 0"].max())
    metrics["popularity_min"] = int(frame["popularity"].min())
    metrics["popularity_max"] = int(frame["popularity"].max())
    metrics["duration_min_ms"] = int(frame["duration_ms"].min())
    metrics["exact_duplicate_rows_in_groups"] = int(exact_duplicate_mask.sum())
    metrics["multi_id_unique_track_ids"] = int(multi_id["track_id"].nunique())
    metrics["multi_id_extra_track_ids"] = int(
        multi_id["track_id"].nunique() - multi_id["work_key"].nunique()
    )

    table = pd.DataFrame(
        [{"metric": key, "value": value} for key, value in metrics.items()]
    )
    table.to_csv(OUT / "01_data_readme_checks.csv", index=False)

    print(f"Unique track IDs: {frame['track_id'].nunique():,}")
    print(f"Exact duplicate extra rows (excluding index): {metrics['exact_duplicate_extra_rows_excluding_index']:,}")
    print(f"Multi-ID song groups: {metrics['multi_id_work_groups']:,} "
          f"(same attributes {metrics['multi_id_same_attributes_groups']:,}; "
          f"different attributes {metrics['multi_id_different_attributes_groups']:,})")
    print(f"Clean catalogue: {len(clean):,} tracks, "
          f"{clean['work_key'].nunique():,} primary-artist works")
    print("Saved results/01_data_readme_checks.csv")


if __name__ == "__main__":
    main()
