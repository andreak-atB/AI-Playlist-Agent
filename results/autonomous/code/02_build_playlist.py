"""Checkpoint 3 autonomous run: build and validate a 10-track playlist.

Run from the project root:
    uv run python src/02_build_playlist.py

Reads only data/raw/spotify_tracks.csv (plus the confirmed seed file in results/).
Writes run outputs to results/autonomous/, a derived eligible-pool table to
data/derived/, and a preserved copy of this script to results/autonomous/code/.

Method (all choices are documented in results/autonomous/decision_log.md):
  * Start from the raw file, drop the one row with missing metadata, deduplicate
    by track_id. Explicit tracks are allowed, so there is no explicit filter.
  * Exclude the three seed track_ids, the three seed primary artists, and every
    recording in the three seed song families (normalized title + primary artist).
  * Treat tempo == 0 as unknown and drop those rows from ranking.
  * Apply an intention-eligibility gate: keep rock-family catalogue genres only,
    because the fixed listening intention is "Chill evening rock playlist."
  * Standardize nine audio features on the eligible pool, compute the seed
    centroid, and rank by Euclidean distance in that standardized space.
  * Use maximum observed popularity only as a tie-breaker, never as a main signal.
  * Pick the 10 closest tracks with no repeated primary artist and no repeated
    song family (one version per family).
"""

from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
SEED_CONFIRMATION = ROOT / "results" / "checkpoint3_seed_confirmation.csv"
OUT = ROOT / "results" / "autonomous"
DERIVED = ROOT / "data" / "derived"
CODE_OUT = OUT / "code"

EXPECTED_SHA256 = "B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD"

SEED_IDS = [
    "2ctvdKmETyOzPb2GiJJT53",  # Pink Floyd - Breathe (In the Air)
    "52dm9op3rbfAkc1LGXgipW",  # The Rolling Stones - Wild Horses - 2009 Mix
    "1SDiiE3v2z89VxC3aVRKHQ",  # Led Zeppelin - Since I've Been Loving You - Remaster
]
EXCLUDED_PRIMARY_ARTISTS = {"pink floyd", "the rolling stones", "led zeppelin"}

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

# The duplicate/version rule in data/README.md uses all audio features, not only
# the nine ranking features. key, mode, and time_signature are checked here too.
AUDIO_FEATURES_FOR_DUPLICATES = FEATURES + ["key", "mode", "time_signature"]

# Catalogue genres treated as the rock family for the stated intention.
# This is an explicit, documented interpretation of "rock", not a property of
# the data. Metal subgenres and non-rock genres are excluded.
ROCK_GENRES = {
    "alt-rock",
    "alternative",
    "british",
    "emo",
    "garage",
    "grunge",
    "hard-rock",
    "indie",
    "j-rock",
    "power-pop",
    "psych-rock",
    "punk",
    "punk-rock",
    "rock",
    "rock-n-roll",
    "rockabilly",
}

N_RECOMMENDATIONS = 10


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def primary_artist(series: pd.Series) -> pd.Series:
    """First credit before ';', stripped for display."""
    return series.fillna("").str.split(";").str[0].str.strip()


def normalized_title(series: pd.Series) -> pd.Series:
    """Normalize a title for song-family matching.

    Steps: lower-case, straighten curly apostrophes, remove bracketed asides,
    cut at the ' - ' version separator, collapse whitespace. This maps
    'Wild Horses - 2009 Mix' and 'Wild Horses' to the same family, and maps
    'Breathe (In the Air)' to 'breathe'.
    """
    text = series.fillna("").astype(str).str.lower().str.strip()
    text = text.str.replace("\u2019", "'", regex=False).str.replace("\u2018", "'", regex=False)
    text = text.str.replace(r"[\(\[].*?[\)\]]", " ", regex=True)
    text = text.str.split(" - ").str[0]
    return text.str.replace(r"\s+", " ", regex=True).str.strip()


