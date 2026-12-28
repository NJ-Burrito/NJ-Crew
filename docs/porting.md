# Porting to any provider, framework or local model

The method needs six primitives. Any stack that has them, or lets you write them, can run it.

| # | Primitive | Why the method needs it |
|---|---|---|
| 1 | **Isolated-context spawn** | a worker starts clean and returns a summary, so exploration does not fill the lead's context |
| 2 | **Per-agent tool allowlist** | least privilege; only orchestrators spawn |
| 3 | **Per-agent model choice** | small tier for mechanical work, mid for judgement, top to orchestrate |
| 4 | **Pre-tool-call hook or guardrail** | the may-never list becomes code |
| 5 | **Human approval gate** | the owner decides before anything irreversible |
| 6 | **Handoff through files or state** | checkpoints a revision can restart from |

## What framework docs confirm

Read in the docs on 2026-12-10. "not confirmed" means the pages read did not state it, not that the feature is missing. Docs change: re-check before you rely on a parameter name.

| Primitive | Claude Code | OpenAI Agents SDK | LangChain / LangGraph | CrewAI | Microsoft Agent Framework | AG2 | Google ADK | Local (Ollama, llama.cpp) |
|---|---|---|---|---|---|---|---|---|
| 1 Isolated spawn | yes: sub-agents and teammates each get their own context [S18, S44] | partial: agent-as-tool; handoffs pass history unless filtered [S20, S21] | yes: sub-agent works in a clean context [S26] | not confirmed | not confirmed on pages read; nested workflows get isolated input/output [S50] | not confirmed: group chat shares one history [S33] | partial: parallel branches share state, not history [S53] | your own loop |
| 2 Tool allowlist | yes: `tools`, `disallowedTools` [S18] | partial: per-agent `tools` [S21] | yes: per-sub-agent `tools` [S26] | yes: per-agent `tools` [S31] | not confirmed | partial: tools registered per agent [S34] | not confirmed | your own loop |
| 3 Per-agent model | yes [S18] | yes, any OpenAI-compatible endpoint [S23] | yes [S26] | yes: `llm` [S31] | not confirmed | partial [S34] | not confirmed | your router [S36, S37] |
| 4 Pre-tool hook | yes: PreToolUse, deny by exit 2; task hooks for teams [S19, S44] | yes: tool input guardrails [S22] | yes: per-tool interrupts [S28] | yes: pre-tool-call hook [S32] | yes: middleware that skips the call [S50] | partial: block / mask / warn on tool input and output; pre-execution not confirmed [S56] | not confirmed | your own loop |
| 5 Human gate | yes: permission modes, prompts surface in the lead, escalation after repeated denials [S41, S44, S57] | yes: `needs_approval`, resumable state [S24] | yes: approve / edit / reject [S28] | partial: task-level approval, not per tool [S54] | yes: request/response pause, tool approval [S50] | not confirmed | not confirmed | your own loop |
| 6 Files / state | yes (files) for teams: task list with locked claiming, mailboxes [S44] | state: serialisable run state [S24] | state: graph state, checkpointer [S27, S29] | not confirmed | yes (files): file checkpoint storage [S50] | shared message history [S33] | state: one output key per branch [S53] | your own files |

**Status notes (2026-12-10):** AutoGen receives fixes only and its successor is Microsoft Agent Framework [S50]. The `langgraph-supervisor` library is no longer maintained; LangChain points to workers-as-tools [S51]. Google ADK marks its template workflows as superseded by graph-based workflows [S53]. Claude Code agent teams are experimental and off by default [S44].

Sources: [evidence.md](evidence.md).

## Notes per stack

- **Vendor agent SDKs.** Use agent-as-tool (or its equivalent) for workers rather than full handoffs when you want isolation; filter what passes on a handoff. A guardrail that runs in parallel may let a call start before it trips; use the blocking mode for gates.
- **Graph frameworks.** Shared state is the handoff; still write each stage's result to a file or store you can read without the framework, so a run can be resumed or audited outside it.
- **Group-chat frameworks.** Every agent sees every message, which is the opposite of isolation. Cap the rounds, restrict who may follow whom, and keep long work out of the shared thread.
- **Local models.** Ollama and llama.cpp give tool calling; the agent loop, the per-role routing, the allowlist and the hooks are your code. Run a small model and a larger one behind the same OpenAI-compatible API and route by role. llama.cpp disables parallel tool calls by default, and heavy KV-cache quantisation degrades tool calling: put the small model through a gate before trusting it as a worker.
- **Agent teams.** A teammate starts in the lead's permission mode, so narrow the lead before spawning; use the task-completed hook as a gate [S44].
- **Advisor primitive.** Where the runtime offers a stronger advisor model inside the same request, cap its calls per conversation yourself [S45].
- **Mixed vendors.** Use a different model family for the verifier than for the workers where you can; judges favour output that looks like their own.

## Minimal loop, in any language

```
plan = lead.plan(items, outcomes)                 # writes items.json, outcomes.json, plan.json
assert gate("plan") and gate("prove-the-path")
for lane in plan.lanes:                           # one wave, in the background, capped
    spawn(worker, model=tier_for(worker), tools=card(worker).tools, brief=brief(lane), lease=lane.minutes)
for report in as_completed():                     # review each as it lands
    problems = gate("report", report)
    if problems: send_back_once_or_replace(report, problems)
review = lead.review(reports); assert gate("verifier", review)
decisions = owner.decide(review)                  # stored as files
drafts = drafter.draft(decisions); owner.approve_preview(drafts)
record_writer.file(drafts, idempotency_key=...)   # the only write to the system of record
lessons.learn(run)                                # background, never on the critical path
```
