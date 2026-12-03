# Run metadata

## Run identity

| Item | Value |
|---|---|
| Task | Build, explain and validate a 10-track chill-evening-rock playlist from three confirmed seed recordings |
| Date | 2026-12-02 (UTC) |
| Working folder | `C:\Users\USER\Documents\Codex\2026-11-05\uv-init-my-analysis\repeat-2026-12-02` |
| Model reported by the harness | **DeepSeek V4.1 Flash Free** |
| Provider ID | `opencode` |
| Model ID | `deepseek-v4.1-flash-free` |
| Model-call log | `logs/model_calls.jsonl` (4 records) |
| External network / API calls | None. The recorded calls are the harness model's in-session analytical decisions. |

## Commands run

Run from the working folder, in this order:

```powershell
uv run python src/02_build_playlist.py
uv run python src/05_environment_report.py
uv run python src/04_write_model_call_log.py
uv run python src/03_validate_playlist.py
```

Environment checks:

```powershell
uv --version
uv run python -c "import sys, pandas, numpy, scipy; print(sys.version); print('pandas', pandas.__version__); print('numpy', numpy.__version__); print('scipy', scipy.__version__)"
Get-FileHash data\raw\spotify_tracks.csv -Algorithm SHA256
```

The analysis was developed with temporary exploration scripts (`tmp_explore*.py`,
`tmp_proto*.py`) that inspected the catalogue, tested two scaling methods, and checked the
seed-adjacent tracks. They were deleted after the pipeline stabilised and are **not** part of
the reproducible result; the permanent code is the five scripts listed below.

## Software environment

Captured in `results/autonomous/environment.json` by `src/05_environment_report.py`.

| Item | Version |
|---|---|
| Python | 3.15.2 (main, Oct 26 2026, 14:23:21) [MSC v.1951 64 bit (AMD64)] |
| uv | 0.13.7 (316c827e0 2026-11-03 x86_64-pc-windows-msvc) |
| pandas | 3.1.1 |
| numpy | 2.5.4 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| statsmodels | 0.15.0 |
| Platform | Windows-11-10.0.26300-SP0 |
| Virtual environment | `.venv` in the working folder |

## Code paths

| Script | Purpose |
|---|---|
| `src/02_build_playlist.py` | Clean the catalogue, apply restrictions and guardrails, score candidates, select the 10 tracks, and write the playlist, config, audit tables and blank rating template. |
| `src/03_validate_playlist.py` | Independently re-read the raw data and validate membership, exact features, seed/version exclusion, duplicates, restrictions, guardrails, z-scores, blank ratings and the log schema. |
| `src/04_write_model_call_log.py` | Write `logs/model_calls.jsonl` with prompt, output, model, timestamp, script and purpose for each recorded decision. |
| `src/05_environment_report.py` | Write `results/autonomous/environment.json`. |

Earlier project scripts `src/00_dataset_profile.py` and `src/01_data_readme_checks.py` were
read for context but not modified.

## Output hashes (SHA-256)

| File | SHA-256 |
|---|---|
| `data/raw/spotify_tracks.csv` (input, unchanged) | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| `results/autonomous/playlist.csv` | `9E4B8FE139F3CE4002B3F0457427A5FA85F3FD18310439C3AE33EF22620BCC92` |
| `results/autonomous/ratings_template.csv` | `BDAD6491EADCF2755DB23E3C9635F3EEB5E2B4AA46F5D22DDD30154292C02BF7` |
| `src/02_build_playlist.py` | `AE462F28CC37143F8FBB18B7E3D48A4CED99CDAD34D50E8E21931C3527309806` |
| `src/03_validate_playlist.py` | `3223727D5EA112F0756F1C0781AECF704E2ED23A194FE4C10A16370A65DD9F6D` |
| `src/04_write_model_call_log.py` | `4E812E17B48B462FCDD8390D93940B2B47B0B6A009405DCC94AB0F2DFC58BD72` |
| `src/05_environment_report.py` | `029AD3455180950CBF116B37D08D1BC67E199A7E3F5618792D05A47F1E56A98C` |

The raw-file hash matches the SHA-256 recorded in `data/README.md`, confirming the input was
not modified. `ratings_template.csv` is deliberately blank; its hash is recorded only so the
blank state can be checked.

## Validation outcome

`uv run python src/03_validate_playlist.py` → **29 checks, all PASS** (see
`results/autonomous/validation_report.md` and `validation_checks.csv`). The checks cover:

- dataset membership and exact metadata/feature agreement with the raw file;
- exclusion of the three seeds and all five raw recordings of the three seed songs,
  including the checkpoint's alternate `4M4Q3JLsUbyTkd5WHty1WB`;
- duplicate handling at the `track_id`, song-key and audio-signature levels;
- the primary-artist restriction and the full-credit check;
- genre eligibility, chill guardrails, and no holiday titles;
- reproduction of the stored z-scores from the eligible pool;
- the blank rating template and the model-call log schema.

## Notes

- No earlier runs, playlists, ratings or comparisons were read; the folder contained only
  the inputs, the project's `00_`/`01_` scripts and their results, and `TASK.md`.
- All analytical choices are documented in `results/autonomous/decision_log.md` and marked
  as independent, with no user approval requested or used.
- Ratings are left blank on purpose; none were generated.
