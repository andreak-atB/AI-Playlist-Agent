# Decision log — checkpoint 3 supervised run

**Run:** supervised copy (`checkpoint3-supervised`), outputs in `results/workflow/`.
**Date:** 2026-11-28.
**Status:** complete. Method approved; pool built (6,359 tracks); shortlist approved; final 10 generated, explained and validated; ratings template left empty for the user.

This log records what was approved, what the agent chose without explicit instruction, and what is still open. The original turn-1 proposal is kept verbatim in the appendix.

## 1. Fixed inputs (not reopened)

| Item | Value |
|---|---|
| Dataset | `data/raw/spotify_tracks.csv`, SHA-256 `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD`, read-only |
| Seeds | `2ctvdKmETyOzPb2GiJJT53`, `52dm9op3rbfAkc1LGXgipW`, `1SDiiE3v2z89VxC3aVRKHQ` |
| Intention | "Chill evening rock playlist." |
| Recommendations | 10 |
| Explicit tracks | Allowed, no preference |
| Seed artists | Pink Floyd, The Rolling Stones, Led Zeppelin excluded as primary artist |
| Seed songs | The three seed IDs and every version of those songs excluded, including `4M4Q3JLsUbyTkd5WHty1WB` |
| Outputs | As agreed in `RUN_INSTRUCTIONS.md` and `plan.md` |

## 2. Decisions approved by the user

### D1 — Candidate eligibility

Approved: a genre pool, because rock is stated in the intention.

- Start from the raw 114,000 rows; drop the single row with missing title/artist/album; collapse to one row per `track_id`, merging genre rows into a label list and using the maximum observed popularity.
- **Genre scope:** a track qualifies if *any* of its catalogue labels is in the core-rock set: `rock`, `alt-rock`, `hard-rock`, `psych-rock`, `punk-rock`, `punk`, `rock-n-roll`, `rockabilly`, `grunge`.
  - Excluded as not clearly rock: `british`, `indie`, `alternative`, `blues`, `folk`, `acoustic`, `singer-songwriter`, `songwriter`, `metal`, `emo`.
  - `british` is a region label, not a genre, and is not treated as rock.
  - No track is assigned an authoritative "primary genre"; all labels a track carries are reported.
- **Duration:** keep 45 s to 10 min inclusive (45,000–600,000 ms).
- **Unknown tempo:** `tempo == 0` tracks are kept, not dropped. Tempo receives weight 0 for those tracks only; the other eight features keep weight 1, and distance is renormalised by the sum of weights so an eight-feature track is not automatically closer. These tracks are flagged.
- **Duplicate entries:** different `track_id`, same normalized title + primary artist, identical duration and all nine features → collapse to one representative (smallest `track_id`); all collapsed IDs recorded.
- **Covers of seed songs:** exact title + primary artist is excluded automatically. Other same-title matches are flagged with metadata and features, and excluded by default until the user confirms they are unrelated songs.

### D2 — Musical similarity

Approved: Euclidean distance to the three-seed centroid.

- Nine features: danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo.
- Z-scored across the final candidate pool; equal weights except tempo for unknown-tempo tracks.
- Weighted Euclidean distance, renormalised by the sum of weights.
- Each pick reports distance to each individual seed and the features driving its distance.

### D3 — Playlist variety

Approved:

- Primary artist may repeat.
- No genre cap.
- At most one recording per normalized title + primary artist family; keep the version closest to the centroid.
- Seed coverage reported only, no quota.
- Tie-breaks: centroid distance (4 dp), then popularity (maximum across rows), then `track_id` ascending; the deciding criterion is recorded.
- A 15-track shortlist is shown for approval before the final 10.

## 3. Agent choices made without explicit instruction

Listed so they can be reviewed and changed:

