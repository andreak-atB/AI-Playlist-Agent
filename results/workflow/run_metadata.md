# Run metadata — supervised run, checkpoint 3

**Run:** supervised copy `checkpoint3-supervised`; outputs in `results/workflow/`.
**Dates:** 2026-11-28 to 2026-11-30.
**Model:** DeepSeek V4.1 Flash Free (`opencode/deepseek-v4.1-flash-free`), used for the agent turns only. No model is called by the analysis scripts.
**Model-call log:** `logs/model_calls.jsonl` (one JSON object per turn: timestamp, model, script, purpose, prompt, output).

## Environment

| Item | Value |
|---|---|
| Python | 3.15.2 |
| pandas | 3.1.1 |
| numpy | 2.5.4 |
| Package manager | uv, `uv sync` from `uv.lock` |
| `uv.lock` SHA-256 | `90DB106AECDE8F4A2245687FCD3FCEDC14CA18A857FA2B6BBBE9411EF047A43A` |
| Platform | Windows |
| Randomness | None used. Seed 42 recorded as required; no sampling or stochastic step. |

## Commands, in order

```powershell
uv sync
uv run python src/02_build_candidate_pool.py
uv run python src/03_rank_candidates.py
uv run python src/04_select_playlist.py
uv run python src/05_validate_and_export.py
```

## Raw input

| Item | Value |
|---|---|
| File | `data/raw/spotify_tracks.csv` |
| SHA-256 at start of pool build | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| SHA-256 at end of pool build | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| SHA-256 at validation | `B202FA49909B2D5CEF71A04B1D21243CFEB36414535F2CA9272AA646721177BD` |
| Writes to raw | None; the file is only read |

## Code

`src/` holds the working scripts; `results/workflow/code/` holds identical copies with `SHA256SUMS.txt`.

| Script | SHA-256 | Copy matches |
|---|---|---|
| `src/02_build_candidate_pool.py` | `1F1F635B6BDA5F31D1C0C828257A5069DDBAE0FF07D26A54A8EB61603FBABE24` | match |
| `src/03_rank_candidates.py` | `58F1CD86330E1123125C8AAC899D97B3938975132CC9F5B1C912FED56076C075` | match |
| `src/04_select_playlist.py` | `BC50322DAD4816F3B65A9600CDF18753D37CB4D220696D400FB311E4D2D71FD8` | match |
| `src/05_validate_and_export.py` | `3F3C9BCF01B290FA17C0CE93B3ED9AFCBECB3D6076EC9B2ED4A807B3E8FC9787` | match |

## Outputs (hashes as exported 2026-11-30)

| File | SHA-256 |
|---|---|
| `results/workflow/recommendations.csv` | `FDCC3ACB232DED19AC905AFA0CB41A84C9F843DAABAA3137557774EC79BCA80B` |
| `results/workflow/shortlist_15.csv` | `C3C941A172D783FD1BAC51BDAA0656D0732D9D8E357980BB366B540DE00E6032` |
| `results/workflow/explanations.md` | `E526A930CEBE4F1A24A3091443C91091BD92C1D58270B47CB85C5A3B25484A51` |
| `results/workflow/explanation_claims.csv` | `B13447989ACBB2C3C748CDCD36537A8187FDC90392B25062C263EC7597C2EADC` |
| `results/workflow/checks.csv` | `BC4B66673EBDF3D7A3F6F444757FD8063A21B8C6B8056595D7B81181E92465B0` |
| `results/workflow/candidate_pool_counts.csv` | `7D79401C8BF7B75CD5A298EC545B723E1FB30AECF5B440495F0746C2EEC63160` |
| `results/workflow/decision_log.md` | `5192921BFA9B98EFF9C02CC0BA5BD908126C2087FF0A60AA4D63609F3E7088C8` |
| `results/workflow/method.md` | `04FDD703F5F1450DB21B9E0134C7510875F64417E8C8E5531DE75E463C4443B5` |
| `results/workflow/instructions.md` | `EDD2C681CF3DD694BB8E606602D209B9A3A8BD2A2CC4B57BBA981745F82CEA47` |
| `results/workflow/ratings_template.csv` | `F5190F9F81EEBCAF3532702BA939AC9D68DC9676EAC2E76D73F19A1AFA29EB0F` |
| `results/workflow/feature_scaling.csv` | `B502530DA4A053DCC002569F45C3C41D0A3521F19529139932688BF97E3B225D` |
| `results/workflow/pool_genre_mix.csv` | `283B86B3722BEA345EEF8C650569E161BB24FA544FA062FF085F342BC10346EE` |
| `results/workflow/seed_title_match_review.csv` | `E49076F56DA8582618C74654A98ACFECDE8E182A3AD972B9652E02F9816CB649` |
| `results/workflow/distance_drivers.csv` | `E5A1C1D82671A0B2938C022C6A78582E26CB108B771A3B495913A1D48FA415FC` |
| `results/workflow/sensitivity_no_instrumentalness.csv` | `51F1698F47167535E0EF3D585A5973CFD31576B4EA1FABB8463BA10EFC32DCB5` |

## Derived data

| File | Produced by |
|---|---|
| `data/derived/checkpoint3_workflow/candidate_pool.csv` | `src/02_build_candidate_pool.py` |
| `data/derived/checkpoint3_workflow/pool_duplicate_entries.csv` | `src/02_build_candidate_pool.py` |
| `data/derived/checkpoint3_workflow/ranked_candidates.csv` | `src/03_rank_candidates.py` |

## Reproduction

From the project root, run the four commands above in order. Each script is deterministic and depends only on `data/raw/spotify_tracks.csv`, `results/checkpoint3_seed_confirmation.csv`, and files produced earlier in the sequence. The pool script stops if the raw hash differs. The validation script stops with a non-zero exit if any check fails.

## Notes

- `decision_log.md` records what the user approved, what the agent chose, and the original proposal verbatim.
- `ratings_template.csv` is empty; ratings are filled in by the user, not by the agent.
- `sensitivity_no_instrumentalness.csv` is a diagnostic and was not used for selection.
