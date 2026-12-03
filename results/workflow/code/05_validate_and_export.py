"""Validate the final playlist against the raw CSV and export checks.

Run from the project root:
    uv run python src/05_validate_and_export.py

Independent verification: every recommended track_id, title, artist, album,
duration, explicit flag, audio-feature value and popularity value is checked
against data/raw/spotify_tracks.csv, not only against exported tables.

Writes:
- results/workflow/checks.csv
- results/workflow/explanation_claims.csv
- results/workflow/ratings_template.csv
"""

import hashlib
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "spotify_tracks.csv"
OUT = ROOT / "results" / "workflow"
DERIVED = ROOT / "data" / "derived" / "checkpoint3_workflow"

EXPECTED_SHA256 = "B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD"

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

SEED_IDS = {
    "2ctvdKmETyOzPb2GiJJT53": "Breathe (In the Air)",
    "52dm9op3rbfAkc1LGXgipW": "Wild Horses - 2009 Mix",
    "1SDiiE3v2z89VxC3aVRKHQ": "Since I've Been Loving You - Remaster",
}
ALTERNATE_SEED_VERSION = "4M4Q3JLsUbyTkd5WHty1WB"
FLAGGED_COVER = "72DXNPuEoZ8DSypI8lUnKT"

SEED_ARTISTS = {"pink floyd", "the rolling stones", "led zeppelin"}
SEED_TITLES = {"breathe in the air", "wild horses", "since ive been loving you"}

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


def mmss(milliseconds: int) -> str:
    seconds = round(milliseconds / 1000)
    return f"{seconds // 60}:{seconds % 60:02d}"


class Checks:
    def __init__(self) -> None:
        self.rows: list[dict[str, object]] = []

    def add(self, category: str, check: str, expected: object, observed: object, passed: bool, evidence: str) -> None:
        self.rows.append(
            {
                "category": category,
                "check": check,
                "expected": expected,
                "observed": observed,
                "pass": "PASS" if passed else "FAIL",
                "evidence_file": evidence,
            }
        )

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)


def parse_explanations(path: Path) -> list[dict[str, object]]:
    blocks = []
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        header = re.match(r"^## (\d+)\. (.+) \u2014 (.+)$", line)
        if header:
            current = {"rank": int(header.group(1)), "title": header.group(2), "artist": header.group(3), "lines": []}
            blocks.append(current)
        elif current is not None and line.strip():
            current["lines"].append(line.strip())
    return blocks


