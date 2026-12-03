# Playlist recommendation agent: supervised versus autonomous

A personal case study of an AI agent building a 10-track playlist from three seed songs in a Spotify tracks dataset. The same task was run twice from identical starting conditions: once with the user approving each stage (supervised), and once with the agent deciding alone (autonomous). The user rated both playlists.

The comparison is descriptive: the two ten-track playlists were rated by one listener (20 ratings). The ratings are a subjective single-listener benchmark whose results cannot be generalised beyond this listener and task, and the comparison does not isolate a causal effect of supervision.

**Headline:** supervised mean fit 4.4 with 8 of 10 kept; autonomous mean fit 3.5 with 4 of 10 kept. The five tracks recommended by both runs were rated identically, so the difference sits in the five tracks unique to each run.

A third, fresh-session run with the same seeds and constraints produced a different ten: 3 of 10 shared with the autonomous playlist, 1 of 10 with the supervised. That is a consistency check on overlap, method choices, and restriction compliance, not a quality comparison — the repeat was not rated. The context files and the possible model version differed, so the result does not isolate fresh-session randomness.

## Where each part is

| Part | File |
|---|---|
| Analysis | `results/final_analysis.md` |
| Error analysis | `mistakes.md` |
| One-page reflection | `reflection.md` and `reflection.pdf` (final, author-approved 2026-12-03; 512 words in five paragraphs, one A4 page) |
| Verification record | `results/verification_record.md` |
| Independent rating worksheet | `results/checkpoint4_verification_worksheet.csv` |
| Reproduction hashes | `results/checkpoint4_reproduction_hashes.csv` |
| Repeat setup record | `results/repeat_setup_differences.md` |
| Repeat task as given | [`results/repeat/TASK.md`](results/repeat/TASK.md) — exact copy; SHA-256 `9CA362184FF59F37C81645DC2E677D7572BD2C321297CBC007E5528799A92645` |
| Repeat check (fresh session) | `results/repeat_report.md` |
| Repeat model-call log provenance | `logs/repeat_model_calls_README.md` |
| Requirements reconciliation | `requirements.md` |
| Plan and design | `plan.md` |
| Agent instructions | `AGENTS.md` |
| Data documentation | `data/README.md` |

## Repository structure

```
my-analysis/
├── AGENTS.md                  standing instructions for the agent
├── plan.md                    question, theory, design, pilot amendment
├── requirements.md            course requirements versus our choices
├── mistakes.md                error-analysis document
├── reflection.md              one-page reflection (Markdown source)
├── reflection.pdf             one-page reflection (PDF)
├── README.md                  this file
├── data/
│   ├── README.md              dataset documentation, provenance, licence status
│   ├── raw/                   provided dataset, never edited
│   └── derived/               regenerable intermediate files
├── src/                       analysis code, numbered in run order
├── results/
│   ├── final_analysis.md      the analysis write-up
│   ├── verification_record.md what was checked, how, and against what
│   ├── checkpoint3_*.csv      combined ratings, summary, seeds
│   ├── checkpoint3_fit_comparison.png
│   ├── checkpoint4_verification_worksheet.csv   author's independent checks
│   ├── checkpoint4_reproduction_hashes.csv      reproduction hash comparison
│   ├── repeat_setup_differences.md              repeat: what differs from the original run
│   ├── repeat_report.md                         repeat: method comparison, overlap, limits
│   ├── repeat_comparison.csv                    every track in any playlist, with membership
│   ├── repeat_overlap_summary.csv               pairwise overlap counts
│   ├── workflow/              supervised run: code, outputs, ratings, decisions
│   ├── autonomous/            autonomous run: code, outputs, ratings, decisions
│   └── repeat/                fresh-session repeat: TASK.md, playlist, code, checks, metadata
└── logs/                      model-call logs for both runs and the repeat, plus the repeat log's provenance note
```

Each original run folder contains its own `code/`, `recommendations.csv`, `method.md`, `checks.csv`, `decision_log.md`, `run_metadata.md`, `instructions.md`, and `ratings_template.csv` with the filled ratings. The repeat folder holds `TASK.md` (the exact task file it was given), `playlist.csv`, `decision_log.md`, `run_config.json`, `validation_checks.csv`, `run_metadata.md`, and `code/`; its ratings template is blank by design and no ratings were collected.

