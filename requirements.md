# Requirements

**Purpose:** separate what the course requires from what we chose, and record what is still unresolved.
**Sources:** `Individual-AI-Project-Brief 1.pdf` (5 November 2026) and the additional submission instructions supplied by the course.

## 1. Professor requirements

### From the brief

- Hand in two things: the analysis, and a record of where the agent went wrong and how it was found.
- Grading: Analysis 50%, Reflection 30%, Verification 20%.
- Session outputs (formative, not separately graded):
  - the analysis run twice, once step by step and once by the agent alone;
  - the headline number recomputed without the agent;
  - the same question re-run in a fresh session or with another permitted model, with the differences explained;
  - `mistakes.md` complete;
  - a first draft of the final project.
- Model, privacy, and data-handling rules.

### From the additional submission instructions

- One GitHub repository containing everything.
- The agents' code.
- A README explaining the repository structure and where each part is located.
- An error-analysis document, Markdown or PDF.
- A one-page reflection, Markdown or PDF. The professor requires one page. The five course topics used as our framework are a choice of structure, not a required set of headings.
- Submission of the GitHub repository link and a ZIP of the repository on Blackboard.

## 2. Our design choices

| Choice | Where |
|---|---|
| Three seeds in the pilot; five in the formal design | `plan.md` |
| Four seed sets, two held out | `plan.md` |
| Four formal conditions; two in the pilot | `plan.md` |
| 160 ratings formal; 20 in the pilot | `plan.md` |
| Fit 1–5 plus keep yes/no | `plan.md` |
| 80% explanation-accuracy threshold, 50% keep bar | `plan.md` |
| Consistency-check repeat: fresh session, same seeds, same model name, no new ratings | `plan.md` line 40, revised 2026-12-02 |
| Reflection structure: five course topics chosen as a framework, not required headings; the professor requires one page | `reflection.md` |
| Genre gate, duplicate collapse, distance metric | each run's `method.md` |

## 3. Unresolved interpretations

| Question | Status |
|---|---|
| Must the repeat's outputs be in the final submission, or only in the session? | Unresolved |
| Is the error-analysis document separate from the reflection? | Treated as two documents: `mistakes.md` and `reflection.md` |
| Does "everything" include both run copies, logs, and the raw CSV? | Repository contains the merged runs and logs; the working copies outside the repository are not submitted |
| Public or private repository; which account | Unresolved |
| May the raw dataset be redistributed publicly? | **Unresolved.** See section 5 |

## 4. Permitted models

The brief permits more than the two named free models. Exact text:

> Only these models touch the dataset: GLM5.3Flash Free or DeepSeek V4.1 Flash Free; GPTOSS on your own laptop; Google AI Studio, whose EU terms rule out using your prompts to improve its products; GitHub Copilot, only after you have turned off training in your GitHub settings.

So the permitted set is GLM-5.3-Flash Free, DeepSeek V4.1 Flash Free, GPT-OSS run locally, Google AI Studio, and GitHub Copilot with training disabled.

This project used DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`), recorded in both runs' `run_metadata.md`.

## 5. Data and packaging

- `data/raw/spotify_tracks.csv` is the Kaggle dataset `maharshipandya/-spotify-tracks-dataset` (created 2022-10-22), mirrored at `https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset`; the local file matches the mirror byte-for-byte. Kaggle labels the database "Database: Open Database, Contents: © Original Authors" (Kaggle's ODbL 1.0 option), while the Hugging Face card says `license: bsd` with no licence text or notice. The contents are marked © the original authors, so redistribution is unresolved.
- **Flag:** do not publish the raw CSV until redistribution permission is confirmed; a private repository is not a rights clearance. If permission cannot be confirmed, exclude `data/raw/` from the public repository and ZIP, and provide the source URL and SHA-256 for download.
- The repository must exclude virtual environments, caches, and credentials: `.venv/`, `__pycache__/`, `*.pyc`, `.env`, editor caches.
- GitHub publication and ZIP creation are final packaging tasks. They do not block verification.

## 6. The repeat, as our interpretation

`plan.md` line 40 was revised on 2026-12-02 and now reads: "One fresh-session repeat, run as a consistency check (revised 2026-12-02): a single fresh autonomous session using the same model name, the same three confirmed seeds, the same intention, and the same constraints, with no new ratings." The earlier held-out-set wording is kept in `plan.md` as a dated note, marked as replaced rather than deleted.

The brief asks that the same question be re-run in a fresh session or with another permitted model, and the differences explained. It does not prescribe a new playlist, seeds, or rating criteria. Our line is an operationalisation: a comparable re-run, compared on track overlap, method choices, and restriction compliance. It is a design choice, not a quoted requirement.

**Status: COMPLETE (2026-12-02).** The repeat ran in a fresh session in the clean copy, and its outputs were imported unchanged. It produced a different playlist: it shares 3 of 10 tracks with the autonomous run and 1 of 10 with the supervised run, with 7 tracks found in neither. All 29 of its own restriction checks passed, and an independent recheck against the raw file found no seed, no alternate version, no banned artist, and no missing track. Method comparison, overlap counts, and limits are in `results/repeat_report.md`. The comparison is limited to overlap, method choices, and restriction compliance; the differing context and the possible model version mean it does not isolate fresh-session randomness.

It is not satisfied by:

- recomputing the headline numbers from the saved ratings, which tests whether the recorded numbers reproduce and is what the verification worksheet covers;
- the two original runs, which both used DeepSeek V4.1 Flash Free, so neither is an alternative-model repeat, and neither was set up as the brief's repeat.

Design used: **one fresh session, same model, same three seeds, no new ratings.** The clean copy is at `../repeat-2026-12-02`; environment and instruction substitutions, including model-version uncertainty, are recorded in `results/repeat_setup_differences.md`.

Because no new ratings were collected, the repeat is a **consistency check** — whether a fresh session given the same wording reaches the same kind of answer — not a test of recommendation quality.

Whether the repeat's output must appear in the final submission, or only in the session, is still unresolved (section 3). It has been included in the repository either way.

## 7. Remaining work

| Item | Source | Status |
|---|---|---|
| Fresh-session repeat of the same question, differences explained | brief p. 4 | complete 2026-12-02: fresh session in the clean copy; outputs imported unchanged into `results/repeat/`; report in `results/repeat_report.md` |
| Repeat comparison: track overlap, method choices, restriction compliance | our design for the repeat | complete 2026-12-02: `src/03_repeat_comparison.py` writes `results/repeat_comparison.csv` and `results/repeat_overlap_summary.csv`; consistency check, not recommendation quality |
| Independent recomputation of headline numbers | brief p. 4 | complete: the author's 19 checks matched and are marked pass (2026-12-02) |
| Code reproduction in a disposable copy | verification | executed by the agent on 2026-12-02 in two disposable copies; 19 computational outputs and one code copy matched; author reviewed 2026-12-02 |
| One-page reflection | submission instructions | final, author-approved 2026-12-03 (512 words in five paragraphs, one A4 page) |
| Repository commit, GitHub publication, ZIP, Blackboard | submission instructions | repository published and ZIP built with the raw CSV excluded; raw-data inclusion pending the professor's response; Blackboard submission manual |

Completed: analysis (`results/final_analysis.md`), error analysis (`mistakes.md`), one-page reflection (`reflection.md`, `reflection.pdf`), README, requirements reconciliation, supervisor checks and reproduction evidence (`results/verification_record.md`), fresh-session repeat and its comparison (`results/repeat/`, `results/repeat_report.md`).
