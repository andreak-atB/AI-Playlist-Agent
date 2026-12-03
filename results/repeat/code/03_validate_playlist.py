"""Independently validate results/autonomous/playlist.csv against the raw dataset.

Run from the project root:
    uv run python src/03_validate_playlist.py

This script re-reads data/raw/spotify_tracks.csv and the confirmed seed file, rebuilds the
eligibility pool from scratch, and checks:

    * dataset membership and exact feature values
    * seed exclusion, including alternate recordings/versions
    * duplicate handling (track IDs, songs, versions, audio signatures)
    * the fixed artist / seed restrictions
    * playlist size, artist diversity, genre and chill-guardrail rules
    * the blank rating template
    * the model-call log schema and the presence of the required documents

Outputs:
    results/autonomous/validation_checks.csv
    results/autonomous/validation_report.md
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
PLAYLIST = OUT / "playlist.csv"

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
BANNED_ARTISTS = {"pink floyd", "the rolling stones", "led zeppelin"}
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
VERSION_PATTERN = re.compile(
    r"(remaster|remastered|\d{4}\s+mix|mix|version|live|mono|stereo|edit|demo|acoustic|deluxe|bonus)",
    re.IGNORECASE,
)

checks: list[dict[str, object]] = []


def check(name: str, passed: bool, detail: str) -> None:
    checks.append({"check": name, "status": "PASS" if passed else "FAIL", "detail": detail})


def primary_artist(value: str) -> str:
    if not isinstance(value, str):
        return ""
    return value.split(";")[0].strip().lower()


def base_title(value: str) -> str:
    text = "" if not isinstance(value, str) else value.lower()
    text = re.sub(
        r"[\(\[]([^\)\]]*)[\)\]]",
        lambda m: "" if VERSION_PATTERN.search(m.group(1)) else m.group(0),
        text,
    )
    text = re.sub(
        r"\s+-\s+(.*)$",
        lambda m: "" if VERSION_PATTERN.search(m.group(1)) else m.group(0),
        text,
    )
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    raw = pd.read_csv(RAW)
    seeds = pd.read_csv(SEED_CSV)
    playlist = pd.read_csv(PLAYLIST)

    raw["primary_artist"] = raw["artists"].map(primary_artist)
    raw["base_title"] = raw["track_name"].map(base_title)
    raw["work_key"] = raw["base_title"] + "|" + raw["primary_artist"]
    genres_by_track = raw.groupby("track_id")["track_genre"].apply(lambda s: set(s))

    seed_ids = set(seeds["track_id"])
    seed_bases = {base_title(t) for t in seeds["track_name"]}
    seed_works = {
        f"{base_title(row.track_name)}|{primary_artist(row.artists)}"
        for row in seeds.itertuples()
    }

    # ------------------------------------------------------------------ structural checks
    check(
        "Playlist row count is exactly 10",
        len(playlist) == 10,
        f"{len(playlist)} rows",
    )
    required_columns = {"position", "track_id", "track_name", "artists", *FEATURES}
    missing_columns = sorted(required_columns - set(playlist.columns))
    check(
        "Playlist contains IDs and all features used",
        not missing_columns,
        "missing columns: " + (", ".join(missing_columns) if missing_columns else "none"),
    )
    check(
        "Positions are 1..10 without gaps",
        playlist["position"].tolist() == list(range(1, 11)),
        str(playlist["position"].tolist()),
    )
    check(
        "Track IDs are unique",
        playlist["track_id"].is_unique,
        f"{playlist['track_id'].nunique()} unique IDs",
    )
    check(
        "Primary artists are unique (one track per artist)",
        playlist["artists"].map(primary_artist).is_unique,
        "; ".join(playlist["artists"].map(primary_artist)),
    )

    # --------------------------------------------------------------- dataset membership
    in_raw = playlist["track_id"].isin(set(raw["track_id"]))
    check(
        "Every track ID exists in data/raw/spotify_tracks.csv",
        bool(in_raw.all()),
        "all present" if in_raw.all() else f"missing: {playlist.loc[~in_raw, 'track_id'].tolist()}",
    )

    first_rows = raw.drop_duplicates("track_id", keep="first").set_index("track_id")
    mismatches = []
    for row in playlist.itertuples():
        source = first_rows.loc[row.track_id]
        for column in ["track_name", "artists", "album_name", "duration_ms", "explicit"]:
            if str(getattr(row, column)) != str(source[column]):
                mismatches.append(f"{row.track_id}:{column}")
        for column in FEATURES:
            if not np.isclose(float(getattr(row, column)), float(source[column]), rtol=0, atol=1e-12):
                mismatches.append(f"{row.track_id}:{column}")
    check(
        "Metadata and feature values match the raw rows exactly",
        not mismatches,
        "all exact" if not mismatches else "; ".join(mismatches[:10]),
    )

    # Feature agreement across all raw rows of the same track_id (README section 3.3).
    conflicts = []
    for track_id in playlist["track_id"]:
        rows = raw[raw["track_id"] == track_id]
        for column in FEATURES:
            if rows[column].nunique(dropna=False) > 1:
                conflicts.append(f"{track_id}:{column}")
    check(
        "Selected tracks have no conflicting feature values across their raw rows",
        not conflicts,
        "none" if not conflicts else "; ".join(conflicts),
    )

    # --------------------------------------------------------------------- seed exclusion
    check(
        "No seed track ID appears in the playlist",
        not set(playlist["track_id"]) & seed_ids,
        f"seed IDs: {sorted(seed_ids)}",
    )
    selected_bases = set(playlist["track_name"].map(base_title))
    check(
        "No track with a seed song's version-free title appears (all artists)",
        not (selected_bases & seed_bases),
        f"seed base titles: {sorted(seed_bases)}",
    )
    selected_works = set(
        playlist["track_name"].map(base_title) + "|" + playlist["artists"].map(primary_artist)
    )
    check(
        "No selected song identity equals a seed song identity",
        not (selected_works & seed_works),
        "no overlap",
    )

    # Enumerate every raw recording of a seed song and confirm none is selected.
    seed_family = raw[raw["base_title"].isin(seed_bases)].drop_duplicates("track_id")
    seed_family_ids = set(seed_family["track_id"])
    alternate_in_playlist = seed_family_ids & set(playlist["track_id"])
    check(
        "All raw recordings/versions of the three seed songs are excluded",
        not alternate_in_playlist,
        f"{len(seed_family_ids)} related recording(s) checked: "
        + ", ".join(f"{r.track_name} — {r.artists}" for r in seed_family.itertuples()),
    )
    # The alternate named in the checkpoint note must also be absent.
    note_ids = set(re.findall(r"[0-9A-Za-z]{22}", " ".join(seeds["version_note"].dropna())))
    check(
        "Alternate version named in the checkpoint note is excluded",
        not (note_ids & set(playlist["track_id"])),
        f"checkpoint-note IDs: {sorted(note_ids)}",
    )

    # -------------------------------------------------------------------- restrictions
    banned_hits = playlist[playlist["artists"].map(primary_artist).isin(BANNED_ARTISTS)]
    check(
        "No primary artist is Pink Floyd, The Rolling Stones or Led Zeppelin",
        banned_hits.empty,
        "none" if banned_hits.empty else "; ".join(banned_hits["artists"]),
    )
    credit_hits = playlist[
        playlist["artists"].str.lower().map(
            lambda credits: any(name in credits for name in BANNED_ARTISTS)
        )
    ]
    check(
        "No banned artist appears in any artist credit",
        credit_hits.empty,
        "none" if credit_hits.empty else "; ".join(credit_hits["artists"]),
    )

    # ------------------------------------------------------------------ duplicate handling
    works = playlist["track_name"].map(base_title) + "|" + playlist["artists"].map(primary_artist)
    check(
        "No two entries are versions of the same song",
        works.is_unique,
        f"{works.nunique()} unique song keys",
    )
    signature_columns = ["duration_ms", *FEATURES]
    signatures = playlist[signature_columns].round(9).astype(str).agg("|".join, axis=1)
    check(
        "No duplicate entry shares a title+artist+audio signature with another",
        signatures.is_unique,
        f"{signatures.nunique()} unique signatures",
    )
    rows_per_id = raw.groupby("track_id").size()
    check(
        "Each selected ID maps to exactly one recording after track_id deduplication",
        all(rows_per_id.get(track_id, 0) >= 1 for track_id in playlist["track_id"]),
        "raw genre rows per selected ID: "
        + ", ".join(f"{t}={rows_per_id.get(t, 0)}" for t in playlist["track_id"]),
    )
    check(
        "Playlist has no repeated track ID (no genre-row duplicates)",
        len(playlist) == playlist["track_id"].nunique(),
        f"{len(playlist)} rows, {playlist['track_id'].nunique()} IDs",
    )

    # ----------------------------------------------------------- genre and chill guardrails
    genre_ok = []
    for track_id in playlist["track_id"]:
        genres = genres_by_track[track_id]
        genre_ok.append(bool(genres & CORE_GENRES) or len(genres & ADJACENT_GENRES) >= 2)
    check(
        "Every track satisfies the rock / rock-adjacent genre rule",
        all(genre_ok),
        "all eligible",
    )
    guardrail_failures = []
    for row in playlist.itertuples():
        if row.energy > ENERGY_MAX:
            guardrail_failures.append(f"{row.track_id}:energy")
        if row.loudness > LOUDNESS_MAX_DB:
            guardrail_failures.append(f"{row.track_id}:loudness")
        if row.speechiness > SPEECHINESS_MAX:
            guardrail_failures.append(f"{row.track_id}:speechiness")
        if not (TEMPO_MIN <= row.tempo <= TEMPO_MAX):
            guardrail_failures.append(f"{row.track_id}:tempo")
        if not (DURATION_MIN_MS <= row.duration_ms <= DURATION_MAX_MS):
            guardrail_failures.append(f"{row.track_id}:duration")
    check(
        "Every track is inside the chill-evening guardrails",
        not guardrail_failures,
        "all inside" if not guardrail_failures else "; ".join(guardrail_failures),
    )
    holiday = playlist[playlist["track_name"].str.contains(HOLIDAY_PATTERN, na=False)]
    check(
        "No seasonal/holiday title appears",
        holiday.empty,
        "none" if holiday.empty else "; ".join(holiday["track_name"]),
    )

    # ------------------------------------------------------------- recompute scaling check
    # Rebuild the eligible pool with the documented rules, then verify the stored z-scores.
    frame = raw.dropna(subset=["track_name", "artists", "album_name"]).drop_duplicates(
        "track_id", keep="first"
    )
    frame = frame[
        (frame["duration_ms"] > 0)
        & (frame["tempo"] > 0)
        & (~frame["time_signature"].isin([0, 1]))
    ]
    frame = frame[~frame["primary_artist"].isin(BANNED_ARTISTS)]
    frame = frame[~frame["base_title"].isin(seed_bases)]
    frame_genres = frame["track_id"].map(genres_by_track)
    frame = frame[
        frame_genres.map(lambda g: bool(g & CORE_GENRES) or len(g & ADJACENT_GENRES) >= 2)
    ]
    pool = frame[
        (frame["energy"] <= ENERGY_MAX)
        & (frame["loudness"] <= LOUDNESS_MAX_DB)
        & (frame["speechiness"] <= SPEECHINESS_MAX)
        & (frame["tempo"].between(TEMPO_MIN, TEMPO_MAX))
        & (frame["duration_ms"].between(DURATION_MIN_MS, DURATION_MAX_MS))
    ]
    pool = pool[~pool["track_name"].str.contains(HOLIDAY_PATTERN, na=False)]
    explicit_pool = int((pool["explicit"] == True).sum())  # noqa: E712
    check(
        "Explicit tracks were not filtered out (policy allows them)",
        explicit_pool > 0 and set(playlist["explicit"].unique()) <= {True, False},
        f"eligible pool contains {explicit_pool} explicit tracks; playlist explicit=True: "
        f"{int((playlist['explicit'] == True).sum())} of {len(playlist)}",  # noqa: E712
    )
    mean = pool[FEATURES].mean()
    sd = pool[FEATURES].std(ddof=0).replace(0, np.nan)
    z_mismatches = []
    for row in playlist.itertuples():
        for feature in FEATURES:
            expected = (float(getattr(row, feature)) - float(mean[feature])) / float(sd[feature])
            stored = float(getattr(row, f"{feature}_z"))
            if not np.isclose(stored, expected, rtol=0, atol=1e-6):
                z_mismatches.append(f"{row.track_id}:{feature}")
    check(
        "Stored standardized values reproduce from the eligible pool",
        not z_mismatches,
        f"pool rows={len(pool)}" if not z_mismatches else "; ".join(z_mismatches[:10]),
    )
    check(
        "Selected tracks are inside the eligible candidate pool",
        set(playlist["track_id"]).issubset(set(pool["track_id"])),
        "all inside" if set(playlist["track_id"]).issubset(set(pool["track_id"])) else "outside pool",
    )

    # ------------------------------------------------------------------------ ratings file
    ratings = pd.read_csv(OUT / "ratings_template.csv")
    blank = ratings[["rating", "notes"]].isna().all().all()
    check(
        "ratings_template.csv covers the same 10 tracks in order",
        ratings["track_id"].tolist() == playlist["track_id"].tolist(),
        f"{len(ratings)} rows",
    )
    check(
        "All rating and notes cells are blank",
        bool(blank),
        "blank" if blank else "non-blank cells found",
    )

    # ----------------------------------------------------------------------- log/document
    log_path = ROOT / "logs" / "model_calls.jsonl"
    log_ok = log_path.exists()
    log_lines = []
    if log_ok:
        log_lines = [line for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    required_log_fields = {"prompt", "output", "model", "timestamp", "script", "purpose"}
    schema_ok = bool(log_lines)
    for line in log_lines:
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            schema_ok = False
            break
        if not required_log_fields.issubset(entry):
            schema_ok = False
            break
    check(
        "logs/model_calls.jsonl exists and every line has the required fields",
        log_ok and schema_ok,
        f"{len(log_lines)} line(s)" if log_ok else "file missing",
    )

    docs = ["decision_log.md", "run_metadata.md"]
    present = [name for name in docs if (OUT / name).exists()]
    check(
        "Required documents are present",
        len(present) == len(docs),
        ", ".join(present) if present else "none",
    )

    # ----------------------------------------------------------------------------- output
    table = pd.DataFrame(checks)
    table.to_csv(OUT / "validation_checks.csv", index=False)

    passed = int((table["status"] == "PASS").sum())
    failed = int((table["status"] == "FAIL").sum())
    lines = [
        "# Validation report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        f"**{passed} checks passed, {failed} failed.**",
        "",
        "| Check | Status | Detail |",
        "|---|---|---|",
    ]
    for row in table.itertuples():
        detail = str(row.detail).replace("|", "/")
        lines.append(f"| {row.check} | {row.status} | {detail} |")
    lines += [
        "",
        "Validation is recomputed from `data/raw/spotify_tracks.csv`; it does not reuse the "
        "playlist builder's in-memory objects. A failed check means the playlist is not fit "
        "to deliver until the cause is fixed.",
    ]
    (OUT / "validation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(table.to_string(index=False))
    print(f"\n{passed} passed, {failed} failed")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
