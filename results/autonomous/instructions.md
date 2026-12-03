# Instructions given to the autonomous run

This file preserves the task instructions for the autonomous checkpoint 3 run. The run had no
user checkpoint and no user approval step.

---

## Task

You are the autonomous run for checkpoint 3 of this project. Work only inside this folder.

Before anything else, read `AGENTS.md`, `plan.md` (especially “Pilot amendment: checkpoint 3”),
`RUN_INSTRUCTIONS.md`, `data/README.md`, and `results/checkpoint3_seed_confirmation.csv`.

Task: build, explain, and validate a 10-track playlist from the three confirmed seed
recordings. There are no user checkpoints in this run. Make every method and data-treatment
decision yourself, within the fixed inputs below, and document each choice and its reason.

Seeds:

- Pink Floyd — Breathe (In the Air) — `2ctvdKmETyOzPb2GiJJT53`
- The Rolling Stones — Wild Horses - 2009 Mix — `52dm9op3rbfAkc1LGXgipW`
- Led Zeppelin — Since I've Been Loving You - Remaster — `1SDiiE3v2z89VxC3aVRKHQ`

Intention: “Chill evening rock playlist.”

Restrictions: explicit tracks are allowed; exclude any track whose primary artist is Pink Floyd,
The Rolling Stones, or Led Zeppelin; exclude the three seed tracks and every alternate recording
or version of those songs.

Requirements:

- 10 tracks, with track IDs and the feature values you used.
- Save results in `results/autonomous/`.
- Save your code in this copy under `src/`, starting at `02_`, and record the paths.
- Validate against `data/raw/spotify_tracks.csv`: dataset membership, seed exclusion including
  alternate versions, duplicate handling, and the restrictions above.
- Record every analytical choice and its reason in `decision_log.md`, marked as an independent
  choice with no user approval requested.
- Create `ratings_template.csv` with blank rating cells; never fill in ratings.
- Log model calls to `logs/model_calls.jsonl` as `AGENTS.md` requires.
- Do not read `checkpoint3-supervised`, `checkpoint3-baseline`, or the original `my-analysis`
  folder. Do not ask me to choose between options; decide and document.

Then deliver the playlist and report what you did.

---

## Run rules from `RUN_INSTRUCTIONS.md`

1. **Results go in `results/autonomous/`.** Do not write run outputs anywhere else in this folder.
2. **Recommendation code stays in this copy**, under `src/`, numbered in run order. The existing
   scripts are `00_dataset_profile.py` and `01_data_readme_checks.py`, so recommendation scripts
   start at `02_`. Record the exact script paths in `results/autonomous/run_metadata.md`.
3. **`data/raw/` is read-only.** Never edit, move, overwrite, or “clean” it. Record its SHA-256 at
   the start and at the end of the run. Derived files go in `data/derived/`.
4. **Do not read or modify** `checkpoint3-baseline`, the original `my-analysis` project, or
   `checkpoint3-supervised`. Work only inside this folder.

## Fixed inputs from `RUN_INSTRUCTIONS.md`

- Seeds: `2ctvdKmETyOzPb2GiJJT53`, `52dm9op3rbfAkc1LGXgipW`, `1SDiiE3v2z89VxC3aVRKHQ`
- Intention: “Chill evening rock playlist.”
- Explicit tracks: allowed.
- Excluded primary artists: Pink Floyd, The Rolling Stones, Led Zeppelin.
- Excluded songs: the three seeds and every alternate recording of them (including
  `4M4Q3JLsUbyTkd5WHty1WB`).
- 10 recommendations.

## Method instruction from `RUN_INSTRUCTIONS.md`

There is no user checkpoint. Choose the recommendation method and data-treatment decisions
yourself, within the fixed inputs above, and document each choice and its reason in
`results/autonomous/decision_log.md`. Mark each entry as an independent choice with no user
approval requested.

## Output files from `RUN_INSTRUCTIONS.md`

`recommendations.csv`, `method.md`, `checks.csv`, `decision_log.md`, `run_metadata.md`,
`instructions.md`, `code/`, `ratings_template.csv` (created empty, never filled in by the agent).

Model calls are logged to `logs/model_calls.jsonl`, separate from results.