1. Duplicate-entry representative = smallest `track_id` (popularity-neutral). Alternative: highest popularity.
2. Title normalization = Unicode NFKC, lowercase, `&` → `and`, punctuation removed, whitespace collapsed, then trailing version descriptors stripped from a fixed list (remaster, remastered, live, mix, remix, version, edit, radio edit, mono, stereo, acoustic, demo, deluxe, anniversary, take, session, instrumental, karaoke, feat., and similar). The exact list is in `src/02_build_candidate_pool.py`.
3. Popularity for a `track_id` = maximum across its rows; conflict flag recorded.
4. Feature z-scores computed over the final pool; tempo mean/SD computed over tracks with `tempo > 0` so unknown zeros do not distort the scale.
5. Flagged same-title/different-artist candidates are excluded from the pool by default and listed for review in `seed_title_match_review.csv`.
6. Duration filter is inclusive at both ends.
7. Seed artist comparison is exact on the lowercased first credit; a check confirmed the only variants in the file are `Pink Floyd`, `The Rolling Stones`, and `Led Zeppelin`, plus two `The Rolling Stones;Alok` credits whose primary artist is still The Rolling Stones.

## 4. Open before ranking

Resolved 2026-11-28: the cover is excluded, equal weights apply (no unknown-tempo track exists in the pool), and the 15-track shortlist checkpoint is kept.

1. Tempo weight for `tempo == 0` tracks: approved in principle as "less weight"; implemented as weight 0 with renormalisation. No pool track triggers it.
2. The nine-label core-rock set after seeing the actual pool size and label mix.
3. The 15-track shortlist checkpoint.

## 5. Candidate pool built (2026-11-28)

Script: `src/02_build_candidate_pool.py`. Counts: `results/workflow/candidate_pool_counts.csv`. Pool: `data/derived/checkpoint3_workflow/candidate_pool.csv`.

| Step | Before | After | Removed |
|---|---:|---:|---:|
| Drop missing title/artist/album | 114,000 | 113,999 | 1 |
| One row per `track_id` | 113,999 | 89,740 | 24,259 |
| Duration 45 s to 10 min | 89,740 | 88,915 | 825 |
| Core-rock label filter | 88,915 | 7,291 | 81,624 |
| Exclude seed primary artists | 7,291 | 7,180 | 111 |
| Exclude seed song families | 7,180 | 7,180 | 0 |
| Exclude flagged seed-title matches | 7,180 | 7,179 | 1 |
| Collapse identical duplicate entries | 7,179 | 6,359 | 820 |

Final pool: 6,359 tracks, 5,905 song families, 1,488 primary artists, 301 explicit (4.7%), durations 46,440–589,106 ms. No missing values.

Observations:

- The seed-family step removed 0 because all four seed-family recordings are by the three seed artists, already removed one step earlier. The four IDs are separately confirmed absent from the pool.
- The pool contains 0 tracks with `tempo == 0`. All 157 raw unknown-tempo rows carry non-core labels (138 are `sleep`), so the approved tempo down-weighting rule does not bind on this pool. Every pool track has a measured tempo.
- 2,283 of 6,359 tracks (35.9%) carry at least one non-core label in addition to a core-rock label. Commonest co-labels: `metal` 499, `alternative` 484, `blues` 227, `british` 204.
- 336 duplicate-entry groups collapsed, removing 820 track IDs.
- 398 song families still contain more than one distinct version (maximum 5); the "closest version" rule applies at selection.
- One flagged same-title candidate: The Flying Burrito Brothers, "Wild Horses" (`72DXNPuEoZ8DSypI8lUnKT`, album "On air 70's Hits", 378,960 ms), excluded by default. It is treated as a cover pending user confirmation.

Title normalization was fixed during this step: the first run used an ASCII-only regex, which reduced 69 non-Latin titles to empty keys and merged 67 distinct songs into shared families. The fix keeps letters and digits from any script. The bug and its detection are recorded in `mistakes.md`; no recommendations were generated.

## 6. Ranking and 15-track shortlist (2026-11-28)

User confirmations recorded before ranking:

- The Flying Burrito Brothers "Wild Horses" is a cover and stays excluded.
- Equal weights apply; the tempo rule does not bind because no pool track has `tempo == 0`.
- The 15-track shortlist checkpoint is kept.

Script: `src/03_rank_candidates.py`. Outputs: `shortlist_15.csv`, `shortlist_skipped_same_family.csv`, `distance_drivers.csv`, `sensitivity_no_instrumentalness.csv` (diagnostic only), and `data/derived/checkpoint3_workflow/ranked_candidates.csv`.