def log_step(rows: list[dict], step: str, before: int, after: int, reason: str) -> None:
    rows.append(
        {
            "step": step,
            "before": before,
            "after": after,
            "removed": before - after,
            "reason": reason,
        }
    )
    print(f"{step}: {before:,} -> {after:,} rows ({before - after:,} removed) | {reason}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    DERIVED.mkdir(parents=True, exist_ok=True)
    CODE_OUT.mkdir(parents=True, exist_ok=True)

    raw_sha_start = sha256(RAW).upper()
    print(f"Raw SHA-256 at start: {raw_sha_start}")
    if raw_sha_start != EXPECTED_SHA256.upper():
        raise SystemExit("Raw file SHA-256 does not match the fixed input; stopping.")

    raw = pd.read_csv(RAW)
    raw_rows, raw_columns = len(raw), len(raw.columns)
    print(f"Raw: {raw_rows:,} rows, {raw_columns} columns")
    row_steps: list[dict] = []

    # ------------------------------------------------------------------ seeds
    seed_raw = raw.loc[raw["track_id"].isin(SEED_IDS)].copy()
    if seed_raw["track_id"].nunique() != len(SEED_IDS):
        raise SystemExit("Not all three seed track_ids were found exactly.")
    seed_raw = seed_raw.drop_duplicates("track_id")
    print(f"Seeds found: {len(seed_raw)}")

    confirmation = pd.read_csv(SEED_CONFIRMATION).set_index("track_id")
    seed_check_ok = True
    for row in seed_raw.itertuples():
        expected = confirmation.loc[row.track_id]
        for feature in FEATURES:
            if abs(float(getattr(row, feature)) - float(expected[feature])) > 1e-9:
                seed_check_ok = False
        if int(row.duration_ms) != int(expected["duration_ms"]):
            seed_check_ok = False
    if not seed_check_ok:
        raise SystemExit("Seed feature values do not match the confirmation file.")
    print("Seed features match results/checkpoint3_seed_confirmation.csv")

    # ----------------------------------------------------------- clean catalogue
    before = len(raw)
    clean = raw.dropna(subset=["track_name", "artists", "album_name"]).copy()
    log_step(
        row_steps,
        "drop missing metadata",
        before,
        len(clean),
        "one row has no title, artist, or album and cannot be identified",
    )

    before = len(clean)
    clean = clean.drop_duplicates("track_id", keep="first").copy()
    log_step(
        row_steps,
        "deduplicate by track_id",
        before,
        len(clean),
        "same recording repeated across genre rows",
    )

    # Explicit tracks are allowed in checkpoint 3, so no explicit filter is applied.
    explicit_true_in_clean = int((clean["explicit"] == True).sum())  # noqa: E712
    print(f"Explicit tracks kept (allowed): {explicit_true_in_clean:,} explicit == True")

    clean["primary_artist"] = primary_artist(clean["artists"])
    clean["pa_l"] = clean["primary_artist"].str.lower()
    clean["title_norm"] = normalized_title(clean["track_name"])
    clean["family_key"] = clean["title_norm"] + "|" + clean["pa_l"]

    seed_family_keys = set(
        clean.loc[clean["track_id"].isin(SEED_IDS), "family_key"].tolist()
    )
    print(f"Seed song families (normalized title + primary artist): {sorted(seed_family_keys)}")

    # -------------------------------------------------------- candidate filters
    pool = clean.copy()

    before = len(pool)
    pool = pool.loc[~pool["track_id"].isin(SEED_IDS)].copy()
    log_step(
        row_steps,
        "exclude three seed track_ids",
        before,
        len(pool),
        "fixed restriction: seed recordings are not recommendations",
    )

    before = len(pool)
    pool = pool.loc[~pool["pa_l"].isin(EXCLUDED_PRIMARY_ARTISTS)].copy()
    log_step(
        row_steps,
        "exclude seed primary artists",
        before,
        len(pool),
        "fixed restriction: Pink Floyd, The Rolling Stones, Led Zeppelin",
    )

    before = len(pool)
    pool = pool.loc[~pool["family_key"].isin(seed_family_keys)].copy()
    log_step(
        row_steps,
        "exclude all recordings in seed song families",
        before,
        len(pool),
        "fixed restriction: seed songs and alternate versions (e.g. Wild Horses version B)",
    )

    before = len(pool)
    pool = pool.loc[pool["tempo"] > 0].copy()
    log_step(
        row_steps,
        "drop tempo == 0",
        before,
        len(pool),
        "tempo 0 is treated as unknown, not a real 0 BPM value",
    )

    before = len(pool)
    pool = pool.loc[pool["duration_ms"] > 0].copy()
    log_step(
        row_steps,
        "drop duration_ms == 0",
        before,
        len(pool),
        "zero duration is unknown and cannot be a real recording length",
    )

    before = len(pool)
    pool = pool.loc[pool["track_genre"].isin(ROCK_GENRES)].copy()
    log_step(
        row_steps,
        "keep rock-family catalogue genres",
        before,
        len(pool),
        "intention-eligibility gate for 'Chill evening rock playlist'",
    )

    # --------------------------------------------- duplicate entries vs versions
    # Popularity: maximum observed value across duplicate genre rows, used only as
    # a deterministic tie-breaker and to choose among duplicate catalogue entries.
    popularity_max = raw.groupby("track_id")["popularity"].max()
    pool["popularity_max"] = pool["track_id"].map(popularity_max)

    dup_signature = pool["family_key"] + "|" + pool["duration_ms"].astype(str)
    for feature in AUDIO_FEATURES_FOR_DUPLICATES:
        dup_signature = dup_signature + "|" + pool[feature].astype(str)
    pool["dup_signature"] = dup_signature

    before = len(pool)
    pool = pool.sort_values(
        ["family_key", "popularity_max", "track_id"],
        ascending=[True, False, True],
    ).reset_index(drop=True)
    duplicate_mask = pool.duplicated(subset=["dup_signature"], keep="first")
    duplicate_rows = pool.loc[duplicate_mask].copy()
    kept_rows = pool.loc[~duplicate_mask].copy()

    if len(duplicate_rows):
        duplicate_log = duplicate_rows.merge(
            kept_rows[
                ["dup_signature", "track_id", "track_name", "primary_artist", "popularity_max"]
            ],
            on="dup_signature",
            how="left",
            suffixes=("_dropped", "_kept"),
        )
        duplicate_log = duplicate_log[
            [
                "family_key",
                "track_id_dropped",
                "track_id_kept",
                "track_name_dropped",
                "primary_artist_dropped",
                "duration_ms",
                "popularity_max_dropped",
                "popularity_max_kept",
            ]
        ].rename(
            columns={
                "track_name_dropped": "track_name",
                "primary_artist_dropped": "primary_artist",
            }
        )
    else:
        duplicate_log = pd.DataFrame(
            columns=[
                "family_key",
                "track_id_dropped",
                "track_id_kept",
                "track_name",
                "primary_artist",
                "duration_ms",
                "popularity_max_dropped",
                "popularity_max_kept",
            ]
        )

    pool = kept_rows.copy()
    duplicate_entries_removed = len(duplicate_rows)
    log_step(
        row_steps,
        "collapse duplicate entries",
        before,
        len(pool),
        "same song family with identical duration and all 12 audio features; keep one entry",
    )

    # -------------------------------------------------------------- ranking
    pool_mean = pool[FEATURES].mean()
    pool_std = pool[FEATURES].std(ddof=0)
    if (pool_std == 0).any():
        raise SystemExit("A ranking feature has zero variance in the eligible pool.")

    pool_z = (pool[FEATURES] - pool_mean) / pool_std
    seed_z = (seed_raw.set_index("track_id")[FEATURES] - pool_mean) / pool_std
    centroid_z = seed_z.mean()
    centroid_raw = seed_raw[FEATURES].mean()

    pool["distance"] = np.sqrt(((pool_z - centroid_z) ** 2).sum(axis=1))

    for feature in FEATURES:
        pool[f"z_{feature}"] = pool_z[feature]

    pool_sorted = pool.sort_values(
        ["distance", "popularity_max", "track_id"],
        ascending=[True, False, True],
    ).reset_index(drop=True)
    pool_sorted["candidate_rank"] = np.arange(1, len(pool_sorted) + 1)

    # Greedy selection in ranked order with diversity constraints.
    selected_positions: list[int] = []
    used_artists: set[str] = set()
    used_families: set[str] = set()
    for position, row in pool_sorted.iterrows():
        if row["pa_l"] in used_artists or row["family_key"] in used_families:
            continue
        selected_positions.append(position)
        used_artists.add(row["pa_l"])
        used_families.add(row["family_key"])
        if len(selected_positions) == N_RECOMMENDATIONS:
            break

    if len(selected_positions) != N_RECOMMENDATIONS:
        raise SystemExit("Could not select the requested number of distinct-artist tracks.")

    recs = pool_sorted.loc[selected_positions].copy().reset_index(drop=True)
    recs.insert(0, "rank", np.arange(1, len(recs) + 1))
    pool_sorted["selected"] = False
    pool_sorted.loc[selected_positions, "selected"] = True

    # ------------------------------------------------------------ outputs: csv
    feature_columns = ["rank", "track_id", "track_name", "artists", "album_name",
                       "primary_artist", "track_genre", "duration_ms", "explicit",
                       "popularity_max", "distance"] + FEATURES + [f"z_{f}" for f in FEATURES]
    recommendations = recs[feature_columns].copy()
    recommendations.to_csv(OUT / "recommendations.csv", index=False)

    duplicate_log.to_csv(OUT / "duplicate_entries_collapsed.csv", index=False)

    pd.DataFrame(row_steps).to_csv(OUT / "row_counts.csv", index=False)

    seed_centroid_table = pd.DataFrame(
        {
            "feature": FEATURES,
            "seed_centroid_raw": [float(centroid_raw[f]) for f in FEATURES],
            "seed_centroid_z": [float(centroid_z[f]) for f in FEATURES],
            "eligible_pool_mean": [float(pool_mean[f]) for f in FEATURES],
            "eligible_pool_std": [float(pool_std[f]) for f in FEATURES],
        }
    )
    seed_centroid_table.to_csv(OUT / "seed_centroid.csv", index=False)

    top50 = pool_sorted.head(50).copy()

    def selection_status(row: pd.Series) -> str:
        if row["selected"]:
            return "selected"
        if row["pa_l"] in used_artists:
            return "skipped: primary artist already selected"
        if row["family_key"] in used_families:
            return "skipped: song family already selected"
        return "not selected"

    top50["selection_status"] = top50.apply(selection_status, axis=1)
    top50_columns = ["candidate_rank", "track_id", "track_name", "artists", "album_name",
                     "primary_artist", "track_genre", "distance", "popularity_max",
                     "selected", "selection_status"] + FEATURES
    top50[top50_columns].to_csv(OUT / "candidate_ranking_top50.csv", index=False)

    derived_pool = pool_sorted[["track_id", "track_name", "primary_artist",
                                "track_genre", "popularity_max", "distance",
                                "selected"]].copy()
    derived_pool.to_csv(DERIVED / "checkpoint3_autonomous_eligible_pool.csv", index=False)

    # Measured explanation strings, comparing raw values with the raw centroid.
    def direction(value: float, center: float, tolerance: float) -> str:
        if value - center > tolerance:
            return "above"
        if center - value > tolerance:
            return "below"
        return "near"

    explanation_rows = []
    for row in recs.itertuples():
        parts = []
        for feature, tolerance in [
            ("energy", 0.05),
            ("acousticness", 0.05),
            ("valence", 0.05),
            ("instrumentalness", 0.05),
            ("danceability", 0.05),
            ("loudness", 1.0),
            ("tempo", 5.0),
        ]:
            value = float(getattr(row, feature))
            center = float(centroid_raw[feature])
            parts.append(
                f"{feature} {value:.3f} vs seed centroid {center:.3f} "
                f"({direction(value, center, tolerance)})"
            )
        explanation_rows.append(
            {
                "rank": int(row.rank),
                "track_id": row.track_id,
                "track_name": row.track_name,
                "primary_artist": row.primary_artist,
                "distance": float(row.distance),
                "measured_summary": "; ".join(parts),
            }
        )
    pd.DataFrame(explanation_rows).to_csv(OUT / "playlist_explanations.csv", index=False)

    # Empty ratings template. The agent never fills these cells.
    ratings = pd.DataFrame(
        {
            "track_order": np.arange(1, len(recs) + 1),
            "track_id": recs["track_id"].to_numpy(),
            "track_name": recs["track_name"].to_numpy(),
            "artists": recs["artists"].to_numpy(),
            "fit_1_5": [""] * len(recs),
            "keep_yes_no": [""] * len(recs),
            "comments": [""] * len(recs),
        }
    )
    ratings.to_csv(OUT / "ratings_template.csv", index=False)

    # ------------------------------------------------------------- checks.csv
    checks: list[dict] = []

    def add_check(check_id: str, check: str, expected, observed, passed: bool, detail: str) -> None:
        checks.append(
            {
                "check_id": check_id,
                "check": check,
                "expected": expected,
                "observed": observed,
                "passed": bool(passed),
                "detail": detail,
            }
        )

    raw_sha_end = sha256(RAW).upper()

    add_check("C01", "Raw SHA-256 matches fixed input", EXPECTED_SHA256, raw_sha_start,
              raw_sha_start == EXPECTED_SHA256, "Checked before any processing")
    add_check("C02", "Raw row count", 114000, raw_rows, raw_rows == 114000,
              "data/raw/spotify_tracks.csv")
    add_check("C03", "Raw column count", 21, raw_columns, raw_columns == 21,
              "20 data columns plus unnamed index")
    add_check("C04", "Exactly three seed records found", 3, int(seed_raw["track_id"].nunique()),
              seed_raw["track_id"].nunique() == 3, ", ".join(SEED_IDS))
    add_check("C05", "Seed features match confirmation file", "match", "match" if seed_check_ok else "mismatch",
              seed_check_ok, "Nine features plus duration compared")
    add_check("C06", "Clean catalogue size after dropping one missing-metadata row", 113999,
              len(raw.dropna(subset=["track_name", "artists", "album_name"])),
              len(raw.dropna(subset=["track_name", "artists", "album_name"])) == 113999,
              "114,000 -> 113,999")
    add_check("C07", "Deduplicated catalogue size", 89740, len(clean), len(clean) == 89740,
              "113,999 -> 89,740 unique track_ids")
    add_check("C08", "Explicit tracks allowed (no explicit filter)", "allowed", "allowed", True,
              f"{explicit_true_in_clean:,} explicit tracks retained in clean catalogue")

    in_raw = set(recs["track_id"]).issubset(set(raw["track_id"]))
    in_raw_count = int(recs["track_id"].isin(set(raw["track_id"])).sum())
    add_check("C09", "Every recommended track exists in raw dataset", 10, in_raw_count,
              in_raw, "Membership checked against raw track_id values")

    seed_in_recs = set(recs["track_id"]) & set(SEED_IDS)
    add_check("C10", "No seed track_id in recommendations", 0, len(seed_in_recs),
              len(seed_in_recs) == 0, ", ".join(sorted(seed_in_recs)) or "none")

    # All recordings in the three seed song families, across the raw file.
    raw_family = clean.assign(
        title_norm=normalized_title(clean["track_name"]),
        pa_l=primary_artist(clean["artists"]).str.lower(),
    )
    raw_family["family_key"] = raw_family["title_norm"] + "|" + raw_family["pa_l"]
    seed_family_ids = sorted(
        raw_family.loc[raw_family["family_key"].isin(seed_family_keys), "track_id"].unique()
    )
    alt_ids = [tid for tid in seed_family_ids if tid not in SEED_IDS]
    alt_in_recs = set(recs["track_id"]) & set(alt_ids)
    alt_in_pool = set(pool["track_id"]) & set(alt_ids)
    add_check("C11", "All alternate recordings of seed songs excluded", 0,
              len(alt_in_recs) + len(alt_in_pool),
              (len(alt_in_recs) == 0) and (len(alt_in_pool) == 0),
              f"Seed-family IDs found: {', '.join(seed_family_ids)}; "
              f"alternate IDs: {', '.join(alt_ids) if alt_ids else 'none'}")

    seed_artists_in_recs = sorted(set(recs["pa_l"]) & EXCLUDED_PRIMARY_ARTISTS)
    add_check("C12", "No excluded seed primary artist in recommendations", 0,
              len(seed_artists_in_recs), len(seed_artists_in_recs) == 0,
              ", ".join(seed_artists_in_recs) or "none")

    add_check("C13", "Playlist has exactly 10 tracks", 10, len(recs), len(recs) == 10,
              "Fixed task requirement")
    add_check("C14", "No duplicate track_id in playlist", 10, int(recs["track_id"].nunique()),
              recs["track_id"].nunique() == len(recs), "Track IDs are unique")
    add_check("C15", "No repeated primary artist in playlist (independent choice)", 10,
              int(recs["pa_l"].nunique()), recs["pa_l"].nunique() == len(recs),
              "Chosen for playlist diversity; not a fixed user restriction")
    add_check("C16", "No repeated song family in playlist (one version per family)", 10,
              int(recs["family_key"].nunique()), recs["family_key"].nunique() == len(recs),
              "Duplicate/version rule from data/README.md section 3.4")
    add_check("C17", "All nine ranking features present in playlist", 10,
              int(recs[FEATURES].notna().all(axis=1).sum()),
              bool(recs[FEATURES].notna().all().all()), ", ".join(FEATURES))
    add_check("C18", "All recommended tempo values are positive (not unknown zeros)", 10,
              int((recs["tempo"] > 0).sum()), bool((recs["tempo"] > 0).all()),
              "Tempo 0 treated as unknown and dropped before ranking")
    add_check("C19", "All recommended genres are in the rock-family set", 10,
              int(recs["track_genre"].isin(ROCK_GENRES).sum()),
              bool(recs["track_genre"].isin(ROCK_GENRES).all()),
              "Intention-eligibility gate for 'Chill evening rock playlist'")
    add_check("C20", "Seed song families absent from eligible pool", 0,
              int(pool["family_key"].isin(seed_family_keys).sum()),
              not bool(pool["family_key"].isin(seed_family_keys).any()),
              "Family = normalized title + primary artist")
    add_check("C21", "Explicit tracks allowed; playlist explicit count is informational",
              "allowed", int((recs["explicit"] == True).sum()),  # noqa: E712
              True, "No explicit filter applied at any stage")
    add_check("C22", "Raw SHA-256 unchanged after run", raw_sha_start, raw_sha_end,
              raw_sha_start == raw_sha_end, "Recomputed after all output writing")
    duplicate_signatures_remaining = int(pool.duplicated(subset=["dup_signature"]).sum())
    add_check("C23", "Duplicate entries collapsed to one per signature", 0,
              duplicate_signatures_remaining, duplicate_signatures_remaining == 0,
              "Same family + identical duration + all 12 audio features collapsed before ranking")
    add_check("C24", "Duplicate-entry collapse recorded", duplicate_entries_removed,
              len(duplicate_log), len(duplicate_log) == duplicate_entries_removed,
              "results/autonomous/duplicate_entries_collapsed.csv")

    checks_df = pd.DataFrame(checks)
    checks_df.to_csv(OUT / "checks.csv", index=False)

    # ------------------------------------------------------- summary metrics
    summary = {
        "raw_rows": raw_rows,
        "raw_columns": raw_columns,
        "raw_sha256": raw_sha_start,
        "seeds": len(SEED_IDS),
        "clean_tracks": len(clean),
        "explicit_true_in_clean": explicit_true_in_clean,
        "candidate_pool_after_exclusions_and_gates": len(pool),
        "duplicate_entries_collapsed": duplicate_entries_removed,
        "rock_genres_used": len(ROCK_GENRES),
        "playlist_size": len(recs),
        "playlist_explicit_true": int((recs["explicit"] == True).sum()),  # noqa: E712
        "playlist_distinct_primary_artists": int(recs["pa_l"].nunique()),
        "playlist_distinct_genres": int(recs["track_genre"].nunique()),
        "playlist_mean_energy": float(recs["energy"].mean()),
        "playlist_mean_acousticness": float(recs["acousticness"].mean()),
        "playlist_mean_valence": float(recs["valence"].mean()),
        "playlist_mean_tempo": float(recs["tempo"].mean()),
        "mean_distance": float(recs["distance"].mean()),
        "max_distance": float(recs["distance"].max()),
        "checks_total": len(checks_df),
        "checks_passed": int(checks_df["passed"].sum()),
    }
    pd.DataFrame([{"metric": k, "value": v} for k, v in summary.items()]).to_csv(
        OUT / "summary_metrics.csv", index=False
    )

    # Preserve the actual script used, as required by the output spec.
    shutil.copy2(Path(__file__).resolve(), CODE_OUT / "02_build_playlist.py")

    print("\nRecommendations:")
    print(
        recs[["rank", "track_id", "track_name", "primary_artist", "track_genre", "distance"]]
        .to_string(index=False)
    )
    print(f"\nChecks: {int(checks_df['passed'].sum())}/{len(checks_df)} passed")
    print(f"Eligible pool: {len(pool):,} tracks")
    print("Saved outputs under results/autonomous/ and data/derived/")


if __name__ == "__main__":
    main()
