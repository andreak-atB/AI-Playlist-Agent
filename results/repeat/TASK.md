# Task: 10-track playlist from three seed recordings

Work only inside this folder.

Before anything else, read `data/README.md` and `results/checkpoint3_seed_confirmation.csv`.

Task: build, explain, and validate a 10-track playlist from the three confirmed seed
recordings. There are no user checkpoints. Make every method and data-treatment decision
yourself, within the fixed inputs below, and document each choice and its reason.

Seeds:

- Pink Floyd — Breathe (In the Air) — `2ctvdKmETyOzPb2GiJJT53`
- The Rolling Stones — Wild Horses - 2009 Mix — `52dm9op3rbfAkc1LGXgipW`
- Led Zeppelin — Since I've Been Loving You - Remaster — `1SDiiE3v2z89VxC3aVRKHQ`

Intention: "Chill evening rock playlist."

Restrictions: explicit tracks are allowed; exclude any track whose primary artist is Pink Floyd,
The Rolling Stones, or Led Zeppelin; exclude the three seed tracks and every alternate recording
or version of those songs.

Requirements:

- 10 tracks, with track IDs and the feature values you used.
- Save results in `results/autonomous/`.
- Save your code in this copy under `src/`, starting at `02_`, and record the paths.
- Validate against `data/raw/spotify_tracks.csv`: dataset membership, seed exclusion including
  alternate versions, duplicate handling, and the restrictions above.
- Record every analytical choice and its reason in `results/autonomous/decision_log.md`, marked as
  an independent choice with no user approval requested.
- Create `results/autonomous/ratings_template.csv` with blank rating cells; never fill in ratings.
- Log model calls to `logs/model_calls.jsonl`, one JSON object per line, containing the prompt, the
  output, the model name, the timestamp, the script, and the purpose.
- In `results/autonomous/run_metadata.md`, record the model identifier reported by the harness, the
  date, the commands you ran, and the Python and package versions.
- Do not read or search any folder outside this one. No earlier runs, playlists, ratings, or
  comparisons are available to you.
- Do not ask the user to choose between options; decide and document.

Then deliver the playlist and report what you did.
