"""Build the checkpoint 3 supervised candidate pool.

Run from the project root:
    uv run python src/02_build_candidate_pool.py

Reads data/raw/spotify_tracks.csv read-only. Writes derived data to
data/derived/checkpoint3_workflow/ and run outputs to results/workflow/.
No ranking and no playlist selection happens here.

Approved method (see results/workflow/decision_log.md):
- one row per track_id, genre rows merged into a label list, popularity = max
- keep 45 s to 10 min inclusive
- keep tracks with any label in the core-rock set
- keep tempo == 0 tracks (flagged); tempo is down-weighted later, not dropped
- exclude seed artists and seed song families
- flag other same-title matches against seed titles, excluded by default
- collapse identical duplicate entries to the smallest track_id
"""

import hashlib
import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
DERIVED = ROOT / "data" / "derived" / "checkpoint3_workflow"
OUT = ROOT / "results" / "workflow"

EXPECTED_SHA256 = "B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD"

AUDIO_FEATURES = [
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

SEED_TRACK_IDS = {
    "2ctvdKmETyOzPb2GiJJT53": "Breathe (In the Air)",
    "52dm9op3rbfAkc1LGXgipW": "Wild Horses - 2009 Mix",
    "1SDiiE3v2z89VxC3aVRKHQ": "Since I've Been Loving You - Remaster",
}

SEED_ARTISTS = {"pink floyd", "the rolling stones", "led zeppelin"}

SEED_TITLES = {
    "breathe in the air",
    "wild horses",
    "since ive been loving you",
}

CORE_ROCK_GENRES = {
    "rock",
    "alt-rock",
    "hard-rock",
    "psych-rock",
    "punk-rock",
    "punk",
    "rock-n-roll",
    "rockabilly",
    "grunge",
}

MIN_DURATION_MS = 45_000
MAX_DURATION_MS = 600_000

VERSION_DESCRIPTOR = (
    r"(?:remaster(?:ed)?|live|mix|remix|version|edit|radio\s+edit|mono|stereo|"
    r"acoustic|demo|deluxe|anniversary|take|sessions?|instrumental|karaoke|"
    r"explicit|clean|bonus\s+track)"
)
VERSION_SUFFIX = re.compile(rf"(?:\s+(?:19|20)\d{{2}})?\s+{VERSION_DESCRIPTOR}$")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def normalize_title(title: object) -> str:
    """Lowercase, strip punctuation, and remove trailing version descriptors.

    Keeps letters and digits from any script, so non-Latin titles are not
    reduced to an empty key.
    """
    text = unicodedata.normalize("NFKC", str(title)).lower()
    text = text.replace("&", " and ").replace("\u2019", "").replace("'", "")
    text = "".join(character if character.isalnum() else " " for character in text)
    text = re.sub(r"\s+", " ", text).strip()
    while True:
        stripped = VERSION_SUFFIX.sub("", text).strip()
        if stripped == text or not stripped:
            return text or "untitled"
        text = stripped


def primary_artist(artists: object) -> str:
    return str(artists).split(";")[0].strip()


class CountLog:
    """Record every row-count change with a reason."""

    def __init__(self) -> None:
        self.rows: list[dict[str, object]] = []

    def record(self, step: str, before: int, after: int, reason: str) -> None:
        self.rows.append(
            {
                "step": step,
                "rows_before": before,
                "rows_after": after,
                "rows_removed": before - after,
                "reason": reason,
            }
        )
        print(f"{step}: {before:,} -> {after:,} (removed {before - after:,}) — {reason}")

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)


