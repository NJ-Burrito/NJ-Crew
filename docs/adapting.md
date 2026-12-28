# Adapting the method to any kind of work

The method has no built-in domain. Answer the six questions below for your work and you have a crew: they fill the manifest ([examples/crew.example.json](../examples/crew.example.json)) and decide which gates you need.

## The worksheet

| # | Question | Fills |
|---|---|---|
| 1 | What is one **work item**, the smallest thing that gets its own verdict? | `items.json`, the verdict list |
| 2 | What is the **work model**: every outcome, branch or state the work can reach, each of which needs an owner? | `outcomes.json` |
| 3 | Which **shared resources** collide if two agents use them at once (accounts, records, environments, files, branches)? | claims, caps |
| 4 | What is the **system of record**, and who may write to it? | the single record-writer, human gates |
| 5 | What **evidence can a machine check** (a file, a reply, a test result, a diff, a render)? | report gate, verifier checks |
| 6 | What is **irreversible** (sends, deletes, merges, payments, anything a person sees)? | human gates, hooks |

Then:

- Pick the **roles** you need from the function list in [method.md](method.md) §2. Most crews need an orchestrator, one judgement worker per lane and a verifier; add a fact gatherer, an explorer or a drafter only when the worksheet calls for them.
- Write a **role card** per role ([templates/role-card.md](../templates/role-card.md)).
- Run `python tools/crew_check.py manifest crew.json` until it passes.

## Illustrations, not presets

How the same six answers might look in different kinds of work. Each line is an illustration of the mapping; adjust it to your own work.

| Work | 1 · Work item | 2 · Work model (outcomes) | 3 · Collides | 4 · System of record | 5 · Machine-checkable evidence | 6 · Irreversible |
|---|---|---|---|---|---|---|
| Quality testing | an acceptance note or criterion | every decision path of the workflow under test | test accounts, shared records | the issue tracker | screenshots of the exact point, server replies | filing issues, actions on shared records |
| UX design | a design requirement or heuristic | every screen state: empty, loading, error, success, edge sizes | the shared design file, component library | the design system | rendered frames, accessibility and contrast checks | publishing to the shared library |
| Business analysis | a requirement or user story | every actor × goal × exception flow | stakeholder time, the shared glossary | the requirements document | traceability from each story to its source line | sending to the client |
| Full-stack feature | an acceptance criterion | every route, state and error path, front to back | the branch, the database, ports | the repository | tests, type checks, diff gate, a recorded run | merge, deploy, migrations |
| Back-end service | an endpoint or contract rule | every status code, retry and failure mode | the database, queues, keys | the repository and API contract | contract tests, logs, replayed requests | schema changes, deploys, data writes |
| Documents and research | a claim or section | every question the document must answer | the shared source list | the published document | each claim traced to a read source | publishing, sending |

## Where this has actually run

So you can weigh it honestly:

- **Run many times:** quality testing of live systems with a full crew (lead, fact gatherer, workers per lane, explorers, verifier, drafter, monitor, on-demand roles).
- **Run in production work:** one run of parallel crews (four crews, twelve animation pieces) against a reference bar; a five-seat planning panel; a five-viewpoint review panel with an adversarial pass and a vote before a fix enters a shared document pipeline.
- **A mapping only, not yet run by the author:** the UX design, business analysis, full-stack and back-end rows above.

## Picking the crew size

- One package, few items, no shared resources: **one agent**, plus the gates.
- Several independent lanes: a **lead**, one **worker per lane**, a **verifier**.
- Many outcomes nobody listed: add **explorers**, each owning a handful of outcomes.
- Facts must be read from a live system first: add a **fact gatherer** that runs before the lanes plan.
- Outgoing texts: add a **drafter** after the owner decides.
- Optional specialists (security pass, regression re-run, automation builder): **on-demand roles**, switched off by default and switched on only by the owner.
