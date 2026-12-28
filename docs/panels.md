# Panels, adversarial passes and build crews

Three ways to get several viewpoints without paying for a standing crew. Each comes from real use; the sample behind each is stated.

## 1. The planning panel (before the work is cut into lanes)

Five seats read the **same input** and each answers only from its own seat ([templates/panel.md](../templates/panel.md)):

| Seat | Answers |
|---|---|
| Business analyst | What is the need, who are the actors, what are the rules, what is missing or contradictory? |
| Quality engineer | What are the risks, what is in scope, which technique fits, what are the exit criteria? |
| Product owner | Why now, what ships first, what blocks acceptance, where is the done line? |
| Architect | Which systems, data and integrations, what constraints and failure points, which shared resources must not collide? |
| User-experience / content reviewer | Can a real user finish the task, does the language read well, are labels consistent? |

- **Pick the seats.** Default all five; a pure verification run uses analyst, quality and UX; a design question uses analyst, product and architect.
- **One model plays the seats in order** (analyst → product → architect → quality → UX) unless the input is large; then run the seats in parallel.
- **Each seat writes under 25 lines** with a verdict (`ready | ready with gaps | not ready`), findings with evidence, and questions for the owner. A seat cites what it read or writes "not confirmed".
- **Conflicts between seats go in a table** (point | seat A | seat B | evidence); open questions go to the owner.
- **Save `panel.md`** beside the work. The plan reads it; a revision re-runs one seat.
- The panel never does the work and never writes to the system of record.

*Used: built into the planning step of the author's testing crew since November 2026, at batch scope by the orchestrator and per package by each lead.*

## 2. The adversarial pass (before acting on a plan)

One pass by someone who does not want the plan to happen, to produce the version that survives ([templates/devil.md](../templates/devil.md)):

1. **Restate** the proposal in one sentence its owner would accept.
2. **Name the load-bearing assumption**, usually unstated ("the API is stable", "this is the slow part", "we can undo it").
3. **Attack in five directions**, in this order: premise, evidence, cost of being wrong, second-order effects, the best alternative (including "do nothing" and "do the crude version").
4. **Rank by cost if true**, not by likelihood.
5. **Give each objection a kill criterion**: the cheapest observation that settles it.
6. **One verdict**: proceed / proceed with named changes / stop and test first.

Three to six objections. **It must be able to say "it survives"**: a critic that always finds a fatal flaw is noise. It is advice, not a veto.

*Used: on supervision rules (it removed three effort metrics), on a film treatment (it found 5 of 9 beats breaking the treatment's own rule before anything was rendered), and inside the vote below.*

## 3. The vote before a fix enters a shared pipeline

When one fix would change every future output of a shared pipeline:

1. Collect the adjustments made since the last consolidation and find the root cause of each recurring pattern.
2. **Adversarial pass** with kill criteria and **predicted hit counts** across every document already built.
3. **Five viewpoints in parallel** (client reviewer, standard keeper, pipeline engineer, language editor, evidence auditor), each APPROVE or REJECT.
4. **The fix enters the pipeline only if** there is no kill from the adversarial pass, **at least 4 of 5 approve**, and an in-memory proof matches the predicted counts. Otherwise it stays local to the one output.
5. Report the vote table afterwards. No set-wide rebuild: existing outputs pick the rule up at their next deliberate rebuild.

*Used: in one document pipeline (requirements documents), from October 2026.*

## 4. Build or creative crews: one crew per piece

When output quality, not coverage, is the problem. Five conditions; leave one out and quality falls back:

1. **One crew per piece**, each in its own file and its own branch or worktree. Two crews never edit one file.
2. **A bar to beat**: the piece the owner already liked, written as checkable terms. No reference piece, no bar.
3. **Fixed rules in a contract** ([templates/contract.md](../templates/contract.md)): what may not move (timings, sizes, public API, honest-progress elements), the performance budget, the toolchain and house rules.
4. **Eyes on their own work**: an off-screen renderer (frames, contact sheet, screenshots, test output) so a crew sees its result without touching anyone's screen.
5. **The lead checks every result once** after merging and fixes what is off itself, one fix per fault.

Run shape: prepare one commit every crew starts from → one branch per crew → brief each from a gated template → **launch all crews in one message, in the background** → do nothing for them while they work → merge each as it reports → close everything → report per piece, plus what was not seen live.

Each crew does up to **3 render-review-fix rounds**; a fourth is polishing.

**Safety rule learned the hard way:** the render entry point must come first and **an unknown argument must do nothing**. In the origin run a crew started the program with a bare argument; the program read it as "install and run", and a test build overwrote the installed copy. Fix the product, not only the briefs.

*Used: one run, four crews, twelve animation pieces (November 2026). First pass without these conditions was judged "bad"; the second, with them, was accepted.*
