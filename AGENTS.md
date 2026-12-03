# Standing instructions

This repository is a data analysis project. Follow these rules every session.

## Layout

- `data/raw/` — the dataset exactly as given. Read-only: never edit, move, overwrite, or "clean" files here.
- `data/derived/` — everything the code produces from the raw data. Safe to regenerate.
- `src/` — the code, with scripts numbered in execution order (`01_...`, `02_...`).
- `results/` — every table and figure, each produced by exactly one script.
- `logs/` — model call logs, stored separately from analysis outputs.
- `plan.md` — the question, the theory, and the test to run.
- `mistakes.md` — a log of things that went wrong and how they were caught.

## Checkpoint 3 (active)

For checkpoint 3, the pilot amendment in `plan.md` takes precedence over any conflicting requirement in this file or in the main plan. Its fixed inputs and restrictions are binding: exactly the three confirmed seed `track_id`s; explicit tracks allowed; no recommendation whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin; and no seed song or alternate version of a seed song.

- The supervised run writes only to `results/workflow/`.
- The autonomous run writes only to `results/autonomous/`.
- Neither run may read the other run's output folder.
- Do not build shared recommendation scripts before the runs.

## Non-negotiable rules

1. **Never modify anything in `data/raw/`.** Read it only. All cleaning and transformation must happen in code that writes to `data/derived/`.
2. **Log every row-count change.** After every filter, merge, or drop, print the number of rows before and after, and state the reason.
3. **Every number must be traceable.** Every number in a write-up must come from a file in `results/`. Name the script that produced it.
4. **Follow `plan.md`.** Ask before changing anything in it. List every analysis choice you make.
5. **Fix random seeds.** Set and record a seed for any randomness so every run is reproducible.
6. **Log every model call.** Append one JSON object per line to `logs/model_calls.jsonl` containing the prompt, the output, and the model name. Also include the timestamp, script, and purpose so performance can be evaluated separately from analysis outputs.
7. **No causal claims unless the design supports them.** If you are not sure, say "I am not sure."
8. **Record mistakes.** When something goes wrong, add it to `mistakes.md`: what happened, how it was found, and what prevents a repeat.

## Working rules

1. Read `plan.md` before writing code.
2. Name scripts in run order (`01_...`, `02_...`) and make each one reproducible from a clean checkout.
3. Use relative paths rooted at the project directory so scripts run the same way everywhere.
4. Keep outputs in `results/` and keep generated files out of version control unless they are small and intentional.
5. State the script and input files alongside results.

## Data

- Read `data/README.md` before analysing the dataset or generating recommendations; it defines columns, units, duplicate/version rules, and known data-quality limits.
- `data/raw/spotify_tracks.csv` — Spotify tracks dataset: 114,000 rows, 20 data columns plus an unnamed index column, 114 genres (1,000 rows each).
- SHA-256: `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD`
- The file is read-only. Known issues to handle in code, not by editing the CSV: 1 missing value each in `artists`, `album_name`, and `track_name`; 24,259 duplicate `track_id` values across genres.

## Environment

This project uses `uv`.

- Install/sync: `uv sync`
- Run a script: `uv run python src/<script>.py`
- Add a dependency: `uv add <package>`