def main() -> None:
    checks = Checks()
    claims: list[dict[str, object]] = []

    raw_hash = sha256_of(RAW)
    checks.add("integrity", "raw file SHA-256", EXPECTED_SHA256, raw_hash, raw_hash == EXPECTED_SHA256, "data/raw/spotify_tracks.csv")

    raw = pd.read_csv(RAW)
    recommendations = pd.read_csv(OUT / "recommendations.csv")
    seeds = pd.read_csv(ROOT / "results" / "checkpoint3_seed_confirmation.csv").set_index("track_id")
    scaling = pd.read_csv(OUT / "feature_scaling.csv").set_index("feature")
    pool = pd.read_csv(DERIVED / "candidate_pool.csv")

    checks.add("playlist", "playlist size", 10, len(recommendations), len(recommendations) == 10, "recommendations.csv")
    checks.add("playlist", "ranks are 1..10", list(range(1, 11)), sorted(recommendations["rank"].tolist()), sorted(recommendations["rank"].tolist()) == list(range(1, 11)), "recommendations.csv")
    checks.add("playlist", "unique track_id", 10, recommendations["track_id"].nunique(), recommendations["track_id"].nunique() == 10, "recommendations.csv")

    # Seed confirmation must match the raw file.
    raw_by_id = {track_id: group for track_id, group in raw.groupby("track_id")}
    for track_id, row in seeds.iterrows():
        group = raw_by_id.get(track_id)
        matches = group is not None and len(group) == 1
        if matches:
            matches = all(abs(float(group.iloc[0][feature]) - float(row[feature])) < 1e-9 for feature in FEATURES)
            matches = matches and str(group.iloc[0]["track_name"]) == str(row["track_name"])
        checks.add("seeds", f"seed {track_id} matches raw file", "title and 9 features match", "match" if matches else "mismatch", bool(matches), "data/raw/spotify_tracks.csv")

    # Per-track raw verification.
    for _, rec in recommendations.iterrows():
        track_id = rec["track_id"]
        group = raw_by_id.get(track_id)
        exists = group is not None
        checks.add("membership", f"rank {rec['rank']} track_id exists in raw", track_id, track_id if exists else "missing", exists, "data/raw/spotify_tracks.csv")
        if not exists:
            continue
        first = group.iloc[0]
        checks.add("metadata", f"rank {rec['rank']} title matches raw", first["track_name"], rec["track_name"], str(first["track_name"]) == str(rec["track_name"]), "data/raw/spotify_tracks.csv")
        checks.add("metadata", f"rank {rec['rank']} artists match raw", first["artists"], rec["artists"], str(first["artists"]) == str(rec["artists"]), "data/raw/spotify_tracks.csv")
        checks.add("metadata", f"rank {rec['rank']} album matches raw", first["album_name"], rec["album_name"], str(first["album_name"]) == str(rec["album_name"]), "data/raw/spotify_tracks.csv")
        checks.add("metadata", f"rank {rec['rank']} duration matches raw", int(first["duration_ms"]), int(rec["duration_ms"]), int(first["duration_ms"]) == int(rec["duration_ms"]), "data/raw/spotify_tracks.csv")
        checks.add("metadata", f"rank {rec['rank']} explicit matches raw", bool(first["explicit"]), bool(rec["explicit"]), bool(first["explicit"]) == bool(rec["explicit"]), "data/raw/spotify_tracks.csv")

        feature_diff = max(abs(float(first[feature]) - float(rec[feature])) for feature in FEATURES)
        checks.add("features", f"rank {rec['rank']} nine feature values match raw", "max abs diff 0", f"{feature_diff:.3e}", feature_diff < 1e-9, "data/raw/spotify_tracks.csv")
        consistent = all(group[feature].nunique() == 1 for feature in FEATURES)
        checks.add("features", f"rank {rec['rank']} features constant across raw rows", "1 unique value per feature", "1" if consistent else "more than 1", bool(consistent), "data/raw/spotify_tracks.csv")

        popularity_max = int(group["popularity"].max())
        checks.add("popularity", f"rank {rec['rank']} popularity equals raw maximum", popularity_max, int(rec["popularity_used"]), popularity_max == int(rec["popularity_used"]), "data/raw/spotify_tracks.csv")

        labels = set(group["track_genre"].unique())
        checks.add("genres", f"rank {rec['rank']} labels match raw", "|".join(sorted(labels)), str(rec["genre_labels"]), labels == set(str(rec["genre_labels"]).split("|")), "data/raw/spotify_tracks.csv")
        checks.add("genres", f"rank {rec['rank']} has a core-rock label", "at least one", "|".join(sorted(labels & CORE_ROCK_GENRES)), bool(labels & CORE_ROCK_GENRES), "data/raw/spotify_tracks.csv")

        duration_ok = MIN_DURATION_MS <= int(first["duration_ms"]) <= MAX_DURATION_MS
        checks.add("eligibility", f"rank {rec['rank']} duration within window", "45000-600000", int(first["duration_ms"]), duration_ok, "data/raw/spotify_tracks.csv")

    # Restrictions.
    rec_ids = set(recommendations["track_id"])
    checks.add("restrictions", "no seed track_id", 0, len(rec_ids & set(SEED_IDS)), not (rec_ids & set(SEED_IDS)), "recommendations.csv")
    checks.add("restrictions", "no alternate Wild Horses version", 0, int(ALTERNATE_SEED_VERSION in rec_ids), ALTERNATE_SEED_VERSION not in rec_ids, "recommendations.csv")
    checks.add("restrictions", "no flagged cover", 0, int(FLAGGED_COVER in rec_ids), FLAGGED_COVER not in rec_ids, "recommendations.csv")

    rec_raw = raw[raw["track_id"].isin(rec_ids)].copy()
    rec_raw["primary_artist"] = rec_raw["artists"].map(primary_artist)
    rec_raw["primary_artist_lower"] = rec_raw["primary_artist"].str.lower()
    rec_raw["norm_title"] = rec_raw["track_name"].map(normalize_title)
    rec_raw["song_family"] = rec_raw["norm_title"] + " | " + rec_raw["primary_artist_lower"]

    seed_artist_hits = sorted(set(rec_raw["primary_artist_lower"]) & SEED_ARTISTS)
    checks.add("restrictions", "no seed primary artist", "none", "|".join(seed_artist_hits) or "none", not seed_artist_hits, "data/raw/spotify_tracks.csv")

    seed_families = {f"{normalize_title(title)} | {artist}" for title, artist in [("Breathe (In the Air)", "pink floyd"), ("Wild Horses - 2009 Mix", "the rolling stones"), ("Since I've Been Loving You - Remaster", "led zeppelin")]}
    family_hits = sorted(set(rec_raw["song_family"]) & seed_families)
    checks.add("restrictions", "no seed song family", "none", "|".join(family_hits) or "none", not family_hits, "data/raw/spotify_tracks.csv")

    title_hits = sorted(set(rec_raw["norm_title"]) & SEED_TITLES)
    checks.add("restrictions", "no track sharing a seed title", "none", "|".join(title_hits) or "none", not title_hits, "data/raw/spotify_tracks.csv")

    family_counts = rec_raw.groupby("song_family")["track_id"].nunique()
    multi = family_counts[family_counts > 1]
    checks.add("restrictions", "one recording per song family", 0, len(multi), multi.empty, "data/raw/spotify_tracks.csv")

    artist_counts = rec_raw.groupby("primary_artist_lower")["track_id"].nunique()
    checks.add("diversity", "repeated primary artists allowed and reported", "informational", "|".join(f"{artist}: {count}" for artist, count in artist_counts[artist_counts > 1].items()) or "none", True, "data/raw/spotify_tracks.csv")

    # Independent recomputation of scaling, centroid and distances.
    recomputed_scaling = pd.DataFrame(
        {
            "mean": [float(pool[feature].mean()) for feature in FEATURES],
            "sd": [float(pool[feature].std(ddof=1)) for feature in FEATURES],
        },
        index=FEATURES,
    )
    scaling_diff = max(
        max(abs(recomputed_scaling.loc[feature, "mean"] - scaling.loc[feature, "mean"]), abs(recomputed_scaling.loc[feature, "sd"] - scaling.loc[feature, "sd"]))
        for feature in FEATURES
    )
    checks.add("similarity", "feature scaling reproduces from pool", "max abs diff < 1e-6", f"{scaling_diff:.3e}", scaling_diff < 1e-6, "feature_scaling.csv")

    seed_z = pd.DataFrame({feature: (seeds[feature] - scaling.loc[feature, "mean"]) / scaling.loc[feature, "sd"] for feature in FEATURES})
    centroid_z = seed_z.mean()
    centroid_raw = seeds[FEATURES].mean()

    rec_raw_first = rec_raw.groupby("track_id").first()
    rec_z = pd.DataFrame({feature: (rec_raw_first[feature] - scaling.loc[feature, "mean"]) / scaling.loc[feature, "sd"] for feature in FEATURES})
    recomputed_distance = np.sqrt(((rec_z - centroid_z) ** 2).mean(axis=1))
    stated_distance = recommendations.set_index("track_id")["distance"]
    distance_diff = float((recomputed_distance - stated_distance).abs().max())
    checks.add("similarity", "centroid distance reproduces from raw features", "max abs diff < 1e-6", f"{distance_diff:.3e}", distance_diff < 1e-6, "recommendations.csv")

    order = recommendations.sort_values("rank")
    checks.add("similarity", "distances increase with rank", "non-decreasing", "non-decreasing" if order["distance"].is_monotonic_increasing else "out of order", order["distance"].is_monotonic_increasing, "recommendations.csv")

    # Explanation parsing and claim checks.
    blocks = parse_explanations(OUT / "explanations.md")
    checks.add("explanations", "one explanation block per playlist track", 10, len(blocks), len(blocks) == 10, "explanations.md")

    feature_pattern = re.compile(r"^- (danceability|energy|loudness|speechiness|acousticness|instrumentalness|liveness|valence|tempo): (-?[\d.]+) \(centroid (-?[\d.]+), dz ([+-][\d.]+)\)$")
    centroid_pattern = re.compile(r"^- distance to centroid: ([\d.]+)$")
    seed_pattern = re.compile(r"^- distance to (.+): ([\d.]+)( \(nearest\))?$")
    labels_pattern = re.compile(r"^- labels: (.+)$")
    duration_pattern = re.compile(r"^- duration: (\d+):(\d{2})$")
    explicit_pattern = re.compile(r"^- explicit: (True|False)$")
    popularity_pattern = re.compile(r"^- popularity: (\d+)$")
    interpretation_pattern = re.compile(r"^- Interpretation: (.+)$")

    def claim(rank: int, track_id: str, claim_type: str, field: str, stated: object, recomputed: object, tolerance: float, passed: bool) -> None:
        claims.append(
            {
                "rank": rank,
                "track_id": track_id,
                "claim_type": claim_type,
                "claim_field": field,
                "stated_value": stated,
                "recomputed_value": recomputed,
                "tolerance": tolerance,
                "pass": "PASS" if passed else "FAIL",
            }
        )

    for block in blocks:
        rank = int(block["rank"])
        match = recommendations[recommendations["rank"] == rank]
        if len(match) != 1:
            checks.add("explanations", f"rank {rank} exists in recommendations", 1, len(match), False, "explanations.md")
            continue
        rec = match.iloc[0]
        track_id = rec["track_id"]
        checks.add("explanations", f"rank {rank} title and artist match recommendations", f"{rec['track_name']} / {rec['primary_artist']}", f"{block['title']} / {block['artist']}", block["title"] == rec["track_name"] and block["artist"] == rec["primary_artist"], "explanations.md")

        group = raw_by_id[track_id]
        first = group.iloc[0]
        for line in block["lines"]:
            feature_match = feature_pattern.match(line)
            if feature_match:
                feature, value, centroid_value, dz = feature_match.groups()
                value = float(value)
                centroid_value = float(centroid_value)
                dz = float(dz)
                raw_value = float(first[feature])
                z = (raw_value - scaling.loc[feature, "mean"]) / scaling.loc[feature, "sd"]
                expected_dz = z - centroid_z[feature]
                claim(rank, track_id, "feature", feature, value, raw_value, 5e-5, abs(value - raw_value) <= 5e-5)
                claim(rank, track_id, "centroid", feature, centroid_value, float(centroid_raw[feature]), 5e-5, abs(centroid_value - float(centroid_raw[feature])) <= 5e-5)
                claim(rank, track_id, "dz", feature, dz, expected_dz, 0.01, abs(dz - expected_dz) <= 0.01)
                continue
            centroid_match = centroid_pattern.match(line)
            if centroid_match:
                stated = float(centroid_match.group(1))
                expected = float(recomputed_distance[track_id])
                claim(rank, track_id, "distance", "centroid", stated, expected, 1e-6, abs(stated - expected) <= 1e-6)
                continue
            seed_match = seed_pattern.match(line)
            if seed_match:
                title, value, nearest = seed_match.groups()
                stated = float(value)
                seed_id = next((key for key, name in SEED_IDS.items() if name == title), None)
                if seed_id is None:
                    claim(rank, track_id, "distance", title, stated, "unknown seed", 1e-6, False)
                    continue
                seed_vector = seed_z.loc[seed_id]
                expected = float(np.sqrt(((rec_z.loc[track_id] - seed_vector) ** 2).mean()))
                claim(rank, track_id, "distance", f"seed:{title}", stated, expected, 1e-6, abs(stated - expected) <= 1e-6)
                if nearest:
                    claim(rank, track_id, "nearest_seed", "seed", title, SEED_IDS[rec["nearest_seed"]], 0, title == SEED_IDS[rec["nearest_seed"]])
                continue
            labels_match = labels_pattern.match(line)
            if labels_match:
                stated = set(labels_match.group(1).split(", "))
                expected = set(group["track_genre"].unique())
                claim(rank, track_id, "labels", "genre_labels", "|".join(sorted(stated)), "|".join(sorted(expected)), 0, stated == expected)
                continue
            duration_match = duration_pattern.match(line)
            if duration_match:
                minutes, seconds = int(duration_match.group(1)), int(duration_match.group(2))
                stated = minutes * 60 + seconds
                expected = mmss(int(first["duration_ms"]))
                claim(rank, track_id, "duration", "duration", f"{minutes}:{seconds:02d}", expected, 0, f"{minutes}:{seconds:02d}" == expected)
                continue
            explicit_match = explicit_pattern.match(line)
            if explicit_match:
                stated = explicit_match.group(1)
                expected = str(bool(first["explicit"]))
                claim(rank, track_id, "explicit", "explicit", stated, expected, 0, stated == expected)
                continue
            popularity_match = popularity_pattern.match(line)
            if popularity_match:
                stated = int(popularity_match.group(1))
                expected = int(group["popularity"].max())
                claim(rank, track_id, "popularity", "popularity", stated, expected, 0, stated == expected)
                continue
            interpretation_match = interpretation_pattern.match(line)
            if interpretation_match:
                text = interpretation_match.group(1)
                no_digits = not any(character.isdigit() for character in text)
                claim(rank, track_id, "interpretation", "no_numeric_claim", text, "no digits" if no_digits else "contains digits", 0, no_digits)
                continue
            claim(rank, track_id, "unparsed", "line", line, "recognised format", 0, False)

    claims_frame = pd.DataFrame(claims)
    nearest_counts = claims_frame[claims_frame["claim_type"] == "nearest_seed"].groupby("rank").size()
    checks.add(
        "explanations",
        "exactly one nearest-seed marker per block",
        "1 per rank",
        "|".join(f"{rank}: {count}" for rank, count in nearest_counts.items()),
        bool((nearest_counts == 1).all() and len(nearest_counts) == len(blocks)),
        "explanation_claims.csv",
    )
    claims_frame.to_csv(OUT / "explanation_claims.csv", index=False, encoding="utf-8")
    passed_claims = int((claims_frame["pass"] == "PASS").sum())
    total_claims = len(claims_frame)
    accuracy = passed_claims / total_claims if total_claims else 0.0
    checks.add("explanations", "explanation claim accuracy", "at least 80%", f"{passed_claims}/{total_claims} ({accuracy:.1%})", accuracy >= 0.8, "explanation_claims.csv")
    checks.add("explanations", "every playlist track has explanation claims", 10, claims_frame["rank"].nunique(), claims_frame["rank"].nunique() == 10, "explanation_claims.csv")

    # Ratings template.
    ratings = recommendations.sort_values("rank")[["track_id", "track_name", "artists"]].copy()
    ratings.insert(0, "track_order", range(1, len(ratings) + 1))
    ratings["fit_1_5"] = ""
    ratings["keep_yes_no"] = ""
    ratings["comments"] = ""
    ratings.to_csv(OUT / "ratings_template.csv", index=False, encoding="utf-8")
    checks.add("outputs", "ratings template has 10 rows", 10, len(ratings), len(ratings) == 10, "ratings_template.csv")
    checks.add("outputs", "rating cells are blank", "blank", "blank" if ratings[["fit_1_5", "keep_yes_no", "comments"]].eq("").all().all() else "filled", ratings[["fit_1_5", "keep_yes_no", "comments"]].eq("").all().all(), "ratings_template.csv")

    checks_frame = checks.frame()
    checks_frame.to_csv(OUT / "checks.csv", index=False, encoding="utf-8")

    failures = checks_frame[checks_frame["pass"] == "FAIL"]
    print(f"Checks: {len(checks_frame)} total, {len(failures)} failed")
    print(f"Explanation claims: {passed_claims}/{total_claims} passed ({accuracy:.1%})")
    if not failures.empty:
        print(failures[["category", "check", "expected", "observed"]].to_string(index=False))
    if not failures.empty:
        raise SystemExit("Validation failed. See results/workflow/checks.csv.")
    print("All checks passed.")


if __name__ == "__main__":
    main()
