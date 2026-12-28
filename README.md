<p align="center"><a href="https://nj-burrito.github.io/NJ-Crew/"><img src="assets/banner.webp" alt="A canal lock at dusk. A lead in a yellow coat and three rowers bring two crates to a gate. The keeper frowns, because one crate carries no light. When both do, she smiles, the gate opens, and a person waits behind it to decide." width="100%"></a></p>

<p align="center"><a href="https://nj-burrito.github.io/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/signature/nj-signature-dark.gif">
  <img src="brand/signature/nj-signature-light.gif" alt="Nader Alzghoul's signature" width="360">
</picture></a></p>

# NJ-Crew

<p><img src="site/logo/mark.svg" width="64" align="left" alt="NJ-Crew logo">
<b>A free method for running a team of AI agents and checking every “done”.</b><br>
Any AI provider, any agent framework, local models, any kind of work.</p>
<br clear="left">

**[See it on the website](https://nj-burrito.github.io/NJ-Crew/)** · [العربية](README.ar.md)

**Start with one message.** Paste this into the AI you already use:

> Read AGENTS.md in https://github.com/NJ-Burrito/NJ-Crew and follow it as the lead. Ask me what the job is and what “done” means. Use one agent unless the work really splits.

---

## ⚡ In 30 seconds

- 🧍 **Start with one agent.** Add more only when the work splits into independent parts.
- 🎭 **Give each agent one job and only the tools that job needs.**
- 🧮 **Put the rules in scripts, not in prompts.** Prompts get ignored; a script that fails cannot be talked round.
- 🔍 **One agent checks the others.** It can refuse a result, never rewrite it.
- 🙋 **Agents draft, a human decides, one role writes.**
- 📁 **Every step leaves a file**, so a fix re-runs one step, not everything.
- 🧠 **Every mistake becomes a rule, and a repeated mistake becomes code.**

---

## 🗺️ How a run flows

<p align="center"><img src="assets/flow.png" width="100%" alt="How a run flows, left to right. You say what the job is and what done means. The lead gives every item one owner. Workers do the work side by side. The gate refuses a report that is incomplete. The verifier checks the evidence and never rewrites. You approve, edit or reject."></p>

---

## 🚀 Start here

| You are… | Read this | Time |
|---|---|---|
| 👤 A person who wants the idea | this page, then [docs/method.md](docs/method.md) | 10 min |
| 🛠️ Setting up a crew for your own work | [docs/adapting.md](docs/adapting.md), then [examples/](examples/) | 30 min |
| 🔌 Porting to your AI stack or local models | [docs/porting.md](docs/porting.md) | 10 min |
| 🤖 An AI agent | [AGENTS.md](AGENTS.md), [rules.json](rules.json), [schemas/](schemas/) | — |

---

## 📏 The 14 rules

| # | Rule | In one line |
|---|---|---|
| 1 | 🧍 Default to one agent | A crew costs far more and loses on step-by-step work |
| 2 | 🎭 Roles by function, models last | The smallest model that passes the gate; escalate once |
| 3 | 🔒 Least privilege | Only the lead spawns; one role writes; hooks enforce it |
| 4 | 🧩 Plan from the work's shape | Every item in one lane, every outcome has an owner |
| 5 | ✅ Prove the path once | One real pass before the whole crew starts |
| 6 | 🌊 One capped background wave | All workers at once, numbers in code, the lead never blocks |
| 7 | 🧮 Rules are code | A rule broken twice becomes a script that fails |
| 8 | 🔍 A verifier that refuses | Mechanical checks first; "done" means every part |
| 9 | 🙋 The human decides | Agents draft; a human approves; one role files |
| 10 | 📁 Checkpoints are files | Each step reads the last step's file |
| 11 | 🧱 Walls, not workarounds | One fix per error, then stop and write down why |
| 12 | 👀 A script watches | Liveness by file timestamps, not by what agents say |
| 13 | 🧠 Learning with teeth | No lesson without a "why"; repeats become code |
| 14 | 🏁 Finish and close | Every item done, explained or handed off; nothing left running |

Each rule, the failure behind it, and what was tried and dropped: [docs/method.md](docs/method.md).

---

## 📚 What's inside

**🧭 Method**
- [docs/method.md](docs/method.md): the 14 rules
- [docs/adapting.md](docs/adapting.md): a six-question worksheet that turns any kind of work into a crew
- [docs/supervising.md](docs/supervising.md): how to brief, check and time-box agents
- [docs/panels.md](docs/panels.md): planning panel, adversarial pass, team vote, build crews

**🛡️ Safety**
- [docs/gates.md](docs/gates.md): stopping agents from faking "done"

**🔬 Evidence**
- [docs/evidence.md](docs/evidence.md): what research says, for and against, with sources
- [docs/field-notes.md](docs/field-notes.md): dated real failures and the rule each produced

**🔌 Porting**
- [docs/porting.md](docs/porting.md): what each framework and local-model runtime supports

**🤖 For machines**
- [AGENTS.md](AGENTS.md), [rules.json](rules.json), [schemas/](schemas/), [llms.txt](llms.txt)

**🧰 Tools and templates**
- [tools/crew_check.py](tools/crew_check.py), [templates/](templates/), [examples/](examples/)

---

## ▶️ How to run

**Needs:** Python 3.9 or later. Nothing to install, no model calls, no network.

```bash
python tools/crew_check.py --selftest                                         # ✅ prove it works here
python tools/crew_check.py manifest examples/crew.example.json                # 🎭 is the crew well formed?
python tools/crew_check.py plan examples/run --manifest examples/crew.example.json      # 🧩 every item and outcome owned?
python tools/crew_check.py estimate examples/run --manifest examples/crew.example.json  # ⏱️ minutes per lane, longest lane
python tools/crew_check.py report examples/run/reports/lane-1.json \
  --manifest examples/crew.example.json --items examples/run/items.json      # 🔍 is this report complete?
python tools/crew_check.py watch examples/run --stall-min 100000              # 👀 stalled or odd workers? (use your real stall bound, e.g. 30, on a live run)
python tools/crew_check.py claim run/ account:A --by lane-1                   # 🔐 take a shared resource (second claimant refused)
python tools/crew_check.py release run/ account:A --by lane-1
python tools/crew_check.py lesson run/lessons.jsonl --rule "Wait for the save reply" --why "a read came back stale" --run r1
```

**Exit codes:** `0` PASS · `1` FAIL (one problem per line) · `2` usage error.

**What the checker covers:** the manifest, plan, estimate, report, watch, claim and lesson gates. The prove-the-path, lease, budget and done gates are described in [docs/gates.md](docs/gates.md); you write those for your own stack.

**To use it on your own work:**
1. Answer the worksheet in [docs/adapting.md](docs/adapting.md).
2. Copy [examples/crew.example.json](examples/crew.example.json) and adapt it.
3. Run `manifest` and `plan` until they pass.
4. Wire `report` and `watch` into your agent framework's hooks ([docs/porting.md](docs/porting.md)).

---

## 🧪 Where it has been used

| Status | Work |
|---|---|
| ✅ Used many times | Testing live systems with a full crew: lead, fact gatherer, workers per lane, explorers, verifier, drafter, monitor |
| ✅ Used in real work | Build and creative crews (one run, four crews, twelve pieces); a five-seat planning panel; a five-view review vote for a document pipeline |
| 🗺️ Mapped, not yet run by the author | UX design, business analysis, full-stack and back-end work ([docs/adapting.md](docs/adapting.md)) |

---

## 🧱 Technologies

- 🐍 **Python 3**, standard library only, for the checker.
- 📄 **JSON** and **JSON Schema** (draft 2020-12) for the manifest, plans, reports and lessons.
- 📝 **Markdown** for the method and templates.
- 🌐 **Plain HTML, CSS and JavaScript** for the website. `python media/build_site.py` writes both languages from one table of words.
- 🎨 **SVG, Chrome and ffmpeg** for the pictures: the logo, the banner and the flow figure come from `media/build_art.py`.
- 🔌 **Not tied to any provider:** [docs/porting.md](docs/porting.md) covers Claude Code, the OpenAI Agents SDK, LangChain/LangGraph, CrewAI, Microsoft Agent Framework (AutoGen's successor), AG2, Google ADK, and Ollama or llama.cpp.

## 🗂️ Layout

```
NJ-Crew/
├─ README.md        you are here (README.ar.md in Arabic)
├─ AGENTS.md        instructions for AI agents
├─ llms.txt         machine index
├─ rules.json       the 14 rules, machine-readable
├─ docs/            method · adapting · supervising · panels · gates · porting · evidence · field-notes
├─ schemas/         crew · items · outcomes · plan · report · lesson
├─ templates/       role card · brief · report · wall · hand-off · run folder · panel · adversarial pass · contract
├─ examples/        a crew manifest and a run that pass every gate
├─ tools/           crew_check.py
├─ site/            the website, the logo set and the fonts
├─ media/           build_site.py · build_art.py (rebuild the website and the pictures)
├─ assets/          banner · flow figure
└─ brand/           signature
```

## ✍️ Author

**Nader Alzghoul**, from his own day-to-day multi-agent work, with research from 2023–2026.

## 📄 Licence

MIT, see [LICENSE](LICENSE). The website uses [NJ-Font](https://nj-burrito.github.io/NJ-Font/) under the [SIL Open Font License](site/fonts/OFL.txt).
