# Field notes: what went wrong, and the rule it produced

Notes from real runs (September–December 2026), in neutral terms. Each line is a failure, then the rule that replaced it. These are the reasons behind [method.md](method.md).

## Cost and scale

| Month | What happened | Rule it produced |
|---|---|---|
| 2026-09 | A day cost 6.6× the previous one with the same method: briefs set 11 workers running, 8 on the top tier; worker share of spend rose from 13% to 88%. Five concurrent workers died in the same second on a rate limit and lost their work | Brief discipline is cost discipline; pick the tier per agent; cap concurrency |
| 2026-09 | Retry loops were the largest single token sink measured | Classify the cause, fix at the cheapest point, ask twice, then skip and mark |
| 2026-09 | 14 of 22 top-tier runs did work a lower tier could do (estimated from tool calls) | Smallest tier that passes the gate; escalate once |
| 2026-09 | An interpreter agent on every message cost ~45k tokens per message | No standing agent for what the session can read itself |
| 2026-10 | A fixed fan-out of ~20 agents cost ~1.0–1.3M tokens and half returned the same results | A ceiling on agents, never a quota |
| 2026-10 | 41 workers, 43.3 agent-hours; 49% of agent time in sleep-loop waits and full test-suite runs; 8 lanes ran browser suites at once on one laptop; all 60 spawns on the top tier. A six-lane batch spent ~2M tokens with 0 deliveries | Targeted tests, a wall-clock ceiling per lane, at most 3 heavy lanes at once, no polling, explicit model on every spawn |
| 2026-10 | Slow multi-agent batches and missed estimates | Retire the governance layer; one session does the work, agents only for parallel parts |
| 2026-11 | First full crew run: ~10M tokens for 2 packages; one package spent 2.9M and completed nothing | Prove the path before the wave; short briefs, facts in files; size explorers by outcomes; budget warn and stop |
| 2026-11 | Top-tier sub-agents on one media job spent ~6.4M tokens | Top tier orchestrates and advises; mid and small tiers do the work |
| 2026-12 | A one-item retest cost 366k tokens, half of it the lead's; a lead-less sweep cost 85–138k per worker | Fast mode: drop phases (and the lead) for small work, never a gate |

## Coordination

| Month | What happened | Rule it produced |
|---|---|---|
| 2026-09 | ~12 full-context wake-ups of the lead in 3 minutes, from agents ending turns on background monitors | Agents sleep until triggered; a script waits so no model has to |
| 2026-09 | Parked workers, a 0-vs-47 under-count, a shared script edited mid-batch, an estimate off by 4.5× and never announced | The brief clauses and four checks in [supervising.md](supervising.md) |
| 2026-09 | Foreground workers of up to 50 minutes blocked the lead, so the owner's messages queued | Workers run in the background; the lead stays responsive |
| 2026-09 | A "progress?" message to a running worker made it answer and stop with no files | A worker treats mid-run messages as information unless marked as a change of task |
| 2026-11 | A builder sat idle 67 minutes because it was not in the first wave | Every worker of a wave starts in one message |
| 2026-11 | A stop order sent to a blocked lead never reached a worker, which ran 9 extra test runs | The orchestrator may address any worker directly; foreground spawns forbidden for workers |
| 2026-12 | Two lanes ran on one shared account and one read the other's stale state | Exclusive claims on shared resources; identifiers come only from the system's own reply |

## Verification

| Month | What happened | Rule it produced |
|---|---|---|
| 2026-09 | Work sent out without machine gates came back many times | Machine gates run every time; only human re-checking of machine output is optional |
| 2026-11 | A defect shipped on a path no work item named | Coverage from the work model: every outcome owned or waived |
| 2026-11 | A worker reused an old set-up and a failing value came from before the fix | Set-ups are fresh in each run |
| 2026-11 | An item closed with half of its text checked | "Done" means every part: one evidence row per requirement |
| 2026-11 | A fallback matched more loosely than the page it could land on and clicked the wrong thing | A fallback is never looser than its target and is proven by a real run |
| 2026-11 | A re-generated script silently erased fixes made by hand | Generated files carry history; the push refuses to overwrite upstream changes |
| 2026-11 | A lead reported "published" while the review was still blocked | The lead cannot close unless the last publish passed |
| 2026-11 | A crew started a program with a bare argument and overwrote the installed copy | Unknown arguments do nothing; destructive actions need an explicit flag |
| 2026-12 | "Missing" claims were filed from the wrong screen or a late capture | A claim of absence states where it looked and what the system answered |
| 2026-12 | A worker renamed item ids and the report had to be rewritten | Ids are never renamed; the report gate refuses unknown ids |

## Learning

| Month | What happened | Rule it produced |
|---|---|---|
| 2026-11 | Learning ran on the critical path | Learning runs in the background, with no model call where a script can do it |
| 2026-11 | Adopted for every countable loop (the agent's own summary was the only proof a loop had finished) | A loop ends on a validator: write the expected set first, compare before exit |
| 2026-11 | A ruling was reversed within five days when the feature behind it changed | Rulings are dated and superseded in place, never silently edited |
| 2026-12 | An untracked hand-off file was lost by overwriting | Copy an untracked hand-off aside before writing a new one |
| 2026-12 | Lessons depended on someone remembering to collect them | Each lead must hand a learn-report before it can close; repeats become code the same session |
