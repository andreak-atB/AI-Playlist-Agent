# Provenance of `repeat_model_calls.jsonl`

**This log is reconstructed after execution.** It is not a live capture of model traffic, and its entries must not be read as verified records of individual model calls.

## How the file was produced

The file holds four JSON lines. All four were written in one run of `results/repeat/code/04_write_model_call_log.py`, executed by the repeat session in the clean copy on 2026-12-02. Each record carries `"recorded_by": "src/04_write_model_call_log.py"` and `"call_type": "in-session analytical decision (no external API request)"`.

The script constructs the records from fixed text plus values read at runtime. It does not intercept the harness. Its `timestamp` values are `now()` at the moment the logger ran: all four are `2026-12-02T20:51:55+00:00`, which is the logger's execution time, not the time of any decision.

## Evidence the entries draw on

- `results/repeat/TASK.md` — the task and constraints as given to the repeat session.
- `results/repeat/decision_log.md` — the repeat's account of each method choice and its reason.
- `results/repeat/run_config.json` — weights, guardrails, genre sets, and parameters.
- `results/repeat/candidate_pool_summary.csv` — row counts at each filtering step.
- `results/repeat/playlist.csv` — the ten selected tracks, read by the logger to build the third record.
- `results/repeat/validation_checks.csv` — read by the logger to build the fourth record's result summary.
- The repeat session's own retrospective account of its analytical decisions.

## Limitations

- **Not a request log.** There are no request IDs, token counts, latencies, or raw request/response payloads. The harness did not expose them.
- **Retrospective prompts.** The `prompt` fields are the session's written framing of its decisions, not a transcript of the text it actually processed.
- **No chronology.** Identical timestamps cannot order the four decisions. The documented command order in `results/repeat/run_metadata.md` runs the logger before the final validator, while the fourth entry already reports 29 passing checks, so the entries cannot be read as a chronological sequence.
- **No completeness guarantee.** The file cannot show that these were the only model calls in the session, or that no other decisions were made without being logged.
- **Model version unverified.** The `model` field repeats the identifier the harness reported. The free endpoint is not a pinned checkpoint, and this log cannot verify which model version responded.
- **Descriptive only.** It supports an audit of what the repeat says it decided. It is not evidence of live model behaviour.

## Where this is discussed

- `results/repeat_report.md` section 5, "Limits".
- `README.md`, "Models" and repository structure.
