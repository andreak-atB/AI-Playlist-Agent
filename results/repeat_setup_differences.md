# Differences from the original autonomous run

This folder is a clean copy for a fresh-session repeat of the checkpoint 3 autonomous run. It exists
so the repeat can answer the same question without seeing the earlier method, outputs, ratings, or
findings.

This document is kept in the main project, not in the clean copy, so the repeat session does not see
it. Prepared 2026-12-02 in the main project session. The repeat ran in this copy on 2026-12-02; its outputs are imported into `results/repeat/` and compared in `results/repeat_report.md`.

## What is included

| File | SHA-256 | Why |
|---|---|---|
| `data/raw/spotify_tracks.csv` | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` | The dataset, identical to the original |
| `data/README.md` | copied from the main project | Column meanings, duplicate rules, known data limits |
| `results/checkpoint3_seed_confirmation.csv` | `98DCB05E1146B8FAA4512B0AD2B5A35C2B25B2D71A91D0EA4D9D030C0D875792` | The three confirmed seeds and the alternate-version note |
| `TASK.md` | this folder | The task, with the original constraint wording |
| `src/00_dataset_profile.py`, `src/01_data_readme_checks.py` | copied from the main project | Data profiling only, no recommendations. The original autonomous copy contained them, and `data/README.md` refers to them |
| `results/00_*.csv`, `results/00_first_data_report.md`, `results/01_data_readme_checks.csv` | copied from the main project | The tables `data/README.md` cites, plus the first data report |
| `pyproject.toml`, `uv.lock`, `.python-version`, `src/my_analysis/__init__.py` | copied from the main project | Same Python and package versions; the package stub is needed by the build backend |
| `README.md` | this folder | A neutral index of the folder, so the project metadata can build |

Empty folders: `results/autonomous/` for the outputs and `logs/` for the model-call log. The run adds
its own scripts under `src/` at `02_`. `.venv` was created by `uv sync` during preparation, so the
environment is ready; running `uv sync` again is harmless.

## What is excluded, and why

| Excluded | Reason |
|---|---|
| `results/workflow/` and `results/autonomous/` from the main project | Prior recommendations, methods, decision logs, explanations, checks |
| `results/checkpoint3_*.csv`, `results/final_analysis.md`, `results/verification_record.md` | Comparisons, ratings summary, findings |
| Both `ratings_template.csv` files with filled ratings | The author's judgements |
| `plan.md`, `AGENTS.md`, `RUN_INSTRUCTIONS.md` | Design, method decisions, and status that would influence the answer |
| `mistakes.md`, `requirements.md`, `README.md` | Later findings and process notes |
| `src/02_*` and the comparison script | Recommendation and comparison code |
| `.git`, `.venv` | Not part of the task |

Nothing in this folder can reveal what the earlier runs chose.

## Instruction substitutions

The task constraints are kept as written. Only references to files that are not present were
changed, and each change is listed here.

| Original wording | In `TASK.md` | Reason |
|---|---|---|
| "read `AGENTS.md`, `plan.md` (especially 'Pilot amendment: checkpoint 3'), `RUN_INSTRUCTIONS.md`, `data/README.md`, and `results/checkpoint3_seed_confirmation.csv`" | "read `data/README.md` and `results/checkpoint3_seed_confirmation.csv`" | The other three files contain the design, prior decisions, and status |
| "Log model calls to `logs/model_calls.jsonl` as `AGENTS.md` requires" | The required fields are spelled out in `TASK.md` | `AGENTS.md` is not present |
| "The existing scripts are `00_dataset_profile.py` and `01_data_readme_checks.py`, so recommendation scripts start at `02_`" | "starting at `02_`" | The 00 and 01 scripts are not present; the number is kept only so the file naming matches the original run |
| "Do not read `checkpoint3-supervised`, `checkpoint3-baseline`, or the original `my-analysis` folder" | "Do not read or search any folder outside this one" | Those folders are not beside this copy, and naming them would point at where they are |
| Output path `results/autonomous/` | Unchanged | Same instruction |
| Restrictions, seeds, intention, 10-track requirement | Unchanged, word for word | These define the question |

Deliberately not resolved: what counts as "every alternate recording or version of those songs."
The original wording is ambiguous about covers by other artists. The repeat is given the same
ambiguous wording, and the point of the exercise is to see what a fresh session does with it, not to
settle it in advance.

## Environment and model

| Item | Original run | This repeat |
|---|---|---|
| Date | 2026-11-28 to 2026-12-01 | From 2026-12-02 |
| Session | Its own session | A new session, no shared context |
| Model | DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`) | Same model requested |
| Harness | OpenCode | OpenCode; record the version reported |
| Python | 3.15.2 | 3.15.2, verified after `uv sync` in the clean copy |
| pandas | 3.1.1 | 3.1.1, verified after `uv sync` in the clean copy |
| OS | Windows | Same machine |

**Model-version uncertainty.** The free endpoint is addressed by a model name, not a pinned
checkpoint. The provider may serve a different underlying version than it did in late November. This
cannot be verified from the harness. Record the identifier the harness reports in
`results/autonomous/run_metadata.md`, and state that the underlying version is unknown. A difference
in output therefore cannot be attributed to the session alone.

**Environment uncertainty.** `uv sync` resolves from the copied lockfile, so package versions should
match. If the resolution differs, record the actual versions.

## Rules for the run

- Work only inside this folder.
- Do not read, search, or compare against any other folder on this machine.
- Do not create a comparison with earlier playlists; there are none here to compare with.
- Do not fill in ratings; the author is not rating this repeat.

## After the run

The main project session will copy the repeat's outputs into the main repository under
`results/repeat/`, then compare track overlap, method choices, and restriction compliance against the
two original runs.

That comparison is a consistency check, not a judgement of recommendation quality, because no new
ratings are collected.
