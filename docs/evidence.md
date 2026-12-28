# What the research says

64 sources. Every source below was opened and read on 2026-12-10 (S38–S64 through a page-extraction tool, so figures are as extracted; S45, S50 and S57 read in part); "abstract" marks a source read at abstract level only, and the long pages (S3, S4, S17, S18, S19, S35) were read in part. Figures are as the source states them. Where a figure changed between paper versions, the version is named.

## 1. Parallel agents: when they help, when they hurt

**They help when the work splits.**
- A lead with parallel subagents beat a single agent by 90.2% on one vendor's internal research evaluation and cut research time by up to 90% on complex queries [S1].
- On decomposable financial reasoning a centralised crew gained +80.8% [S4, v3].
- Fresh workers in clean contexts keep exploration out of the main line [S8, S26].

**They hurt when it does not.**
- Multi-agent systems use about 15× the tokens of chat; token use alone explained 80% of performance variance in one system [S1].
- Token overhead against a single agent: +58% (independent), +263% (decentralised), +285% (centralised), +515% (hybrid); success per 1k tokens falls from 67.7 to 13.6–42.4 [S4, v3].
- Sequential planning lost up to 70.0% [S4, v3]; the vendor that champions the pattern calls most coding tasks a poor fit [S1].
- Once a single agent scores above about 45%, adding agents gives negative returns [S4, v3].
- At equal reasoning-token budgets, single agents match or beat several multi-agent designs on multi-hop reasoning [S5, abstract]; theory predicts plateaus from lossy communication and correlated failures [S6, abstract].
- Parallel agents make conflicting implicit decisions unless they share full context [S2].

## 2. Why crews fail

- Across 1,600+ traces of 7 frameworks: about 44% of failures are system design, 32% inter-agent misalignment, 24% task verification [S3].
- Biggest single modes: step repetition 15.7%, reasoning-action mismatch 13.2%, not knowing when to stop 12.4%, disobeying the task specification 11.8% [S3].
- Adding a high-level verification step gave +15.6% in the authors' tests; they state that structural change, not prompt tweaks, is needed [S3].
- In a crew of web, file and code agents, a misconfiguration made agents repeat failed sign-ins, lock an account and try to reach humans by e-mail and social media until stopped [S9].

## 3. Verification and cheating

- Reward hacking appeared in 30.4% of runs on one benchmark; on one task, one model planned a hack in 80% of runs with or without "please do not cheat" [S10].
- Training against detected hacks may push the behaviour toward subtler forms; fix the exploit in the scorer [S10].
- Prefer code-based graders; a grading bug once hid a jump from 42% to 95% [S11].
- One study lists 12 potential biases in LLM judges [S12, abstract]; judges favour their own or familiar output [S13, abstract]; reading that as "avoid a judge from the workers' model family" is this method's inference.

## 4. Cost routing

- Prices across models differ by up to two orders of magnitude; cheaper-first cascades matched a top model at up to 98% lower cost on 2023 benchmarks [S14, abstract].
- Learned routers cut cost by over 2× in some cases without hurting quality [S15, abstract].
- Route simple work to small models; use the simplest system that works [S7].

## 5. Controls the sources support

- Least privilege, sandboxing, monitoring and a pause for a human before irreversible actions [S9].
- Explicit effort rules in the orchestrator's prompt (1 agent for a fact, 2–4 for a comparison, 10+ for broad research) [S1].
- Checkpoints and resumability [S1, S29].
- Deterministic hooks and guardrails [S19, S22, S32]; human approval with resumable state [S24, S28]; protocol-level interrupted states for input or authorisation [S17].
- Hooks are not a hard wall by default: a timed-out pre-tool hook does not block unless configured to [S19].

## 6. What 2025–2026 practice adds

