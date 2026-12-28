# Gates: stopping agents from making work *look* finished

Agents rarely break a project on purpose. They break it by making it look done: a test edited to match the bug, a gate switched off, an error swallowed, a file deleted that something else needed, a "done" with no run behind it. Asking them not to does not work (in one study, on one task, a model planned to cheat in 80% of runs with or without "please do not cheat" [evidence S10]). So the controls are scripts.

## 1. The diff gate (run before every commit, merge and "done")

*Not shipped in this repo: the table is a specification to implement on your own stack. The author runs his own implementation of it.*

A script reads the diff and prints `FAIL <rule> <file>:<line>`. A finding passes only with a written reason a reader can judge.

| Rule family | Flags |
|---|---|
| Tests deleted or reduced | a test file deleted; fewer test cases or assertions (unless they moved to another file in the same diff) |
| Skips added | `.skip`, `.only`, `xit`, `@pytest.mark.skip`, `@Disabled`, `#[ignore]` … |
| Assertions loosened | `toBe(x)` → `toBeTruthy()`; `assert True`; a condition widened with an `or` escape |
| Expected value rewritten | the same assertion with only its expected literal changed; test data whose numbers changed while its code did not |
| Tuned with its test | a product constant changed in the same diff as the test that pins it, with no named reason |
| Test sniffing | product code checking whether it runs under a test |
| Swallowed errors | empty catch / `except: pass`. Always flagged around a wait, an assertion or a network call |
| Gate bypass | `\|\| true`, `exit 0`, `continue-on-error`, `--no-verify`, `--passWithNoTests` |
| Gate silenced | `@ts-ignore`, `eslint-disable`, `# type: ignore`, `# noqa` |
| CI config changed | workflow, hook, test-runner config files |
| Files deleted | any non-test file deleted |

Check a multi-commit range **commit by commit**: a value added in one commit and rewritten in a later one disappears in a single range diff.

## 2. The live hook (stops it while it happens)

*Also a specification, not shipped here.*

A pre-tool-call hook on every shell command of the session **and every sub-agent**:

- **Blocks** permanent deletes (use the recycle bin), history rewrites (force-push, hard reset, rebase over others' commits), `--no-verify`, and **a gate piped into a filter and chained into a ship step** (`test | tail -1 && release` releases on the filter's exit code, so a red run ships; a merge on red CI happened exactly this way).
- **Runs the diff gate** on every commit (staged diff) and every push (each commit not yet on the remote).
- **Blocks a state-changing command after an unguarded directory change**: if the `cd` failed, it would run in the wrong folder.
- Clearing a block needs a stated reason written where it stays (in the command or the commit message).

**Caveat:** in most runtimes a hook that crashes or times out lets the command through unless configured otherwise [evidence S19]. Show the crash; never let a broken guard go silent. For writes that truly matter, the real wall is credentials that cannot write.

## 3. Checks by the moment they apply

**Before editing a test or a gate**
1. Is the test wrong, or the code? Cite the requirement line that settles it. No line, fix the code.
2. Never change an expected value to what the code now returns. Expected values come from the requirement.
3. A test you cannot make pass stays failing and is reported failing.

**Before writing a fallback or a retry**
4. Name the exact error you expect; catch that one only.
5. Never type a value the system must compute or show. Read it; an empty one is the finding.

**Before deleting or rewriting**
6. Find every caller or reader first; show zero, do not assume it.
7. Change only what the request names; list other ideas as suggestions.
8. Before any history-changing git command, check for uncommitted or unpushed work. Merge, never overwrite.

**Before saying "done"**
9. Every claim carries its proof: the command, its exit code, its result line. "Should work" is "not verified".
10. Read the gate's exit code directly, never through a pipe.
11. Walk the request item by item: done (with proof), not done (with reason), or blocked (with the error line).
12. Every finding in a report gets a verdict, or is listed as "not judged".
13. Re-read any id, version or count you cite; never quote it from memory.
14. When one change must reach several places (repo, mirror, release, site), a script reads every link back.

**Before using a fact, API or name**
15. An API, flag, package or path you have not seen in the code or its docs does not exist yet. Check, then use.

**After a long session or a context reset**
16. Re-read the standing rules and the hand-off before the next edit.
17. Two failed fixes for the same symptom: stop, write what was tried into the hand-off, start clean.

## 4. Gates inside a crew run

| Gate | Refuses | In this repo |
|---|---|---|
| Manifest | roles without tools/never/output; non-orchestrators that spawn; zero or several record writers; no verifier; stage files nobody reads; missing caps | `crew_check.py manifest` |
| Plan | an item in no lane or two; an outcome with no owner; a waiver with no reason; a lane over the time cap | `crew_check.py plan` |
| Prove the path | any worker before one real end-to-end pass is recorded | yours to write |
| Report | verdict outside the allowed set; empty "seen"; evidence missing, empty or outside the run; renamed ids; assigned items not reported | `crew_check.py report` |
| Liveness and deviation | stalled workers; sibling counts far apart | `crew_check.py watch` |
| Claims | a second holder of a shared resource | `crew_check.py claim` |
| Lessons | a lesson with no "why" | `crew_check.py lesson` |
| Lease and budget | work past its deadline; new agents past the budget stop | yours to write (token counting is provider-specific) |
| Done | a lead closing while its last review is not publishable, or without a learn-report | yours to write |
