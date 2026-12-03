# Chill evening rock — 10-track playlist (autonomous run)

**Built by:** `src/02_build_playlist.py`
**Ranking:** Euclidean distance to the three-seed centroid in nine standardized audio
features (lower = closer). Full values are in `recommendations.csv`; measured comparisons are
in `playlist_explanations.csv`.

**Seed centroid (raw units):** danceability 0.419, energy 0.375, loudness −10.868 dB,
speechiness 0.032, acousticness 0.359, instrumentalness 0.270, liveness 0.114,
valence 0.240, tempo 128.742 BPM (`seed_centroid.csv`).

The playlist's mean energy is 0.414, mean acousticness 0.368, mean valence 0.167, and mean
tempo 132.2 BPM (`summary_metrics.csv`). These are descriptive averages of the ten selected
tracks, not a claim about how the playlist will feel.

**Mood language below is interpretation.** The measured values are the numbers in the table and
in `playlist_explanations.csv`; words such as “calm”, “brooding”, and “warm” are my reading of
those numbers, not properties the dataset measures.

---

## The 10 tracks

| # | Track | Artist | Track ID | Album | Catalogue genre | Distance |
|---:|---|---|---|---|---|---:|
| 1 | Nutshell | Alice In Chains | `2JuasWPUodaUxf5nwNpciQ` | Jar Of Flies | alt-rock | 1.011 |
| 2 | Co-op | Bess Atwell | `0Dg9x9026brPlhRQMy7LQz` | Already, Always | british | 1.056 |
| 3 | Oats In The Water | Ben Howard | `4dr5sJ1p6mdNpK3fIUz8vR` | The Burgh Island EP | british | 1.086 |
| 4 | Present Tense | Pearl Jam | `679zqcQuKakOGI93NPCqB8` | No Code | grunge | 1.162 |
| 5 | Take Me Somewhere Nice | Mogwai | `3s2MZsEfiMe7ZjiRtun6wv` | Rock Action | british | 1.276 |
| 6 | Sailing | Rod Stewart | `0HXnNR8t6ckKrZPQxtUdeV` | Session Acoustique | rock | 1.314 |
| 7 | Exit Music (For A Film) | Radiohead | `0z1o5L7HJx562xZSATcIpY` | OK Computer | alt-rock | 1.369 |
| 8 | Seasons | Chris Cornell | `1xRUR651GIJoKbu0dqm0uW` | Chris Cornell (Deluxe Edition) | grunge | 1.390 |
| 9 | Una Copa de Champagne | Angelica Maria | `05FpNUH3bXZ3JSspPTy4ky` | Revelaciones | rock-n-roll | 1.467 |
| 10 | There's A Place | Roo Panes | `1dNDxVM1HDpdKgon58QvtU` | Pacific | british | 1.497 |

---

## Why each track is here

### 1. Nutshell — Alice In Chains (`2JuasWPUodaUxf5nwNpciQ`)
**Measured:** energy 0.561 (above centroid 0.375), valence 0.159 (below 0.240),
acousticness 0.373 (near 0.359), instrumentalness 0.253 (near 0.270), tempo 136.1 BPM
(above 128.7).
**Interpretation:** a restrained grunge ballad with a darker, more withdrawn tone than the seed
average. It is the closest overall match because most features sit near the centroid even though
energy is higher.

### 2. Co-op — Bess Atwell (`0Dg9x9026brPlhRQMy7LQz`)
**Measured:** energy 0.449 (above 0.375), acousticness 0.484 (above 0.359), danceability 0.542
(above 0.419), valence 0.241 (near 0.240), tempo 126.9 BPM (near 128.7).
**Interpretation:** warm, acoustic-leaning indie rock. The above-centroid acousticness and
danceability make it one of the softer, more melodic entries.

### 3. Oats In The Water — Ben Howard (`4dr5sJ1p6mdNpK3fIUz8vR`)
**Measured:** energy 0.474 (above 0.375), acousticness 0.273 (below 0.359), valence 0.094
(below 0.240), danceability 0.356 (below 0.419), tempo 130.2 BPM (near 128.7).
**Interpretation:** sparse and brooding, with very low measured valence. It sits between the
acoustic and electric sides of the seed set.

### 4. Present Tense — Pearl Jam (`679zqcQuKakOGI93NPCqB8`)
**Measured:** energy 0.272 (below 0.375), valence 0.105 (below 0.240), acousticness 0.403
(near 0.359), danceability 0.403 (near 0.419), tempo 130.9 BPM (near 128.7).
**Interpretation:** quiet, reflective grunge. Its low energy is the main reason it reads as a
late-evening track rather than a louder grunge pick.

