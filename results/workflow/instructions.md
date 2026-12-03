# Instructions given to this run

## Original task (2026-11-28)

> You are the supervised run for checkpoint 3 of this project. Work only inside this folder.
>
> Before anything else, read AGENTS.md, plan.md (especially "Pilot amendment: checkpoint 3"), RUN_INSTRUCTIONS.md, data/README.md, and results/checkpoint3_seed_confirmation.csv.
>
> Task: propose a method for building a 10-track playlist from the three confirmed seed recordings, then wait for my approval before generating anything.
>
> Seeds:
> - Pink Floyd - Breathe (In the Air) - 2ctvdKmETyOzPb2GiJJT53
> - The Rolling Stones - Wild Horses - 2009 Mix - 52dm9op3rbfAkc1LGXgipW
> - Led Zeppelin - Since I've Been Loving You - Remaster - 1SDiiE3v2z89VxC3aVRKHQ
>
> Intention: "Chill evening rock playlist."
> Restrictions: explicit tracks are allowed; exclude any track whose primary artist is Pink Floyd, The Rolling Stones, or Led Zeppelin; exclude the three seed tracks and every alternate recording or version of those songs.
>
> In this first turn, do not generate recommendations and do not write recommendation code.
> Instead:
> 1. Summarise the fixed inputs and restrictions you will follow.
> 2. Propose your recommendation method: candidate pool, filtering, feature scaling, similarity measure, diversity handling, duplicate/version handling, tie-breaks, and how you will explain each pick.
> 3. List every material data-treatment decision that needs my approval, with your recommended option and the alternative.
> 4. State the exact files you will produce in results/workflow/ and where your code will live.
> 5. Ask me to approve or revise.
>
> Log this turn to logs/model_calls.jsonl as AGENTS.md requires. Do not read checkpoint3-autonomous, checkpoint3-baseline, or the original my-analysis folder.

## Supervision decisions received

| Date | Instruction |
|---|---|
| 2026-11-28 | Simplify the proposal into three decisions: candidate eligibility, musical similarity, playlist variety. No genre quotas or duration window at this stage; do not assume "british" means rock or that a track has one authoritative genre; do not identify covers from title alone; verify against the original CSV; report pool counts before generating the playlist; keep the original proposal in the decision log. |
| 2026-11-28 | Core rock because rock is stated in the intention; ties broken by popularity; less weight to tempo when `tempo == 0`; keep 45 s to 10 min; equal weights otherwise; Euclidean distance; collapse identical duplicate entries; at most one version, the one closest to the centroid; exclude covers; primary artist may repeat; no genre cap; explicit allowed; show a shortlist for approval; seed coverage reported only. |
| 2026-11-28 | "Since rock is stated in the intention, we proceed with the genre pool." |
| 2026-11-28 | Confirm the Wild Horses cover exclusion; equal weights because no `tempo == 0` track exists; keep the shortlist checkpoint. |
| 2026-11-30 | "Proceed" after the 15-track shortlist was presented, read as approval of the shortlist as presented. |

## Output requirements (from `RUN_INSTRUCTIONS.md`)

`recommendations.csv`, `method.md`, `checks.csv`, `decision_log.md`, `run_metadata.md`, `instructions.md`, `code/`, `ratings_template.csv` (empty; the agent never fills in ratings). Model calls are logged to `logs/model_calls.jsonl`.
