# Run folder

```
run/<run-id>/<package>/
  items.json            lead      every work item, exact text, fixed ids
  outcomes.json         lead      every outcome with its owner or a written waiver
  plan.json             lead      lanes, each item in exactly one lane, work per lane
  panel.md              lead      planning panel (large packages only)
  proof.md              worker    the one real end-to-end pass; no wave before it
  facts.md              gatherer  facts read from the live system
  shared/               all       proven paths, reusable set-ups, messages to agents
  claims/               all       one file per held resource (crew_check.py claim)
  control.json          owner     PAUSE / STOP, read at every lease check
  reports/<lane>.json   workers   one report per lane (crew_check.py report)
  walls/<agent>-<n>.md  workers   stopped on an error one fix did not clear
  handoffs/<agent>.md   workers   written on pause or stop
  review.json           lead      verdicts, findings, draft writes
  verify.json           verifier  bound to review.json's hash
  decisions/            owner     one decision per item
  drafts/               drafter   outgoing texts, never sent by the crew
  lessons.jsonl         all       rule + why + scope (crew_check.py lesson)
```

Every stage reads only files. A revision re-runs one stage.