Results: 6,359 tracks ranked; shortlist of 15 from 15 distinct song families; 1 lower-ranked version of "Seasons" (Chris Cornell) skipped because a closer version was already taken; 13 distinct primary artists; 0 unknown-tempo tracks.

Shortlist means against the seed centroid: energy 0.421 vs 0.375; valence 0.227 vs 0.240; acousticness 0.239 vs 0.359; instrumentalness 0.178 vs 0.270; tempo 135.0 vs 128.7 BPM; loudness −10.93 vs −10.87 dB. All 15 are non-explicit.

Diagnostics recorded, not used to change the approved method:

- Mean share of squared distance across the shortlist: instrumentalness 26.1%, acousticness 21.0%, tempo 12.3%, energy 11.0%, danceability 10.9%, valence 6.7%, liveness 6.1%, loudness 5.8%, speechiness 0.2%.
- Instrumentalness is inflated by the Breathe seed: 0.728 against a pool mean of 0.040 (z = +4.85). A diagnostic ranking without instrumentalness overlaps the approved shortlist in 3 of 15 places, and "Soldier of Fortune" would rank first. This is a post-hoc diagnostic only; the approved equal-weight method produced the shortlist.
- Seed coverage: 14 shortlisted tracks are nearest to the Led Zeppelin seed, 1 to Wild Horses, 0 to Breathe.
- Three shortlisted tracks are The Beatles, all from Abbey Road: "I Want You (She's So Heavy)", "You Never Give Me Your Money", "Come Together".

No playlist has been selected. The final 10 will be drawn from the approved shortlist.

## 7. Final playlist (2026-11-30)

The user replied "proceed" after the shortlist was presented. This is recorded as approval of the shortlist as presented, so the final 10 are its top 10. Script: `src/04_select_playlist.py`; explanations in `explanations.md`; validation in `src/05_validate_and_export.py`.

