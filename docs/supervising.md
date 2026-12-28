# Supervising a crew: briefs, checks, estimates

How to brief a worker so it can be checked, and how to know it is actually working. Taken from one measured session (9 mid-tier workers, 46 units), then challenged by an adversarial pass. The findings stand; the heavier paperwork that once enforced them was retired (see [method.md](method.md) §15).

## The four failures

Each was invisible in the worker's own report and visible on disk.

| # | What happened | Cost |
|---|---|---|
| F1 | Two workers ended their turn with a job still in the background and reported "running" while their output stopped changing | ~20 min each, the largest single loss |
| F2 | A worker reported **0** findings where the real answer was **47**: a hard-coded path silently excluded everything | would have shipped a clean result on a broken unit |
| F3 | A worker edited a **shared** script other live workers were reading | corrupts the whole batch, not one unit |
| F4 | The estimate from a 1-unit pilot said 20 min, it took 90, and the slip was never announced | the owner had to ask five times |

## The brief: seven clauses

Keep the brief under 15 lines ([templates/brief.md](../templates/brief.md)); facts live in files the brief points at.

1. **Named write paths.** "You write only under `<paths>`. Anything else is drift." A worker that needs to change shared tooling works on its own copy. (F3)
2. **Write per unit, atomically.** Append after each unit; write a temp file and rename. Incremental writes make liveness checkable. (F1, F3)
3. **A stall bound, not only a total budget.** "If you produce no new output for `<~6× the median unit time>`, stop and report the cause." A total budget cannot be checked from a snapshot; a stall bound can. (F1)
4. **Finish inside your turn.** No background jobs of your own, no monitors, no polling. Say it, and check it anyway (check A). (F1)
5. **Budgets are ceilings, never targets.** A number an agent knows it is scored on gets padded.
6. **A positive sample before any sweep.** Prove the method reproduces one known-true case before spending the batch on it. (F2)
7. **Graded facts, and the right to refuse one.** Mark every fact in the brief as verified (cited), assumed (falsifiable) or unknown. If a verified fact is false, the worker replies `CHALLENGE: <fact> — <counter-evidence>` and stops that line. (A lead once wrote an assumption as a fact and a worker spent a whole pass disproving it.)

## The four checks (against files, once, when a worker finishes or stalls)

| Check | How | Catches |
|---|---|---|
| **A. Liveness** | file modification time against the stall bound: `crew_check.py watch <run> --stall-min N` | parked workers (F1) |
| **B. Scope** | list what the worker actually wrote; compare with its named paths | drift into shared files (F3) |
| **C. Sibling deviation, both directions** | compare each worker's result count with its siblings: `crew_check.py watch` flags 0-vs-many and ≥3× gaps (3× is this tool's choice, set so the source case of 12 against 47 is raised; it is not a measured threshold) | silent under-counts (F2). Zero is only the loudest case: 12 against 47 must be raised too |
| **D. One gate line, not the report** | read the gate's exit code and last line | narrative progress that is not progress |

**Deliberately not a check:** tokens or calls per unit against the batch median. With 2–4 workers the median is one data point and unit sizes differ tenfold. Below ~8–10 samples, use a fixed ceiling.

## The lead's own discipline

- **A 1-unit pilot is an n=1 estimate.** Say so. Re-forecast from completed units as they land.
- **Announce a slip unprompted**, at the first missed mark, with its cause.
- **Progress is files on disk**, not agents that are alive.
- **Use the cheapest instrument that answers.** Check what the run already recorded before re-running anything. In the source session ~70 minutes of video decoding inferred what the run's own checkpoint files already said.
- **Stop when an attempt reproduces the same evidence.** Keep going while each attempt is a different, cause-named fix and the evidence moves; a repeat means change approach or ask.

## Estimates that can be checked

`crew_check.py estimate <run> --manifest crew.json [--history history.jsonl]`:

- Lane minutes = set-up + Σ (weight × count) for each kind of work the lane declares; the weights live in the manifest, so they fit your work.
- Lease = minutes × 1.25, clamped to the manifest's min and max. A lane over the cap is split (`plan` refuses it).
- Lanes run in parallel, so the run's likely time is the **longest lane**, not the sum.
- Calibration: after each run append `{"kind": "lane", "predicted": p, "actual": a}` to a history file. The factor is the median of actual/predicted over the last 8 samples, used only from 3 samples and clamped to 0.33–3. No single factor scales everything.
- Give a range (best / likely / worst) and list the owner's own waits (decisions, codes, approvals) separately.
