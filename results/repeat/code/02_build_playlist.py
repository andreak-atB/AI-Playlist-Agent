"""Build a 10-track chill-evening-rock playlist from three confirmed seed recordings.

Run from the project root:
    uv run python src/02_build_playlist.py

Inputs (read-only):
    data/raw/spotify_tracks.csv
    results/checkpoint3_seed_confirmation.csv

Outputs (all inside results/autonomous/):
    playlist.csv                 final 10 tracks with the raw features and scaled values used
    playlist.md                  human-readable playlist
    candidate_pool_summary.csv   row counts at every cleaning and filtering step
    excluded_tracks.csv          seed / alternate-version exclusions with reasons
    selection_scores.csv         top 60 ranked candidates and their scores
    run_config.json              every weight, threshold, genre set and seed used
    ratings_template.csv         blank rating sheet (never populated by this project)

All analytical choices are independent: no user checkpoint or approval is requested.
See results/autonomous/decision_log.md for the reasons behind every choice.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
SEED_CSV = ROOT / "results" / "checkpoint3_seed_confirmation.csv"
OUT = ROOT / "results" / "autonomous"
OUT.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------------------
# Fixed configuration (every value is repeated in run_config.json for auditability)
# --------------------------------------------------------------------------------------

# Raw audio features used for similarity. key/mode/time_signature are categorical or
# ambiguous, duration is not a mood, popularity is a platform score: all are excluded.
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

# Weights for the "chill evening" intention. Energy/loudness/tempo/acousticness carry the
# mood; vocal and live character are down-weighted because the features are noisy.
WEIGHTS = {
    "danceability": 0.6,
    "energy": 1.6,
    "loudness": 1.2,
    "speechiness": 0.4,
    "acousticness": 1.0,
    "instrumentalness": 0.3,
    "liveness": 0.4,
    "valence": 0.7,
    "tempo": 1.0,
}

BANNED_ARTISTS = {"pink floyd", "the rolling stones", "led zeppelin"}

# Candidate genres. A track is eligible when it has at least one core genre, or at least
# two adjacent genres (the dataset labels one track under up to nine genres).
CORE_GENRES = {
    "rock",
    "alt-rock",
    "hard-rock",
    "psych-rock",
    "punk-rock",
    "rockabilly",
    "grunge",
    "british",
    "indie",
    "alternative",
}
ADJACENT_GENRES = {"rock-n-roll", "blues", "folk", "guitar"}

# Chill guardrails derived from the seed envelope; see decision_log.md.
ENERGY_MAX = 0.60
LOUDNESS_MAX_DB = -4.5
SPEECHINESS_MAX = 0.20
TEMPO_MIN = 70.0
TEMPO_MAX = 155.0
DURATION_MIN_MS = 120_000
DURATION_MAX_MS = 600_000

HOLIDAY_PATTERN = re.compile(
    r"christmas|xmas|santa|noel|jingle|snow|winter wonderland|new year", re.IGNORECASE
)

# Version-marker words used to build a version-free "song" key.
VERSION_PATTERN = re.compile(
    r"(remaster|remastered|\d{4}\s+mix|mix|version|live|mono|stereo|edit|demo|acoustic|deluxe|bonus)",
    re.IGNORECASE,
)

MMR_LAMBDA = 0.25
PLAYLIST_SIZE = 10


def primary_artist(value: str) -> str:
    """First credit in the semicolon-separated artists field, lower-cased."""
    if not isinstance(value, str):
        return ""
    return value.split(";")[0].strip().lower()


def base_title(value: str) -> str:
    """Lower-case title with version markers removed, used only for version matching."""
    text = "" if not isinstance(value, str) else value.lower()
    # Drop parenthetical/bracketed segments only when they are version descriptors.
    text = re.sub(
        r"[\(\[]([^\)\]]*)[\)\]]",
        lambda m: "" if VERSION_PATTERN.search(m.group(1)) else m.group(0),
        text,
    )
    # Drop a trailing " - <version descriptor>" only when it is a version descriptor.
    text = re.sub(
        r"\s+-\s+(.*)$",
        lambda m: "" if VERSION_PATTERN.search(m.group(1)) else m.group(0),
        text,
    )
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def work_key(base: str, artist: str) -> str:
    """Song identity used for duplicate-version handling: base title + primary artist."""
    return f"{base}|{artist}"


def main() -> None:
    raw = pd.read_csv(RAW)
    seeds = pd.read_csv(SEED_CSV)

    steps: list[dict[str, object]] = []

    def log_step(step: str, rows: int, removed: int, reason: str) -> None:
        steps.append({"step": step, "rows": rows, "removed": removed, "reason": reason})

    log_step("raw rows read", len(raw), 0, "data/raw/spotify_tracks.csv")

    seed_ids = seeds["track_id"].tolist()
    if len(seeds) != 3 or len(set(seed_ids)) != 3:
        raise SystemExit("Expected exactly three distinct confirmed seeds.")
    missing_seeds = [sid for sid in seed_ids if sid not in set(raw["track_id"])]
    if missing_seeds:
        raise SystemExit(f"Seed IDs missing from raw data: {missing_seeds}")

    # Per-track genre sets from all raw rows, so a multi-genre track is judged fairly.
    genres_by_track = raw.groupby("track_id")["track_genre"].apply(lambda s: set(s))

    frame = raw.copy()
    frame["primary_artist"] = frame["artists"].map(primary_artist)
    frame["base_title"] = frame["track_name"].map(base_title)
    frame["work_key"] = [
        work_key(b, a) for b, a in zip(frame["base_title"], frame["primary_artist"])
    ]

    seed_bases = {
        row.track_id: (row.track_name, base_title(row.track_name), primary_artist(row.artists))
        for row in seeds.itertuples()
    }

    # --- cleaning ---------------------------------------------------------------------
    without_missing = frame.dropna(subset=["track_name", "artists", "album_name"])
    log_step(
        "drop rows with missing title/artist/album",
        len(without_missing),
        len(frame) - len(without_missing),
        "single incomplete metadata row (dataset README section 3.5)",
    )

    deduped = without_missing.drop_duplicates("track_id", keep="first")
    log_step(
        "one row per track_id (keep first)",
        len(deduped),
        len(without_missing) - len(deduped),
        "genre-row duplication; track_id is the recording identifier",
    )

    known = deduped[
        (deduped["duration_ms"] > 0)
        & (deduped["tempo"] > 0)
        & (~deduped["time_signature"].isin([0, 1]))
    ].copy()
    log_step(
        "drop unknown metadata/audio values",
        len(known),
        len(deduped) - len(known),
        "duration_ms==0, tempo==0 or time_signature in {0,1} are unknown, not imputed",
    )

    # --- restrictions -----------------------------------------------------------------
    seed_base_set = {base for _, base, _ in seed_bases.values()}

    # Record every raw recording of a seed song before it is removed, so the audit shows
    # both removal mechanisms (the artist rule covers the three seeds themselves).
    seed_family = known[known["base_title"].isin(seed_base_set)].copy()
    reasons = []
    for row in seed_family.itertuples():
        is_seed = row.track_id in seed_bases
        banned_artist = row.primary_artist in BANNED_ARTISTS
        reasons.append(
            {
                "track_id": row.track_id,
                "track_name": row.track_name,
                "artists": row.artists,
                "album_name": row.album_name,
                "base_title": row.base_title,
                "reason": "seed track" if is_seed else "alternate recording/version of a seed song",
                "removed_by": (
                    "artist restriction (banned seed artist)" if banned_artist
                    else "seed/version rule"
                ),
            }
        )
    pd.DataFrame(reasons).to_csv(OUT / "excluded_tracks.csv", index=False)

    not_banned = known[~known["primary_artist"].isin(BANNED_ARTISTS)].copy()
    log_step(
        "exclude primary artists Pink Floyd / The Rolling Stones / Led Zeppelin",
        len(not_banned),
        len(known) - len(not_banned),
        "fixed task restriction on primary artist",
    )

    is_seed_or_version = not_banned["base_title"].isin(seed_base_set)
    no_seed_versions = not_banned[~is_seed_or_version].copy()
    log_step(
        "exclude seed tracks and every alternate version of those songs",
        len(no_seed_versions),
        len(not_banned) - len(no_seed_versions),
        "version-free title match (remaster/mix/live suffixes removed), any artist",
    )

    # --- eligibility: rock family, chill guardrails, non-seasonal -----------------------
    frame_genres = no_seed_versions["track_id"].map(genres_by_track)
    core_hit = frame_genres.map(lambda g: bool(g & CORE_GENRES))
    adjacent_hits = frame_genres.map(lambda g: len(g & ADJACENT_GENRES))
    rock_eligible = no_seed_versions[core_hit | (adjacent_hits >= 2)].copy()
    log_step(
        "keep rock / rock-adjacent catalogue genres",
        len(rock_eligible),
        len(no_seed_versions) - len(rock_eligible),
        "core rock genre, or at least two adjacent genres (blues/folk/guitar/rock-n-roll)",
    )

    chill = rock_eligible[
        (rock_eligible["energy"] <= ENERGY_MAX)
        & (rock_eligible["loudness"] <= LOUDNESS_MAX_DB)
        & (rock_eligible["speechiness"] <= SPEECHINESS_MAX)
        & (rock_eligible["tempo"].between(TEMPO_MIN, TEMPO_MAX))
        & (rock_eligible["duration_ms"].between(DURATION_MIN_MS, DURATION_MAX_MS))
    ].copy()
    log_step(
        "apply chill-evening guardrails",
        len(chill),
        len(rock_eligible) - len(chill),
        f"energy<={ENERGY_MAX}, loudness<={LOUDNESS_MAX_DB} dB, speechiness<={SPEECHINESS_MAX}, "
        f"tempo {TEMPO_MIN}-{TEMPO_MAX}, duration {DURATION_MIN_MS}-{DURATION_MAX_MS} ms",
    )

    non_holiday = chill[~chill["track_name"].str.contains(HOLIDAY_PATTERN, na=False)].copy()
    log_step(
        "remove seasonal/holiday titles",
        len(non_holiday),
        len(chill) - len(non_holiday),
        "keep the playlist non-seasonal for a generic chill evening",
    )

    pool = non_holiday
    if len(pool) < PLAYLIST_SIZE:
        raise SystemExit("Eligible pool is smaller than the playlist size.")

    # --- scaling and distance ----------------------------------------------------------
    scale_mean = pool[FEATURES].mean()
    scale_sd = pool[FEATURES].std(ddof=0).replace(0, np.nan)
    if scale_sd.isna().any():
        raise SystemExit(f"Zero-variance feature(s): {scale_sd[scale_sd.isna()].index.tolist()}")

    weights = pd.Series(WEIGHTS)[FEATURES]
    z = (pool[FEATURES] - scale_mean) / scale_sd
    z_seeds = (seeds[FEATURES] - scale_mean) / scale_sd
    centroid = z_seeds.mean()

    distance = np.sqrt((((z - centroid) ** 2) * weights).sum(axis=1) / weights.sum())

    scored = pool.assign(
        all_genres=pool["track_id"].map(lambda t: ";".join(sorted(genres_by_track[t]))),
        seed_distance=distance.values,
    ).sort_values("seed_distance", kind="mergesort")

    # One entry per song (version-free title + primary artist): keep the closest version.
    unique_songs = scored.drop_duplicates("work_key", keep="first").copy()
    log_step(
        "keep one version per song for selection",
        len(unique_songs),
        len(scored) - len(unique_songs),
        "avoid two versions of the same song in one playlist; closest version retained",
    )

    z_unique = (unique_songs[FEATURES] - scale_mean) / scale_sd
    max_distance = float(unique_songs["seed_distance"].max())
    relevance = 1.0 - unique_songs["seed_distance"] / max_distance

    # Pairwise weighted distance in the same standardized space, normalized to [0, 1].
    values = z_unique.to_numpy()
    diffs = values[:, None, :] - values[None, :, :]
    pairwise = np.sqrt(((diffs**2) * weights.to_numpy()).sum(axis=2)) / np.sqrt(weights.sum())
    pairwise = pairwise / pairwise.max() if pairwise.max() > 0 else pairwise

    # --- MMR selection with one track per primary artist -------------------------------
    n = len(unique_songs)
    chosen: list[int] = []
    artists_used: set[str] = set()
    selection_order: list[int] = []
    for _ in range(PLAYLIST_SIZE):
        best_value = -np.inf
        best_index = None
        for index in range(n):
            if index in chosen:
                continue
            artist = unique_songs["primary_artist"].iat[index]
            if artist in artists_used:
                continue
            similarity = max((1.0 - pairwise[index, other]) for other in chosen) if chosen else 0.0
            value = float(relevance.iat[index]) - MMR_LAMBDA * similarity
            if value > best_value:
                best_value = value
                best_index = index
        if best_index is None:
            raise SystemExit("Could not fill the playlist under the artist-diversity rule.")
        chosen.append(best_index)
        selection_order.append(best_index)
        artists_used.add(unique_songs["primary_artist"].iat[best_index])

    selected = unique_songs.iloc[chosen].copy()
    selected["selection_order"] = np.arange(1, len(selected) + 1)
    selected["relevance"] = [float(relevance.iat[i]) for i in chosen]
    # Playlist position follows relevance (closest first); selection_order keeps MMR order.
    selected = selected.sort_values(["seed_distance", "popularity"], ascending=[True, False])

    # --- output ------------------------------------------------------------------------
    selected = selected.reset_index(drop=True)
    selected["position"] = np.arange(1, len(selected) + 1)

    selected_z = ((selected[FEATURES] - scale_mean) / scale_sd).add_suffix("_z")
    output = pd.concat(
        [
            selected[
                [
                    "position",
                    "selection_order",
                    "track_id",
                    "track_name",
                    "artists",
                    "album_name",
                    "track_genre",
                    "all_genres",
                    "duration_ms",
                    "explicit",
                    "popularity",
                    *FEATURES,
                ]
            ].reset_index(drop=True),
            selected_z.reset_index(drop=True),
            selected[["seed_distance", "relevance"]].reset_index(drop=True),
        ],
        axis=1,
    )

    output.to_csv(OUT / "playlist.csv", index=False)

    # Human-readable playlist.
    lines = [
        "# Chill evening rock — 10-track playlist",
        "",
        "Built by `src/02_build_playlist.py` from the three confirmed seeds "
        "(Breathe (In the Air), Wild Horses - 2009 Mix, Since I've Been Loving You - Remaster).",
        "",
        "| # | Track | Artist | Album | Genre(s) | Distance |",
        "|---:|---|---|---|---|---:|",
    ]
    for row in output.itertuples():
        lines.append(
            f"| {row.position} | {row.track_name} | {row.artists} | {row.album_name} | "
            f"{row.all_genres.replace(';', ', ')} | {row.seed_distance:.3f} |"
        )
    lines += [
        "",
        "Distance is the weighted standardized Euclidean distance from the seed centroid "
        "(lower = closer). Order is by distance. Ratings are deliberately left blank in "
        "`ratings_template.csv`.",
    ]
    (OUT / "playlist.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Candidate-pool audit table.
    pd.DataFrame(steps).to_csv(OUT / "candidate_pool_summary.csv", index=False)

    # Top-60 candidate audit table.
    audit = unique_songs.head(60)[
        [
            "track_id",
            "track_name",
            "artists",
            "all_genres",
            "duration_ms",
            "explicit",
            "popularity",
            *FEATURES,
            "seed_distance",
        ]
    ].copy()
    audit["relevance"] = 1.0 - audit["seed_distance"] / max_distance
    audit.to_csv(OUT / "selection_scores.csv", index=False)

    # Blank ratings template: rating and notes cells stay empty.
    ratings = output[["position", "track_id", "track_name", "artists"]].copy()
    ratings["rating"] = ""
    ratings["notes"] = ""
    ratings.to_csv(OUT / "ratings_template.csv", index=False)

    config = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed_track_ids": seed_ids,
        "seed_features_used": {sid: {f: float(v) for f, v in row.items()} for sid, row in
                               zip(seed_ids, seeds[FEATURES].to_dict("records"))},
        "features": FEATURES,
        "weights": WEIGHTS,
        "scaling": "z-score with population standard deviation within the eligible pool",
        "distance": "weighted Euclidean to the mean z-score of the three seeds",
        "mmr_lambda": MMR_LAMBDA,
        "playlist_size": PLAYLIST_SIZE,
        "one_track_per_primary_artist": True,
        "one_version_per_song": True,
        "banned_primary_artists": sorted(BANNED_ARTISTS),
        "core_genres": sorted(CORE_GENRES),
        "adjacent_genres": sorted(ADJACENT_GENRES),
        "guardrails": {
            "energy_max": ENERGY_MAX,
            "loudness_max_db": LOUDNESS_MAX_DB,
            "speechiness_max": SPEECHINESS_MAX,
            "tempo_min": TEMPO_MIN,
            "tempo_max": TEMPO_MAX,
            "duration_min_ms": DURATION_MIN_MS,
            "duration_max_ms": DURATION_MAX_MS,
            "holiday_titles_excluded": True,
        },
        "explicit_policy": "explicit tracks are allowed; no explicit filter applied",
        "pool_rows": len(pool),
        "unique_song_rows": len(unique_songs),
    }
    (OUT / "run_config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    print("Candidate pool by step:")
    print(pd.DataFrame(steps).to_string(index=False))
    print("\nSelected playlist:")
    print(
        output[
            ["position", "track_id", "track_name", "artists", "seed_distance"]
        ].to_string(index=False)
    )
    print(f"\nWrote outputs to {OUT}")


if __name__ == "__main__":
    main()