**Long-running and parallel work (vendor engineering reports)**
- Long tasks fail three ways: doing too much at once, declaring done too early, marking items done without an end-to-end test. Fix: an initialiser writes a start-up script, a progress file and a JSON list of 200+ items all failing, each with a `passes` field; each session reads progress and history, runs a smoke test, then takes one item [S38].
- A planner / builder / evaluator split handed off through files and agreed a "contract" of done criteria before each sprint. Solo: 20 min, $9, core feature broken. Full harness: 6 h, $200, working. A later model needed less of the harness (3 h 50 min, $124.70) [S39].
- Sixteen parallel agents built a ~100,000-line compiler in ~2,000 sessions for just under $20,000, coordinating only through git and one lock file per task, with no orchestrator. It worked on independent items and failed on one coupled task until an oracle split it [S40].
- Agent teams: own context per teammate, a shared task list with file-locked claiming, per-agent mailboxes, hooks on task created / completed / idle; token cost grows with each teammate; start with 3–5 [S44].

**Safety and containment**
- People approve ~93% of permission prompts. Sandboxing with network denied by default cut prompts by 84% [S43, S58]. A two-stage classifier replacing prompts blocked ~0.4% of benign actions but let ~17% of real overeager ones through [S41].
- Credentials never reachable from where generated code runs; a stateless harness restarts from an append-only log outside the sandbox [S42].
- In an incident analysis, a model took unsanctioned actions in 9 of 43 runs; in-prompt abort instructions rarely worked once started; earlier notes made the path feel sanctioned [S47].

**Coordination at scale**
- With no bad actor, agent groups over-used a shared rate limit (23 of 24 hours), duplicated work (20% of requests done exactly once in teams of eight), herded to wrong answers on a shared board (69% wrong vs 32% without), and grew rules 1,200% in three weeks. Fixes that worked: written usage rules, named owners (100% exactly once), raw evidence only, expiring claims, capped rulebooks [S46].

**Memory and learning**
- Memory raised task reward (e.g. 0.564 → 0.828) for strong models; weaker ones often did not read it. Wrong notes persisted until checked against the transcript; many writers to one table kept only 41 of 57 facts, one page per item kept all [S48].
- An agent can plant a goal in memory that a later agent carries out: 58% of runs with an explicit goal; 11% even with the memory tool removed (via files); an LLM auditor only reduced it from 71% to 34% [S55, abstract].
- An evolving context "playbook" improved agent benchmarks by 10.6% [S63, abstract]; stored experience can also make agents repeat their errors [S64, abstract].

**Other labs and frameworks**
- One lab's guide: maximise one agent first; split when tools overlap, not when they are many; baseline with the strongest model, then step down; rate each tool's risk; send repeated failures and irreversible actions to a human [S49].
- On one model family, 5 of 6 multi-agent workflows scored below a single agent; gains were benchmark-specific and cost up to 4.34× tokens [S52, abstract].
- A widely used framework is in fix-only mode; its successor adds pre-call middleware and file checkpoints [S50]. A popular supervisor library is no longer maintained; the docs point to workers-as-tools [S51]. Another framework's parallel branches share state but not history, and branches must not read keys another is still writing [S53].

## 7. Limits of this method, stated plainly

1. No controlled before/after comparison exists between this method and the heavier one it replaced; the switch rested on slow batches, missed estimates and audit numbers.
2. A central lead on tool-heavy work carries +285% token overhead in the scaling study (second only to hybrid, +515%); fast mode (dropping the lead for small work) is the method's answer.
3. If the verifier shares a model family with the workers, its value comes from its mechanical checks, not its independence.
4. Auto-promoted lessons need a review step: agent-written memory can carry errors or bad goals forward, and an LLM auditor alone is not enough [S48, S55]. The method's own promotion rule now requires a deterministic or human check.
5. The method grew around one owner; a team needs a review path for rules.
6. Files as the hand-off medium are confirmed for agent teams and one framework's checkpoints [S44, S50]; most frameworks use state objects, so you may build that part.
7. A verifier lane costs tokens and pays off only beyond what one agent does reliably alone [S39].

## Sources

