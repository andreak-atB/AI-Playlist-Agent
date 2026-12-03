# Validation report

Generated: 2026-12-02T20:52:35+00:00

**29 checks passed, 0 failed.**

| Check | Status | Detail |
|---|---|---|
| Playlist row count is exactly 10 | PASS | 10 rows |
| Playlist contains IDs and all features used | PASS | missing columns: none |
| Positions are 1..10 without gaps | PASS | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] |
| Track IDs are unique | PASS | 10 unique IDs |
| Primary artists are unique (one track per artist) | PASS | ben howard; deep purple; rod stewart; pearl jam; the beatles; bess atwell; badfinger; rainbow; roo panes; yusuf / cat stevens |
| Every track ID exists in data/raw/spotify_tracks.csv | PASS | all present |
| Metadata and feature values match the raw rows exactly | PASS | all exact |
| Selected tracks have no conflicting feature values across their raw rows | PASS | none |
| No seed track ID appears in the playlist | PASS | seed IDs: ['1SDiiE3v2z89VxC3aVRKHQ', '2ctvdKmETyOzPb2GiJJT53', '52dm9op3rbfAkc1LGXgipW'] |
| No track with a seed song's version-free title appears (all artists) | PASS | seed base titles: ['breathe in the air', 'since i ve been loving you', 'wild horses'] |
| No selected song identity equals a seed song identity | PASS | no overlap |
| All raw recordings/versions of the three seed songs are excluded | PASS | 5 related recording(s) checked: Wild Horses - 2009 Mix — The Rolling Stones, Wild Horses — The Rolling Stones, Since I've Been Loving You - Remaster — Led Zeppelin, Breathe (In the Air) — Pink Floyd, Wild Horses — The Flying Burrito Brothers |
| Alternate version named in the checkpoint note is excluded | PASS | checkpoint-note IDs: ['4M4Q3JLsUbyTkd5WHty1WB'] |
| No primary artist is Pink Floyd, The Rolling Stones or Led Zeppelin | PASS | none |
| No banned artist appears in any artist credit | PASS | none |
| No two entries are versions of the same song | PASS | 10 unique song keys |
| No duplicate entry shares a title+artist+audio signature with another | PASS | 10 unique signatures |
| Each selected ID maps to exactly one recording after track_id deduplication | PASS | raw genre rows per selected ID: 3CAX47TnPqTujLIQTw8nwI=4, 7uRcUUmZpU4YVZFNVZnyXd=3, 0HXnNR8t6ckKrZPQxtUdeV=1, 3bE5slaVEfaDreqARl6k4M=1, 0pNeVovbiZHkulpGeOx1Gj=2, 0Dg9x9026brPlhRQMy7LQz=1, 1VrIr1toXX6bOSdotodB71=3, 7FtRUrOEDUHTvenvp1BqZo=2, 1dNDxVM1HDpdKgon58QvtU=1, 5y8d8RHvxb0KiTa9Nq0xWp=2 |
| Playlist has no repeated track ID (no genre-row duplicates) | PASS | 10 rows, 10 IDs |
| Every track satisfies the rock / rock-adjacent genre rule | PASS | all eligible |
| Every track is inside the chill-evening guardrails | PASS | all inside |
| No seasonal/holiday title appears | PASS | none |
| Explicit tracks were not filtered out (policy allows them) | PASS | eligible pool contains 104 explicit tracks; playlist explicit=True: 0 of 10 |
| Stored standardized values reproduce from the eligible pool | PASS | pool rows=2075 |
| Selected tracks are inside the eligible candidate pool | PASS | all inside |
| ratings_template.csv covers the same 10 tracks in order | PASS | 10 rows |
| All rating and notes cells are blank | PASS | blank |
| logs/model_calls.jsonl exists and every line has the required fields | PASS | 4 line(s) |
| Required documents are present | PASS | decision_log.md, run_metadata.md |

Validation is recomputed from `data/raw/spotify_tracks.csv`; it does not reuse the playlist builder's in-memory objects. A failed check means the playlist is not fit to deliver until the cause is fixed.