| Rank | Track | Artist | Labels | Distance | Nearest seed |
|---:|---|---|---|---:|---|
| 1 | Nutshell | Alice In Chains | alt-rock, grunge, hard-rock, metal | 0.352319 | Led Zeppelin |
| 2 | I'd Love to Change the World - 2004 Remaster | Ten Years After | blues, british, hard-rock, psych-rock | 0.430077 | Led Zeppelin |
| 3 | Present Tense | Pearl Jam | grunge | 0.439038 | Led Zeppelin |
| 4 | Sailing | Rod Stewart | rock | 0.459503 | Led Zeppelin |
| 5 | Exit Music (For A Film) | Radiohead | alt-rock | 0.537951 | Led Zeppelin |
| 6 | Que Hago en Manila? | Virus | punk-rock | 0.550368 | Led Zeppelin |
| 7 | Seasons | Chris Cornell | grunge | 0.556653 | Led Zeppelin |
| 8 | She's Gone | STEELHEART | hard-rock, metal | 0.560433 | Led Zeppelin |
| 9 | Blow Up The Outside World | Soundgarden | grunge | 0.587518 | Led Zeppelin |
| 10 | I Want You (She's So Heavy) - Remastered 2009 | The Beatles | british, psych-rock | 0.590849 | Led Zeppelin |

- 10 distinct primary artists, no repeated artist, all non-explicit.
- All 10 are nearest to the Led Zeppelin seed; seed coverage is reported, not constrained.
- Validation: 154 checks, 0 failed; 220 explanation claims, 220 passed. See `checks.csv` and `explanation_claims.csv`.
- No genre cap or artist cap was applied. Four tracks carry a `grunge` label; one is The Beatles.

## 8. Appendix — original proposal, turn 1, verbatim

## 1. Files read and what this turn is

Read: `AGENTS.md`, `plan.md` (including "Pilot amendment: checkpoint 3"), `RUN_INSTRUCTIONS.md`, `data/README.md`, `results/checkpoint3_seed_confirmation.csv`.

I also listed the 114 `track_genre` labels in `data/raw/spotify_tracks.csv` (read-only, one query) so the genre-scope decision below names real labels. That is the only data query this turn.

I did **not** read `checkpoint3-autonomous`, `checkpoint3-baseline`, or `my-analysis`. I did **not** generate recommendations and did **not** write recommendation code. This turn is logged in `logs/model_calls.jsonl`.

## 2. Fixed inputs and restrictions I will follow

| Item | Value I will use |
|---|---|
| Dataset | `data/raw/spotify_tracks.csv`, SHA-256 `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD`, read-only |
| Seed 1 | Pink Floyd — "Breathe (In the Air)", `2ctvdKmETyOzPb2GiJJT53` |
| Seed 2 | The Rolling Stones — "Wild Horses - 2009 Mix", `52dm9op3rbfAkc1LGXgipW` (version A) |
| Seed 3 | Led Zeppelin — "Since I've Been Loving You - Remaster", `1SDiiE3v2z89VxC3aVRKHQ` |
| Intention | "Chill evening rock playlist." |
| Playlist length | 10 tracks |
| Explicit tracks | Allowed (no clean-only filter, no explicit preference) |
| Excluded artists | Any track whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin (first credit before `;`, case-insensitive) |
| Excluded songs | The three seed `track_id`s, every alternate recording/version of those songs by the seed artists (including `4M4Q3JLsUbyTkd5WHty1WB`, Wild Horses version B), and — if you approve D9 — any cover of a seed song by any artist |
| Output folder | `results/workflow/` only |
| Randomness | Seed 42 recorded; the proposed method is deterministic and uses no sampling |

Seed features from `results/checkpoint3_seed_confirmation.csv` (no new numbers invented):

| Feature | Breathe | Wild Horses | Since I've Been Loving You | Mean |
|---|---:|---:|---:|---:|
| danceability | 0.431 | 0.432 | 0.393 | 0.419 |
| energy | 0.373 | 0.389 | 0.364 | 0.375 |
| loudness (dB) | −15.142 | −6.517 | −10.945 | −10.868 |
| speechiness | 0.0346 | 0.0255 | 0.0345 | 0.0315 |
| acousticness | 0.389 | 0.687 | 0.0021 | 0.359 |
| instrumentalness | 0.728 | 0.0107 | 0.0703 | 0.270 |
| liveness | 0.143 | 0.0788 | 0.121 | 0.114 |
| valence | 0.253 | 0.158 | 0.308 | 0.240 |
| tempo (BPM) | 128.153 | 139.506 | 118.566 | 128.742 |

One thing to flag up front: the seeds agree on low energy (0.36–0.39) and low valence (0.16–0.31) but disagree strongly on acousticness (0.002 to 0.687). The centroid sits between a fully electric and a strongly acoustic texture, so a centroid ranking will return a mix of both. I will report each pick's distance to each individual seed as a diagnostic rather than pretending the centroid describes all three equally well.

## 3. Proposed method

**Stage 0 — verify inputs before anything else.** Re-hash the raw file and stop if it does not match the expected SHA-256. Re-read the three seeds by `track_id` and assert title, artist, duration and the nine features match the confirmation CSV. Stop on any mismatch; no substitution.

**Stage 1 — candidate pool.** Every step prints and saves rows before, rows after, rows removed, and the reason (saved to `candidate_pool_counts.csv`).

1. Read raw file: 114,000 rows.
2. Drop the row with missing `track_name`/`artists`/`album_name` (`1kR4gIb7nGxHPI3D2ifs59`): 114,000 → 113,999.
3. Collapse to one row per `track_id`: 113,999 → 89,740. Genre rows become a list; `popularity` = maximum observed value, with a conflict flag for the 720 conflicting IDs; all other track-level fields are constant per ID per `data/README.md`.
4. Drop `tempo == 0` as unknown (D3).
5. Apply the duration window (D4).
6. Apply the genre scope (D1).
7. Exclude the three seed primary artists (D-independent, fixed).
8. Exclude seed song families: normalized title + primary artist, which removes the three seed IDs and the Wild Horses alternate `4M4Q3JLsUbyTkd5WHty1WB`.
9. Exclude remaining covers of seed songs by other artists, if D9 is approved.
10. Collapse duplicate entries: different `track_id`, same family, identical duration and all nine features. Keep one representative per D7.

The final pool size is not guessed here; the script computes it and the counts file records it.

**Title normalization** (fixed, documented in `method.md` and in the script): Unicode NFKC, lowercase, `&` → `and`, punctuation removed, whitespace collapsed, then trailing version descriptors stripped from a closed list — remaster, remastered, live, mix, remix, version, edit, radio edit, mono, stereo, acoustic, demo, deluxe, anniversary, take, session, instrumental, karaoke, feat., from the soundtrack of, and the like. This is what lets "Wild Horses - 2009 Mix" and "Wild Horses" land in one family. The exact list is written into the code so the grouping is reproducible.

**Stage 2 — feature scaling.** The nine plan features: danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo. Z-scores (mean 0, SD 1) computed over the final candidate pool, saved as `feature_scaling.csv`. Equal weights (D5). Key, mode, time_signature and duration are not ranking features; duration is only a filter.

**Stage 3 — similarity.** Euclidean distance to the three-seed centroid in the standardized 9-D space. For each candidate I also record distance to each seed and the nearest seed, but ranking uses the centroid distance (D6). No popularity weighting, no genre weighting inside the distance.

**Stage 4 — selection with diversity constraints.** Walk the ranked list and accept a track only if it satisfies: no repeated primary artist (D10); at most 3 tracks per primary genre label (D11); at most one recording per song family (D8); and the rock-core quota of D1. If the rock-core quota is not met after the greedy pass, the lowest-ranked non-rock-core picks are swapped for the highest-ranked unused rock-core candidates and the constraints are re-checked. Every swap is recorded in `decision_log.md` and `checks.csv`.

**Stage 5 — tie-breaks.** (1) centroid distance rounded to 4 decimals, ascending; (2) popularity descending (max value across the ID's rows); (3) `track_id` ascending. A `tie_break_used` column records when a later criterion decided a place.

**Stage 6 — explanations.** One block per pick in `explanations.md`, plus machine-checkable rows in `explanation_claims.csv`. Each block has four parts, kept visibly separate:
- measured: the pick's values for the 2–3 features closest to and furthest from the centroid, with the centroid value and the z-score;
- measured: nearest seed and distance, plus distance to the other two seeds;
- measured: genre label, duration, explicit flag, popularity (labelled as a platform score, not a musical property);
- interpretation: one sentence of mood/context language, explicitly prefixed "Interpretation:", never presented as a measurement.

Template (placeholder values, not a real pick):

> Rank 4 — <title> — <artist>. Energy 0.31 vs seed centroid 0.375 (z = −0.42, below); acousticness 0.61 vs 0.359 (z = +0.9, above); tempo 122.4 vs 128.7 BPM. Nearest seed: Wild Horses (d = 0.88); Breathe 1.31; Since I've Been Loving You 1.44. Genre: folk; 4:12; explicit: False; popularity 41. Interpretation: reads as a quiet, mostly acoustic track.

**Stage 7 — validate before showing anything.** A separate script re-derives every claim from `recommendations.csv` and `feature_scaling.csv` and writes `checks.csv` and `explanation_claims.csv`. Membership, seed exclusion (all four seed-family IDs), artist exclusion, count = 10, unique IDs, unique primary artists, one version per family, explicit flags, genre eligibility, duration window, and claim accuracy are each pass/fail with the evidence value. If any check fails, I show the failure instead of the playlist.

## 4. Material decisions needing your approval

| # | Decision | My recommendation | Alternative |
|---|---|---|---|
| D1 | Genre scope for "rock" | Candidate pool limited to a documented rock-family list: core = rock, alt-rock, hard-rock, psych-rock, punk-rock, punk, rock-n-roll, rockabilly, grunge, british, indie, alternative; adjacent = blues, folk, singer-songwriter, songwriter, acoustic. Final 10 must contain at least 6 core tracks. | (a) core only; (b) no genre filter at all, pure feature ranking (the main plan's default) |
| D2 | Popularity | Tie-break only, after distance; max value across an ID's rows; never a ranking feature | No popularity at all, ties broken by `track_id` only |
| D3 | `tempo == 0` (157 raw rows) | Drop from the pool as unknown; log the count | Median-impute the pool and flag the track |
| D4 | Duration window | Keep 45 s to 10 min; drops interludes and 20-minute-plus tracks | No duration filter |
| D5 | Scaling / weights | Z-scores over the pool, equal weights on the nine features | Robust median/IQR scaling; or upweight energy, acousticness, tempo, valence for "chill" |
| D6 | Similarity | Euclidean distance to the seed centroid, with per-seed distances reported | Mean distance to the three seeds; or nearest-seed distance |
| D7 | Duplicate entries (identical duration + features) | Collapse to one representative: smallest `track_id`; record all IDs in `checks.csv` | Keep the highest-popularity ID |
| D8 | Distinct versions of non-seed songs | At most one version per song family in the final 10; keep the version closer to the centroid; record the excluded one | Allow both versions in one playlist |
| D9 | Covers of seed songs by other artists | Exclude any track whose normalized title matches a seed title, any artist (spirit of "no alternate version of a seed song") | Only exclude the exact title + primary-artist families |
| D10 | Repeated primary artist | Not allowed; all 10 artists distinct | Allow repeats |
| D11 | Genre cap | At most 3 tracks per primary genre label | No cap |
| D12 | Explicit tracks | Allowed with no ranking effect; flag them in the output | Prefer non-explicit when distances tie |
| D13 | Intermediate checkpoint | Yes: show a 15-track shortlist for your approval before the final 10 | Go straight to the final 10 |
| D14 | Coverage of the three seeds | Report only (nearest-seed counts); no forced quota | Require at least 2 picks nearest to each seed |

D1 and D9 are the two that most change what you will see. If you want the main plan's literal method preserved, choose D1(b) and D9(alternative).

## 5. Files I will produce

In `results/workflow/`:

| File | Contents | Produced by |
|---|---|---|
| `recommendations.csv` | rank, `track_id`, title, artists, primary artist, album, genre label, explicit, duration, popularity used, the nine feature values, z-scores, centroid distance, distance to each seed, nearest seed, tie-break note | `04_select_playlist.py` |
| `method.md` | plain-English method actually used, including normalization list and approved decisions | me, checked against the scripts |
| `checks.csv` | one row per verification with expected, observed, pass/fail and evidence | `05_validate_and_export.py` |
| `decision_log.md` | every choice, its reason, and whether you approved or revised it | me |
| `run_metadata.md` | model, settings, commands, script paths, file hashes, Python/pandas versions, raw SHA-256 at start and end | me, from script output |
| `instructions.md` | the exact task text for this run | me |
| `ratings_template.csv` | empty rating sheet: `track_order`, `track_id`, `track_name`, `artists`, `fit_1_5`, `keep_yes_no`, `comments` | `05_validate_and_export.py` |
| `explanations.md` | the 10 explanation blocks | me, validated by `05` |
| `explanation_claims.csv` | each numeric claim, its stated value, the recomputed value, and pass/fail | `05_validate_and_export.py` |
| `candidate_pool_counts.csv` | every filter step: before, after, removed, reason | `02_build_candidate_pool.py` |
| `feature_scaling.csv` | pool mean and SD for each of the nine features | `02_build_candidate_pool.py` |
| `shortlist_15.csv` | the 15-track shortlist (only if D13 is approved) | `03_rank_candidates.py` |
| `code/` | copies of the four scripts plus `SHA256SUMS.txt` | me, at export |

Code lives in `src/`, numbered after the existing scripts:

- `src/02_build_candidate_pool.py`
- `src/03_rank_candidates.py`
- `src/04_select_playlist.py`
- `src/05_validate_and_export.py`

Intermediate derived files go to `data/derived/checkpoint3_workflow/` (candidate pool, ranked candidates), never to `data/raw/`. Nothing is shared with the autonomous run.

## 6. Approval

Please reply with either "approved" or the decision numbers you want changed (for example "D1(b), D9 alternative, D13 no").

Two specific questions:
1. D1 — is the rock-family pool plus a 6-of-10 core quota right, or do you want the literal no-genre-filter method?
2. D9 — should covers of the three seed songs by other artists be excluded too?

After approval I will write `decision_log.md` with your decisions, then build the pool and show you the shortlist (if D13) before the final 10. I will not generate recommendations until you approve.

Logged this turn to `logs/model_calls.jsonl` (1 entry: timestamp, model, script, purpose, full prompt, full output).
