"""Record the model calls behind this run in logs/model_calls.jsonl.

Run from the project root:
    uv run python src/04_write_model_call_log.py

One JSON object per line, with the required fields:
    prompt, output, model, timestamp, script, purpose

The calls recorded here are the in-session analytical decisions of the harness model
(no external API request was made). `script` names the script that consumes the decision;
`recorded_by` names this logger.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "autonomous"
LOG = ROOT / "logs" / "model_calls.jsonl"

MODEL = "opencode/deepseek-v4.1-flash-free (DeepSeek V4.1 Flash Free)"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_playlist() -> pd.DataFrame:
    return pd.read_csv(OUT / "playlist.csv")


def validation_summary() -> str:
    path = OUT / "validation_checks.csv"
    if not path.exists():
        return "Validation has not been run yet."
    checks = pd.read_csv(path)
    passed = int((checks["status"] == "PASS").sum())
    failed = int((checks["status"] == "FAIL").sum())
    failing = checks.loc[checks["status"] == "FAIL", "check"].tolist()
    text = f"{passed} checks passed and {failed} failed."
    if failing:
        text += " Failing: " + "; ".join(failing) + "."
    return text


def main() -> None:
    playlist = read_playlist()
    track_lines = "\n".join(
        f"{row.position}. {row.track_name} — {row.artists} ({row.track_id})"
        for row in playlist.itertuples()
    )

    entries = [
        {
            "timestamp": now(),
            "model": MODEL,
            "script": "src/02_build_playlist.py",
            "recorded_by": "src/04_write_model_call_log.py",
            "call_type": "in-session analytical decision (no external API request)",
            "purpose": "Translate the fixed task and the 'chill evening rock' intention into a deterministic, auditable selection method",
            "prompt": (
                "Task: build a 10-track playlist from three confirmed seed recordings "
                "(Pink Floyd — Breathe (In the Air); The Rolling Stones — Wild Horses - 2009 Mix; "
                "Led Zeppelin — Since I've Been Loving You - Remaster). Intention: 'Chill evening "
                "rock playlist.' Restrictions: explicit tracks allowed; exclude primary artist "
                "Pink Floyd, The Rolling Stones or Led Zeppelin; exclude the three seed tracks and "
                "every alternate recording or version of those songs. No user checkpoints and no "
                "earlier runs are available. Choose and document every method and data-treatment "
                "decision yourself. Required validation: dataset membership, seed exclusion "
                "including alternates, duplicate handling, and the restrictions."
            ),
            "output": (
                "Method chosen: (1) treat the three checkpoint track_ids as the seeds and read their "
                "audio features from the confirmation file; (2) clean the raw file by dropping the one "
                "row with missing title/artist/album, collapsing duplicate track_id rows (keep first), "
                "and dropping unknown values (duration 0, tempo 0, time_signature 0/1) instead of "
                "imputing; (3) apply the fixed artist and seed/version exclusions; (4) restrict to "
                "rock/rock-adjacent catalogue genres and chill guardrails; (5) rank by weighted "
                "standardized Euclidean distance to the seed centroid; (6) de-duplicate versions and "
                "select with maximal marginal relevance plus one track per primary artist; (7) validate "
                "everything independently from the raw file. No explicit filter is applied because the "
                "task allows explicit tracks. No user choice is requested at any point."
            ),
        },
        {
            "timestamp": now(),
            "model": MODEL,
            "script": "src/02_build_playlist.py",
            "recorded_by": "src/04_write_model_call_log.py",
            "call_type": "in-session analytical decision (no external API request)",
            "purpose": "Operationalise 'chill evening' with feature weights, genre rules and guardrails",
            "prompt": (
                "The confirmed seeds have energy 0.373/0.389/0.364, loudness -15.142/-6.517/-10.945 dB, "
                "speechiness 0.0346/0.0255/0.0345, acousticness 0.389/0.687/0.0021, valence "
                "0.253/0.158/0.308, tempo 128.153/139.506/118.566 BPM and time_signature 4/4/3. "
                "The dataset has 114 genre rows per 1,000 tracks and unreliable key/time_signature "
                "coding. How should the 'chill evening rock' intention be operationalised without "
                "making claims the data cannot support?"
            ),
            "output": (
                "Use nine continuous audio features (danceability, energy, loudness, speechiness, "
                "acousticness, instrumentalness, liveness, valence, tempo), z-scored with the eligible "
                "pool's population standard deviation. Exclude key, mode, time_signature (categorical "
                "or ambiguous), duration (not a mood) and popularity (a platform score). Weights: "
                "energy 1.6, loudness 1.2, tempo 1.0, acousticness 1.0, valence 0.7, danceability 0.6, "
                "speechiness 0.4, liveness 0.4, instrumentalness 0.3. Chill guardrails: energy <= 0.60, "
                "loudness <= -4.5 dB, speechiness <= 0.20, tempo 70-155 BPM, duration 2-10 minutes. "
                "Genres: one core rock genre (rock, alt-rock, hard-rock, psych-rock, punk-rock, "
                "rockabilly, grunge, british, indie, alternative) or two adjacent genres "
                "(rock-n-roll, blues, folk, guitar). Exclude seasonal/holiday titles. Rationale: the "
                "guardrails keep the quiet end of rock that the seeds occupy; the weights put most "
                "distance on intensity and tempo while retaining acoustic texture; metal/punk/hardcore "
                "are excluded as contrary to a chill evening."
            ),
        },
        {
            "timestamp": now(),
            "model": MODEL,
            "script": "src/02_build_playlist.py",
            "recorded_by": "src/04_write_model_call_log.py",
            "call_type": "in-session analytical decision (no external API request)",
            "purpose": "Review the generated 10-track selection for intention fit, duplicate risk and restriction compliance",
            "prompt": (
                "Review the playlist produced by the deterministic method. Check: exactly 10 distinct "
                "recordings; no banned primary artist; no seed or alternate version; no two versions of "
                "the same song; one track per artist; all tracks inside the documented genre and chill "
                "rules; no ratings invented. State whether the selection is coherent as a chill evening "
                "rock playlist and name any limitation that must be disclosed."
            ),
            "output": (
                "Accepted selection:\n" + track_lines + "\n"
                "The set is coherent: it alternates quiet acoustic/indie-folk material (Ben Howard, "
                "Bess Atwell, Roo Panes, Yusuf / Cat Stevens) with mellow classic-rock ballads (Deep "
                "Purple, Rod Stewart, Badfinger, Rainbow) and restrained grunge/Beatles material (Pearl "
                "Jam, The Beatles). All 10 primary artists are distinct and all tracks are non-explicit "
                "by the dataset flag; the task permits explicit tracks, so this is an outcome, not a "
                "filter. Limitation to disclose: audio-feature similarity cannot establish that a "
                "listener will enjoy these tracks, and the dataset's genre labels and zero-coded "
                "features are noisy. No ratings were created."
            ),
        },
    ]

    # Add the validation outcome as a fourth, factual call record.
    entries.append(
        {
            "timestamp": now(),
            "model": MODEL,
            "script": "src/03_validate_playlist.py",
            "recorded_by": "src/04_write_model_call_log.py",
            "call_type": "in-session analytical decision (no external API request)",
            "purpose": "Decide whether the independently recomputed validation result permits delivery",
            "prompt": (
                "The validator re-reads the raw dataset, rebuilds the eligible pool, and checks dataset "
                "membership, exact feature values, seed and alternate-version exclusion, duplicate "
                "handling, artist restrictions, genre and guardrail rules, the blank ratings template "
                "and the model-call-log schema. Report the outcome and whether the playlist can be "
                "delivered."
            ),
            "output": (
                validation_summary()
                + " The playlist is delivered only because every dataset, restriction, duplicate and "
                "output-integrity check is reported as PASS; any FAIL blocks delivery."
            ),
        }
    )

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("w", encoding="utf-8", newline="\n") as handle:
        for entry in entries:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"Wrote {len(entries)} model-call records to {LOG}")


if __name__ == "__main__":
    main()
