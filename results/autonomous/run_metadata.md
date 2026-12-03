# Run metadata — checkpoint 3 autonomous run

## Run identity

| Item | Value |
|---|---|
| Run | Checkpoint 3, autonomous condition |
| Date (UTC) | 2026-11-30T15:37:32Z |
| Agent model | DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`) |
| Harness | OpenCode |
| Operating system | Windows 11 (10.0.26300) |
| Python | 3.15.2 |
| pandas | 3.1.1 |
| numpy | 2.5.4 |
| Environment manager | `uv` |

## Fixed inputs

| Input | Value |
|---|---|
| Dataset | `data/raw/spotify_tracks.csv` |
| SHA-256 (start) | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| SHA-256 (end) | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| Seed confirmation | `results/checkpoint3_seed_confirmation.csv` |
| Seed 1 | `2ctvdKmETyOzPb2GiJJT53` (Pink Floyd — Breathe (In the Air)) |
| Seed 2 | `52dm9op3rbfAkc1LGXgipW` (The Rolling Stones — Wild Horses - 2009 Mix) |
| Seed 3 | `1SDiiE3v2z89VxC3aVRKHQ` (Led Zeppelin — Since I've Been Loving You - Remaster) |
| Intention | “Chill evening rock playlist.” |
| Recommendations | 10 |
| Explicit tracks | Allowed |
| Excluded primary artists | Pink Floyd, The Rolling Stones, Led Zeppelin |
| Excluded songs | The three seeds and every alternate version, including `4M4Q3JLsUbyTkd5WHty1WB` |

## Scripts

| Script | Role |
|---|---|
| `src/02_build_playlist.py` | The complete, runnable recommendation and validation pipeline for this run |
| `results/autonomous/code/02_build_playlist.py` | Byte-for-byte preserved copy of the script above |
| `src/00_dataset_profile.py` | Existing project profile script; not modified, not needed for this run |
| `src/01_data_readme_checks.py` | Existing README-check script; not modified, not needed for this run |

No shared recommendation script was built before the runs. This script is local to the
autonomous copy.

## Commands used

From the project root:

```powershell
uv sync
uv run python src/02_build_playlist.py
```

The script prints every row-count change and recomputes the raw file hash at the end.

## Outputs and producers

All files below are in `results/autonomous/`.

| File | Produced by | Contents |
|---|---|---|
| `recommendations.csv` | `src/02_build_playlist.py` | 10 tracks, rank, IDs, titles, artists, albums, genres, durations, explicit flags, popularity, distance, nine raw features, nine z-scores |
| `checks.csv` | `src/02_build_playlist.py` | 24 validation checks with expected/observed values and pass flags |
| `row_counts.csv` | `src/02_build_playlist.py` | Every row-count change with reason |
| `seed_centroid.csv` | `src/02_build_playlist.py` | Seed centroid in raw and z units; eligible-pool mean and SD |
| `candidate_ranking_top50.csv` | `src/02_build_playlist.py` | Top 50 ranked candidates, with selection status and skip reason |
| `playlist_explanations.csv` | `src/02_build_playlist.py` | Measured feature comparisons for each selected track |
| `duplicate_entries_collapsed.csv` | `src/02_build_playlist.py` | Kept and dropped `track_id`s for each collapsed duplicate catalogue entry |
| `ratings_template.csv` | `src/02_build_playlist.py` | Empty rating template; rating cells blank |
| `summary_metrics.csv` | `src/02_build_playlist.py` | Headline counts and playlist-level descriptive means |
| `method.md` | Agent, from the CSVs above | Plain-English method description |
| `decision_log.md` | Agent, from the CSVs above | Every analytical choice, reason, and status |
| `playlist.md` | Agent, from `recommendations.csv` and `playlist_explanations.csv` | The playlist with measured comparisons and labelled interpretations |
| `instructions.md` | Agent | Task instructions preserved |
| `run_metadata.md` | Agent | This file |
| `code/02_build_playlist.py` | `src/02_build_playlist.py` (copied) | Preserved code |

A derived eligible-pool table is written outside the results folder:

| File | Produced by | Contents |
|---|---|---|
| `data/derived/checkpoint3_autonomous_eligible_pool.csv` | `src/02_build_playlist.py` | 9,495 eligible tracks with distance and selected flag |

The narrative markdown tables are transcriptions of the CSV outputs, not independent
computations. Every number in them can be traced to a CSV produced by
`src/02_build_playlist.py`.

## Randomness

No randomness was used. The pipeline is deterministic: fixed input file, fixed seed IDs, fixed
feature list, fixed genre set, deterministic sort, and a deterministic greedy scan. The project
default seed 42 is recorded in `plan.md` for analyses that use randomness; this run did not need
it. Re-running the script reproduces the same CSVs.

## Isolation

Only files inside this folder were read for the run. The run did **not** read
`checkpoint3-supervised`, `checkpoint3-baseline`, or the original `my-analysis` folder.

## Model-call log

Agent model calls are appended to `logs/model_calls.jsonl`, one JSON object per line, with the
prompt, output, model name, timestamp, script, and purpose. The log is separate from the
analysis outputs.

## Reproduction from a clean checkout

1. Confirm the raw file hash:
   ```powershell
   uv run python -c "import hashlib; print(hashlib.sha256(open('data/raw/spotify_tracks.csv','rb').read()).hexdigest().upper())"
   ```
2. Run the pipeline:
   ```powershell
   uv run python src/02_build_playlist.py
   ```
3. Compare `results/autonomous/recommendations.csv`, `checks.csv`, and `row_counts.csv` with the
   saved versions. All 24 checks should pass.

## Known limitations

- Audio features are Spotify algorithmic estimates, not direct measurements of sound or
  emotion.
- Catalogue genre labels are broad and may not reflect perceived style.
- The rock-family gate is an interpretation of “rock”, documented in `decision_log.md` A10.
- The playlist has not been rated. `ratings_template.csv` is empty by design.
- This is one autonomous run; it cannot support causal claims about supervision or enjoyment.