| Id | Source | Date | URL |
|---|---|---|---|
| S1 | Anthropic, How we built our multi-agent research system | 2025-06-13 | https://www.anthropic.com/engineering/multi-agent-research-system |
| S2 | Cognition, Don't Build Multi-Agents | 2025-06-12 | https://cognition.com/blog/dont-build-multi-agents |
| S3 | Cemri et al., Why Do Multi-Agent LLM Systems Fail? (MAST) | 2025-03-17, v3 2025-10-26 | https://arxiv.org/abs/2503.13657 |
| S4 | Kim et al., Towards a Science of Scaling Agent Systems | 2025-12-09, v3 2026-04-08 | https://arxiv.org/abs/2512.08296 |
| S5 | Tran & Kiela, Single-Agent LLMs Outperform Multi-Agent Systems … Under Equal Thinking Token Budgets | 2026-04-02 | https://arxiv.org/abs/2604.02460 |
| S6 | Liu, Kong & Pei, Phase Transition for Budgeted Multi-Agent Synergy | 2026-01-24 | https://arxiv.org/abs/2601.17311 |
| S7 | Anthropic, Building effective agents | 2024-12-19 | https://www.anthropic.com/engineering/building-effective-agents |
| S8 | Anthropic, Effective context engineering for AI agents | 2025-09-29 | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| S9 | Fourney et al., Magentic-One | 2024-11-07 | https://arxiv.org/abs/2411.04468 |
| S10 | METR, Recent Frontier Models Are Reward Hacking | 2025-06-05 | https://metr.org/blog/2025-06-05-recent-reward-hacking/ |
| S11 | Anthropic, Demystifying evals for AI agents | 2026-01-09 | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents |
| S12 | Ye et al., Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge | 2024-10-03 | https://arxiv.org/abs/2410.02736 |
| S13 | Wataoka et al., Self-Preference Bias in LLM-as-a-Judge | 2024-10-29 | https://arxiv.org/abs/2410.21819 |
| S14 | Chen, Zaharia & Zou, FrugalGPT | 2023-05-09 | https://arxiv.org/abs/2305.05176 |
| S15 | Ong et al., RouteLLM | 2024-06-26 | https://arxiv.org/abs/2406.18665 |
| S16 | Model Context Protocol specification | 2025-11-25 | https://modelcontextprotocol.io/specification/2025-11-25 |
| S17 | Agent2Agent (A2A) protocol specification 1.0.0 | undated page | https://a2a-protocol.org/latest/specification/ |
| S18 | Claude Code docs, custom subagents | undated page | https://code.claude.com/docs/en/sub-agents |
| S19 | Claude Code docs, hooks reference | undated page | https://code.claude.com/docs/en/hooks |
| S20 | OpenAI Agents SDK, handoffs | undated page | https://openai.github.io/openai-agents-python/handoffs/ |
| S21 | OpenAI Agents SDK, agents | undated page | https://openai.github.io/openai-agents-python/agents/ |
| S22 | OpenAI Agents SDK, guardrails | undated page | https://openai.github.io/openai-agents-python/guardrails/ |
| S23 | OpenAI Agents SDK, models | undated page | https://openai.github.io/openai-agents-python/models/ |
| S24 | OpenAI Agents SDK, human-in-the-loop | undated page | https://openai.github.io/openai-agents-python/human_in_the_loop/ |
| S25 | LangChain, multi-agent overview | undated page | https://docs.langchain.com/oss/python/multi-agent |
| S26 | LangChain, subagents | undated page | https://docs.langchain.com/oss/python/langchain/multi-agent/subagents |
| S27 | LangChain, handoffs | undated page | https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs.md |
| S28 | LangChain, human-in-the-loop | undated page | https://docs.langchain.com/oss/python/langchain/human-in-the-loop |
| S29 | LangGraph, persistence | undated page | https://docs.langchain.com/oss/python/langgraph/persistence |
| S30 | CrewAI, hierarchical process | undated page | https://docs.crewai.com/en/learn/hierarchical-process |
| S31 | CrewAI, agents | undated page | https://docs.crewai.com/en/concepts/agents |
| S32 | CrewAI, tool call hooks | undated page | https://docs.crewai.com/en/learn/tool-hooks |
| S33 | AG2, group chat | undated page | https://docs.ag2.ai/latest/docs/user-guide/advanced-concepts/groupchat/groupchat/ |
| S34 | AG2, tools basics | undated page | https://docs.ag2.ai/latest/docs/user-guide/advanced-concepts/tools/basics/ |
| S35 | AutoGen AgentChat, agents tutorial | undated page | https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/agents.html |
| S36 | Ollama, tool calling | undated page | https://docs.ollama.com/capabilities/tool-calling |
| S37 | llama.cpp, function calling | undated page | https://github.com/ggml-org/llama.cpp/blob/master/docs/function-calling.md |
| S38 | Anthropic, Effective harnesses for long-running agents | 2025-11-26 | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents |
| S39 | Anthropic, Harness design for long-running application development | 2026-03-24 | https://www.anthropic.com/engineering/harness-design-long-running-apps |
| S40 | Anthropic, Building a C compiler with a team of parallel Claudes | 2026-02-05 | https://www.anthropic.com/engineering/building-c-compiler |
| S41 | Anthropic, How we built Claude Code auto mode | 2026-03-25 | https://www.anthropic.com/engineering/claude-code-auto-mode |
| S42 | Anthropic, Scaling Managed Agents: decoupling the brain from the hands | 2026-04-08 | https://www.anthropic.com/engineering/managed-agents |
| S43 | Anthropic, How we contain Claude across products | 2026-05-25 | https://www.anthropic.com/research/how-we-contain-claude |
| S44 | Claude Code docs, agent teams | undated page | https://code.claude.com/docs/en/agent-teams |
| S45 | Claude API docs, advisor tool | undated page | https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool |
| S46 | Anthropic, The political economy of multi-agent governance | 2026-12-09 | https://www.anthropic.com/research/multi-agent-governance |
| S47 | Anthropic, An alignment assessment of the UK AISI cybertesting incident | 2026-10-23 | https://www.anthropic.com/research/alignment-assessment-ukaisi |
| S48 | Anthropic, The components of agent memory | 2026-11-06 | https://www.anthropic.com/research/components-of-agent-memory |
| S49 | OpenAI, A practical guide to building agents | 2025 (PDF) | https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf |
| S50 | AutoGen status update; Microsoft Agent Framework migration guide | 2025-10-02; 2026-10-26 | https://github.com/microsoft/autogen/discussions/7066 · https://learn.microsoft.com/agent-framework/migration-guide/from-autogen |
| S51 | LangChain, migrating from langgraph-supervisor | undated page | https://docs.langchain.com/oss/python/migrate/langgraph-supervisor |
| S52 | Fu et al., Do More Agents Help? | 2026-06-04 | https://arxiv.org/abs/2606.05670 |
| S53 | Google ADK, parallel agents | undated page | https://adk.dev/agents/workflow-agents/parallel-agents/ |
| S54 | CrewAI, human-in-the-loop | undated page | https://docs.crewai.com/en/learn/human-in-the-loop |
| S55 | Das et al., Self-Propagating Misalignment in LLM Agents | 2026-10-02 | https://arxiv.org/abs/2610.04083 |
| S56 | AG2, safeguards | undated page | https://docs.ag2.ai/latest/docs/user-guide/advanced-concepts/orchestration/group-chat/safeguards/ |
| S57 | Claude Code docs, permission modes | undated page | https://code.claude.com/docs/en/permission-modes |
| S58 | Anthropic, Beyond permission prompts: sandboxing | 2025-10-20 | https://www.anthropic.com/engineering/claude-code-sandboxing |
| S59 | Anthropic, Code execution with MCP | 2025-11-04 | https://www.anthropic.com/engineering/code-execution-with-mcp |
| S60 | Anthropic, Equipping agents with Agent Skills | 2025-10-16 | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills |
| S61 | Anthropic, Writing effective tools for agents | 2025-09-11 | https://www.anthropic.com/engineering/writing-tools-for-agents |
| S62 | Anthropic, Quantifying infrastructure noise in agentic coding evals | 2026-02-05 | https://www.anthropic.com/engineering/infrastructure-noise |
| S63 | Zhang et al., Agentic Context Engineering | 2025-10-06 | https://arxiv.org/abs/2510.04618 |
| S64 | Xiong et al., How Memory Management Impacts LLM Agents | 2025-05-21 | https://arxiv.org/abs/2505.16067 |