def main() -> None:
    DERIVED.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    start_hash = sha256_of(RAW)
    print(f"Raw file: {RAW}")
    print(f"SHA-256 at start: {start_hash}")
    if start_hash != EXPECTED_SHA256:
        raise SystemExit("Raw file hash does not match the expected SHA-256. Stopping.")

    counts = CountLog()
    frame = pd.read_csv(RAW)
    index_column = "Unnamed: 0" if "Unnamed: 0" in frame.columns else None
    if index_column is None:
        raise SystemExit("Expected the unnamed index column; check the raw file layout.")
    frame = frame.sort_values(index_column, kind="stable")

    # 1. Missing metadata row.
    before = len(frame)
    frame = frame.dropna(subset=["track_name", "artists", "album_name"])
    counts.record("drop missing title/artist/album", before, len(frame), "row with no usable metadata")

    # 2. One row per track_id.
    before = len(frame)
    grouped = frame.groupby("track_id", sort=False)
    genre_lists = grouped["track_genre"].agg(lambda values: list(dict.fromkeys(values)))
    popularity_max = grouped["popularity"].max().rename("popularity_used")
    popularity_conflicts = (grouped["popularity"].nunique() > 1).rename("popularity_conflict")
    raw_row_count = grouped.size().rename("raw_row_count")
    tracks = grouped.first().drop(columns=["track_genre", "popularity"])
    tracks = tracks.join(genre_lists).join(popularity_max).join(popularity_conflicts).join(raw_row_count)
    tracks = tracks.reset_index()
    counts.record(
        "one row per track_id",
        before,
        len(tracks),
        "genre rows merged into a label list; popularity = max across rows",
    )

    # Derived identifiers.
    tracks["primary_artist"] = tracks["artists"].map(primary_artist)
    tracks["primary_artist_lower"] = tracks["primary_artist"].str.lower()
    tracks["norm_title"] = tracks["track_name"].map(normalize_title)
    tracks["song_family"] = tracks["norm_title"] + " | " + tracks["primary_artist_lower"]
    tracks["genre_labels"] = tracks["track_genre"].map(lambda labels: "|".join(labels))
    tracks["n_genre_labels"] = tracks["track_genre"].map(len)
    tracks["tempo_unknown"] = tracks["tempo"].eq(0)
    tracks["seed_track"] = tracks["track_id"].isin(SEED_TRACK_IDS)

    # 3. Duration window.
    before = len(tracks)
    tracks = tracks[tracks["duration_ms"].between(MIN_DURATION_MS, MAX_DURATION_MS, inclusive="both")]
    counts.record(
        "duration 45 s to 10 min",
        before,
        len(tracks),
        f"keep {MIN_DURATION_MS:,}-{MAX_DURATION_MS:,} ms inclusive",
    )

    # 4. Core-rock label filter (any label counts).
    before = len(tracks)
    tracks = tracks[tracks["track_genre"].map(lambda labels: bool(set(labels) & CORE_ROCK_GENRES))]
    counts.record(
        "core-rock label filter",
        before,
        len(tracks),
        "keep tracks with at least one label in the 9-label core-rock set",
    )

    # 5. Seed artists.
    before = len(tracks)
    tracks = tracks[~tracks["primary_artist_lower"].isin(SEED_ARTISTS)]
    counts.record(
        "exclude seed primary artists",
        before,
        len(tracks),
        "Pink Floyd, The Rolling Stones, Led Zeppelin",
    )

    # 6. Seed song families (all versions).
    seed_families = {
        f"{normalize_title(title)} | {artist}"
        for title, artist in [
            ("Breathe (In the Air)", "pink floyd"),
            ("Wild Horses - 2009 Mix", "the rolling stones"),
            ("Since I've Been Loving You - Remaster", "led zeppelin"),
        ]
    }
    before = len(tracks)
    tracks = tracks[~tracks["song_family"].isin(seed_families)]
    counts.record(
        "exclude seed song families",
        before,
        len(tracks),
        "same normalized title + primary artist as a seed, all versions",
    )

    # 7. Other same-title matches (possible covers): flag, exclude by default.
    review = tracks[tracks["norm_title"].isin(SEED_TITLES)].copy()
    before = len(tracks)
    tracks = tracks[~tracks["norm_title"].isin(SEED_TITLES)]
    counts.record(
        "exclude flagged seed-title matches",
        before,
        len(tracks),
        "same title as a seed under another artist; excluded by default pending review",
    )

    # 8. Collapse identical duplicate entries.
    signature_columns = ["norm_title", "primary_artist_lower", "duration_ms", *AUDIO_FEATURES]
    before = len(tracks)
    duplicate_groups = []
    keep_ids = []
    for signature, group in tracks.groupby(signature_columns, sort=False):
        ordered = group.sort_values("track_id")
        keep_ids.append(ordered.iloc[0]["track_id"])
        if len(ordered) > 1:
            duplicate_groups.append(
                {
                    "norm_title": signature[0],
                    "primary_artist_lower": signature[1],
                    "duration_ms": signature[2],
                    "kept_track_id": ordered.iloc[0]["track_id"],
                    "collapsed_track_ids": "|".join(ordered["track_id"].iloc[1:]),
                    "n_ids": len(ordered),
                }
            )
    tracks = tracks[tracks["track_id"].isin(keep_ids)].copy()
    counts.record(
        "collapse identical duplicate entries",
        before,
        len(tracks),
        "same title + primary artist + duration + all nine features; kept smallest track_id",
    )

    # Review file for possible covers.
    if not review.empty:
        review = review.assign(
            matched_seed_title=review["norm_title"],
            excluded_by_default=True,
        )
        review_columns = [
            "track_id",
            "track_name",
            "artists",
            "primary_artist",
            "album_name",
            "duration_ms",
            "popularity_used",
            "explicit",
            "genre_labels",
            "matched_seed_title",
            "excluded_by_default",
            *AUDIO_FEATURES,
        ]
        review[review_columns].sort_values(["matched_seed_title", "primary_artist"]).to_csv(
            OUT / "seed_title_match_review.csv", index=False, encoding="utf-8"
        )
        print(f"Flagged same-title matches: {len(review)} (written to seed_title_match_review.csv)")
    else:
        pd.DataFrame(columns=["track_id", "track_name", "matched_seed_title"]).to_csv(
            OUT / "seed_title_match_review.csv", index=False, encoding="utf-8"
        )
        print("Flagged same-title matches: 0")

    # Duplicate-entry log.
    duplicate_frame = pd.DataFrame(duplicate_groups)
    duplicate_frame.to_csv(DERIVED / "pool_duplicate_entries.csv", index=False, encoding="utf-8")
    print(f"Collapsed duplicate-entry groups: {len(duplicate_frame)}")

    # Save the pool.
    pool_columns = [
        "track_id",
        "track_name",
        "artists",
        "primary_artist",
        "album_name",
        "genre_labels",
        "n_genre_labels",
        "explicit",
        "duration_ms",
        "popularity_used",
        "popularity_conflict",
        "raw_row_count",
        "tempo_unknown",
        "norm_title",
        "song_family",
        *AUDIO_FEATURES,
        "key",
        "mode",
        "time_signature",
    ]
    pool = tracks[pool_columns].sort_values("track_id").reset_index(drop=True)
    pool.to_csv(DERIVED / "candidate_pool.csv", index=False, encoding="utf-8")

    # Genre mix (a track counts under every label it carries).
    genre_mix = (
        tracks["track_genre"]
        .explode()
        .value_counts()
        .rename_axis("genre")
        .reset_index(name="track_count")
    )
    genre_mix["share_of_pool"] = (genre_mix["track_count"] / len(pool)).round(4)
    genre_mix.to_csv(OUT / "pool_genre_mix.csv", index=False, encoding="utf-8")

    # Feature scaling for the ranking step (tempo over known tempo only).
    scaling_rows = []
    for feature in AUDIO_FEATURES:
        values = pool.loc[pool["tempo"] > 0, feature] if feature == "tempo" else pool[feature]
        scaling_rows.append(
            {
                "feature": feature,
                "n_used": int(values.notna().sum()),
                "mean": round(float(values.mean()), 6),
                "sd": round(float(values.std(ddof=1)), 6),
                "min": float(values.min()),
                "max": float(values.max()),
            }
        )
    pd.DataFrame(scaling_rows).to_csv(OUT / "feature_scaling.csv", index=False, encoding="utf-8")

    # Counts.
    counts.frame().to_csv(OUT / "candidate_pool_counts.csv", index=False, encoding="utf-8")

    end_hash = sha256_of(RAW)
    print(f"SHA-256 at end: {end_hash}")
    if end_hash != start_hash:
        raise SystemExit("Raw file changed during the run. Stopping.")

    print(f"Final pool: {len(pool):,} tracks")
    print(f"Tracks with unknown tempo: {int(pool['tempo_unknown'].sum()):,}")
    print(f"Distinct song families: {pool['song_family'].nunique():,}")
    print(f"Distinct primary artists: {pool['primary_artist'].nunique():,}")
    print("Top labels in pool:")
    print(genre_mix.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
