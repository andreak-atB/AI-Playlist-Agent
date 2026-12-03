"""Select the final 10 tracks from the approved 15-track shortlist.

Run from the project root:
    uv run python src/04_select_playlist.py

The user approved the shortlist as presented, so the final 10 are the top 10
shortlist entries. Writes results/workflow/recommendations.csv.
No explanations are written here.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "workflow"
DERIVED = ROOT / "data" / "derived" / "checkpoint3_workflow"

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

PLAYLIST_SIZE = 10


def main() -> None:
    shortlist = pd.read_csv(OUT / "shortlist_15.csv")
    ranked = pd.read_csv(DERIVED / "ranked_candidates.csv")

    if len(shortlist) < PLAYLIST_SIZE:
        raise SystemExit("Shortlist is shorter than the playlist size.")

    playlist = shortlist.sort_values("shortlist_rank").head(PLAYLIST_SIZE).copy()
    playlist.insert(0, "rank", range(1, len(playlist) + 1))

    if playlist["track_id"].duplicated().any():
        raise SystemExit("Duplicate track_id in the playlist.")
    if playlist["song_family"].duplicated().any():
        raise SystemExit("Two versions of the same song in the playlist.")

    # Record whether a tie-break decided any place.
    tie_notes = []
    ranked = ranked.assign(distance_4dp=ranked["distance"].round(4))
    for _, row in playlist.iterrows():
        rounded = round(float(row["distance"]), 4)
        same_distance = ranked[ranked["distance_4dp"] == rounded]
        if len(same_distance) > 1 and row["track_id"] in set(same_distance["track_id"]):
            competitors = sorted(set(same_distance["track_id"]) - {row["track_id"]})
            tie_notes.append(f"distance tie; popularity then track_id used against {'|'.join(competitors)}")
        else:
            tie_notes.append("none")
    playlist["tie_break_used"] = tie_notes

    seeds = pd.read_csv(ROOT / "results" / "checkpoint3_seed_confirmation.csv")
    seed_distance_columns = [f"distance_{track_id}" for track_id in seeds["track_id"]]
    output_columns = [
        "rank",
        "track_id",
        "track_name",
        "artists",
        "primary_artist",
        "album_name",
        "genre_labels",
        "explicit",
        "duration_ms",
        "popularity_used",
        "distance",
        "distance_to_nearest_seed",
        "nearest_seed",
        *seed_distance_columns,
        "tie_break_used",
        *FEATURES,
        *[f"z_{feature}" for feature in FEATURES],
    ]
    playlist[output_columns].to_csv(OUT / "recommendations.csv", index=False, encoding="utf-8")

    print(f"Playlist size: {len(playlist)}")
    print(f"Distinct track_ids: {playlist['track_id'].nunique()}")
    print(f"Distinct primary artists: {playlist['primary_artist'].nunique()}")
    print(f"Distance range: {playlist['distance'].min():.6f} to {playlist['distance'].max():.6f}")
    print(playlist[["rank", "track_id", "track_name", "primary_artist", "distance"]].to_string(index=False))


if __name__ == "__main__":
    main()