### 5. Take Me Somewhere Nice — Mogwai (`3s2MZsEfiMe7ZjiRtun6wv`)
**Measured:** energy 0.562 (above 0.375), valence 0.073 (below 0.240), acousticness 0.391
(near 0.359), instrumentalness 0.287 (near 0.270), tempo 124.2 BPM (near 128.7).
**Interpretation:** slow-building, largely instrumental post-rock. The near-centroid
instrumentalness and very low valence give it a spacious, sombre character.

### 6. Sailing — Rod Stewart (`0HXnNR8t6ckKrZPQxtUdeV`)
**Measured:** energy 0.375 (near 0.375), acousticness 0.374 (near 0.359), instrumentalness
0.376 (above 0.270), valence 0.189 (below 0.240), tempo 128.8 BPM (near 128.7).
**Interpretation:** a soft-rock ballad and the closest match on energy, acousticness, and tempo.
It is the most conventional “chill evening” pick in the list. The version in this dataset is from
an acoustic session, not the original studio recording.

### 7. Exit Music (For A Film) — Radiohead (`0z1o5L7HJx562xZSATcIpY`)
**Measured:** energy 0.276 (below 0.375), danceability 0.293 (below 0.419), valence 0.195
(near 0.240), acousticness 0.224 (below 0.359), tempo 121.6 BPM (below 128.7).
**Interpretation:** stark and cinematic, with low energy and a slow build. It is the darkest
alt-rock entry by measured valence and energy together.

### 8. Seasons — Chris Cornell (`1xRUR651GIJoKbu0dqm0uW`)
**Measured:** energy 0.422 (near 0.375), valence 0.200 (near 0.240), acousticness 0.198
(below 0.359), tempo 152.1 BPM (above 128.7).
**Interpretation:** an acoustic-leaning grunge ballad with a faster measured pulse than the
other picks. The higher tempo keeps it from sounding uniformly slow.

### 9. Una Copa de Champagne — Angelica Maria (`05FpNUH3bXZ3JSspPTy4ky`)
**Measured:** energy 0.390 (near 0.375), acousticness 0.436 (above 0.359), valence 0.200
(near 0.240), instrumentalness 0.000 (below 0.270), danceability 0.460 (near 0.419),
tempo 140.1 BPM (above 128.7).
**Interpretation:** a 1960s-style rock-n-roll track with a light, melodic profile. It adds a
different era and language to the list. The catalogue label is `rock-n-roll`; the label
describes the catalogue, not the lyrics.

### 10. There's A Place — Roo Panes (`1dNDxVM1HDpdKgon58QvtU`)
**Measured:** energy 0.363 (near 0.375), acousticness 0.528 (above 0.359), valence 0.212
(near 0.240), instrumentalness 0.054 (below 0.270), danceability 0.408 (near 0.419),
tempo 131.2 BPM (near 128.7).
**Interpretation:** quiet British folk-rock with the highest measured acousticness in the list.
It closes the playlist on a softer, more intimate note.

---

## What was excluded, and why

- **Seed recordings:** `2ctvdKmETyOzPb2GiJJT53`, `52dm9op3rbfAkc1LGXgipW`, `1SDiiE3v2z89VxC3aVRKHQ`.
- **Alternate seed versions:** every recording whose normalized title + primary artist matches a
  seed family. This includes the alternate Wild Horses recording `4M4Q3JLsUbyTkd5WHty1WB`.
- **Seed artists:** any track whose primary artist is Pink Floyd, The Rolling Stones, or
  Led Zeppelin.
- **Unknown tempo:** 157 tracks with `tempo == 0`, treated as unknown rather than 0 BPM.
- **Outside the rock family:** 79,038 tracks whose catalogue genre is not in the declared
  16-genre rock-family set.
- **Duplicate catalogue entries:** 892 entries in the same song family with identical duration
  and all 12 audio features were collapsed to one; the kept and dropped IDs are recorded in
  `duplicate_entries_collapsed.csv`.

All of these are checked in `checks.csv` (C10–C12, C15–C16, C20, C23–C24).

## How to read the playlist

- The ordering is by feature distance, not by predicted preference. Rank 1 is the closest
  candidate that passed the diversity rules, not necessarily the track you will like most.
- The seed centroid is pulled in different directions by the three seeds: Breathe contributes
  high instrumentalness, Wild Horses contributes high acousticness, and Led Zeppelin contributes
  very low acousticness. The centroid is therefore a compromise, not a single mood.
- Ten different primary artists are used. No artist repeats, and no song family repeats.
- No track is by Pink Floyd, The Rolling Stones, or Led Zeppelin. No seed track or alternate
  version of a seed song appears.

## Rating

Use `ratings_template.csv`. The rating cells are intentionally blank; this run never fills them.