## How to reproduce

The comparison tables and figure:

```
uv sync
uv run python src/02_checkpoint3_comparison.py
uv run python src/03_repeat_comparison.py
```

`03_repeat_comparison.py` compares the two runs with the repeat on track overlap only. It needs no ratings and no network access.

The two runs are reproduced by the commands in `results/workflow/run_metadata.md` and `results/autonomous/run_metadata.md`. Run them only in a disposable copy: the scripts rewrite `ratings_template.csv` as a blank template and would erase the filled ratings.

The scripts are preserved inside each run folder (`results/workflow/code/`, `results/autonomous/code/`). Their paths are resolved from `src/`, so they must be copied there before running:

```
Copy-Item results\workflow\code\0*.py src\
uv run python src/02_build_candidate_pool.py
uv run python src/03_rank_candidates.py
uv run python src/04_select_playlist.py
uv run python src/05_validate_and_export.py

Copy-Item results\autonomous\code\02_build_playlist.py src\
uv run python src/02_build_playlist.py
```

Run each in its own disposable copy. Delete the run's CSV outputs first if you want to confirm they are regenerated rather than reused.

The data checks from the first session:

```
uv run python src/00_dataset_profile.py
uv run python src/01_data_readme_checks.py
```

## Data

- `data/raw/spotify_tracks.csv`: 114,000 rows, 114 genres, 20 data columns plus an index. SHA-256 `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD`.
- Source: Kaggle dataset `maharshipandya/-spotify-tracks-dataset` (created 2022-10-22), mirrored at `https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset`. The local file matches the Hugging Face `dataset.csv` byte-for-byte.
- Read-only. All cleaning happens in code and is written to `data/derived/`.
- **Redistribution is unresolved.** The Kaggle source labels the database "Database: Open Database, Contents: © Original Authors" (Kaggle's ODbL 1.0 option), while the Hugging Face card says `license: bsd` without a licence text or notice. Neither supplies a notice that clearly covers the CSV contents. Confirm with the rights holder before publishing the CSV; a private repository is not a rights clearance.

## Models

DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`) for both runs and for the fresh-session repeat, as permitted by the brief. Recorded in each run's `run_metadata.md`; for the repeat the identifier is what the harness reported, and the underlying version behind the free endpoint cannot be verified.

The two original runs' model calls are in `logs/checkpoint3_supervised.jsonl` and `logs/checkpoint3_autonomous.jsonl`. The workflow run metadata and `plan.md` were written before the logs were split and still name the earlier combined path `logs/model_calls.jsonl`; the two `checkpoint3_*.jsonl` files are the preserved logs. The repeat's log, `logs/repeat_model_calls.jsonl`, is **reconstructed after execution**, not a live capture; its sources and limitations are in `logs/repeat_model_calls_README.md`.

## Status

- Analysis and error analysis complete.
- Independent verification of the headline numbers: complete, 19 of 19 author checks matched.
- Reproduction of the saved code: executed by the agent in two disposable copies, all 19 computational outputs matched; author reviewed 2026-12-02.
- Fresh-session repeat: **complete** (2026-12-02). Same model name, seeds, intention, and constraints in a clean copy; outputs in `results/repeat/`, method comparison in `results/repeat_report.md`.
- Repeat comparison (track overlap, method, restrictions): complete. It shares 3 of 10 tracks with the autonomous run and 1 of 10 with the supervised run; all 29 of its restriction checks pass. Consistency only, no new ratings, and no attribution to fresh-session randomness: context and the possible model version differed.
- One-page reflection: **final**, author-approved 2026-12-03; 512 words in the five paragraphs (523 including the source line), one A4 page.
- Dataset provenance: the local CSV matches the Hugging Face mirror byte-for-byte; the Kaggle ODbL label and the Hugging Face BSD tag conflict, and redistribution is unresolved (see Data).
- GitHub publication: complete — `https://github.com/andreak-atB/AI-Playlist-Agent.git`. ZIP built from the published commit with `data/raw/spotify_tracks.csv` excluded. Whether to add the raw CSV remains pending the professor's response.
