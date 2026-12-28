"""NJ-Crew checker: the rules a model should not have to count, as code. Python 3.9+, standard library only.

usage:
  python tools/crew_check.py manifest <crew.json>
  python tools/crew_check.py plan <run-dir> [--manifest <crew.json>]   # items.json, outcomes.json, plan.json
  python tools/crew_check.py estimate <run-dir> --manifest <crew.json> [--history <history.jsonl>]
  python tools/crew_check.py watch <run-dir> --stall-min <minutes>     # liveness by file time + sibling deviation
  python tools/crew_check.py report <report.json> --manifest <crew.json> --items <items.json>
  python tools/crew_check.py claim <run-dir> <item> --by <role>        # exclusive; a second claimant is refused
  python tools/crew_check.py release <run-dir> <item> --by <role>
  python tools/crew_check.py lesson <lessons.jsonl> --rule "..." --why "..." [--scope "..."] [--run RUN] [--approved-by WHO]
  python tools/crew_check.py --selftest

Exit 0 = PASS, 1 = FAIL (each problem printed on its own line), 2 = usage error.
No model is called and nothing leaves the machine.
"""
import argparse
import hashlib
import json
import os
import sys
import statistics
import tempfile
import time

FUNCTIONS = {"orchestrator", "advisor", "judgement", "mechanical", "verifier", "drafter", "monitor"}
TIERS = {"top", "mid", "small", "script"}
TOOLS = {"read", "write", "shell", "web", "spawn"}
ROLE_KEYS = ("id", "function", "tier", "tools", "never", "output")
CAP_KEYS = ("max_packages_parallel", "max_agents_per_item", "max_sendbacks", "max_lease_min", "budget_warn", "budget_stop")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def manifest_problems(m):
    p = []
    roles = m.get("roles") or []
    if not roles:
        return ["no roles"]
    ids = [r.get("id") for r in roles]
    if len(ids) != len(set(ids)):
        p.append("role ids are not unique")
    for r in roles:
        rid = r.get("id", "?")
        p += [f"role {rid}: missing '{k}'" for k in ROLE_KEYS if k not in r]
        if r.get("function") not in FUNCTIONS:
            p.append(f"role {rid}: function must be one of {sorted(FUNCTIONS)}")
        if r.get("tier") not in TIERS:
            p.append(f"role {rid}: tier must be one of {sorted(TIERS)}")
        bad = set(r.get("tools", [])) - TOOLS
        if bad:
            p.append(f"role {rid}: unknown tools {sorted(bad)}")
        if "spawn" in r.get("tools", []) and r.get("function") != "orchestrator":
            p.append(f"role {rid}: only an orchestrator may spawn")
        if r.get("function") == "advisor" and set(r.get("tools", [])) - {"read"}:
            p.append(f"role {rid}: an advisor reads only; it is never a worker")
        if r.get("function") in ("verifier", "drafter") and r.get("writes_record"):
            p.append(f"role {rid}: a {r['function']} never writes to the system of record")
        if not r.get("never"):
            p.append(f"role {rid}: 'never' list is empty")
    writers = [r["id"] for r in roles if r.get("writes_record")]
    if len(writers) != 1:
        p.append(f"exactly one role writes to the system of record, found {len(writers)}: {writers}")
    elif next(r for r in roles if r["id"] == writers[0]).get("function") != "orchestrator":
        p.append(f"role {writers[0]}: the record writer must be an orchestrator, not a worker")
    if writers and not m.get("human_gates"):
        p.append("a role writes to the system of record but no human gate is declared")
    if not any(r.get("function") == "verifier" for r in roles):
        p.append("no verifier role: every crew has one role that checks the others and cannot rewrite them")
    stages = m.get("stages") or []
    files = {s.get("file") for s in stages}
    readers_ok = set(ids) | {"human"}
    for s in stages:
        if s.get("writer") not in ids:
            p.append(f"stage {s.get('file')}: writer '{s.get('writer')}' is not a role")
        if not s.get("readers"):
            p.append(f"stage {s.get('file')}: nobody reads it")
        for rd in s.get("readers", []):
            if rd not in readers_ok:
                p.append(f"stage {s.get('file')}: reader '{rd}' is not a role or 'human'")
    for r in roles:
        if r.get("output") and r["output"] not in files:
            p.append(f"role {r.get('id')}: output '{r['output']}' is not a declared stage file")
    caps = m.get("caps") or {}
    for k in CAP_KEYS:
        if not isinstance(caps.get(k), (int, float)) or caps[k] <= 0:
            p.append(f"caps.{k}: missing or not a positive number")
    if not p and caps["budget_warn"] >= caps["budget_stop"]:
        p.append("caps.budget_warn must be below caps.budget_stop")
    if not m.get("gates"):
        p.append("no gates declared: rules a model must not count belong in scripts")
    if not m.get("verdicts"):
        p.append("no verdicts declared")
    return p


def report_problems(rep, m, items, base):
    p = []
    allowed = set(m.get("verdicts", []))
    known = set(items)
    seen_ids = set()
    for k in ("agent", "items"):
        if k not in rep:
            p.append(f"report: missing '{k}'")
    for it in rep.get("items", []):
        iid = it.get("id", "?")
        seen_ids.add(iid)
        if iid not in known:
            p.append(f"item {iid}: not in the work list (ids are never renamed)")
        if it.get("verdict") not in allowed:
            p.append(f"item {iid}: verdict '{it.get('verdict')}' not in {sorted(allowed)}")
        for k in ("seen", "interpretation"):
            if not str(it.get(k, "")).strip():
                p.append(f"item {iid}: empty '{k}'")
        if it.get("verdict") == "blocked":
            if not str(it.get("reason", "")).strip():
                p.append(f"item {iid}: blocked with no reason")
            continue
        ev = it.get("evidence") or []
        if not ev:
            p.append(f"item {iid}: no evidence")
        for e in ev:
            f = os.path.normpath(os.path.join(base, e))
            nb = os.path.normpath(base)
            if os.path.commonpath([f, nb]) != nb:
                p.append(f"item {iid}: evidence '{e}' is outside the run folder")
            elif not os.path.isfile(f) or os.path.getsize(f) == 0:
                p.append(f"item {iid}: evidence '{e}' is missing or empty")
    p += [f"item {i}: assigned but not reported" for i in sorted(known - seen_ids)]
    return p


def plan_problems(run, m=None):
    p = []
    items = load(os.path.join(run, "items.json"))
    plan = load(os.path.join(run, "plan.json"))
    outcomes = load(os.path.join(run, "outcomes.json")) if os.path.isfile(os.path.join(run, "outcomes.json")) else []
    lanes = plan.get("lanes") or []
    if not lanes:
        return ["plan: no lanes"]
    where = {}
    for ln in lanes:
        for i in ln.get("items", []):
            where.setdefault(i, []).append(ln.get("id"))
        if not ln.get("work"):
            p.append(f"lane {ln.get('id')}: no declared work, so its time box cannot be computed")
    for i in items:
        if i not in where:
            p.append(f"item {i}: in no lane")
        elif len(where[i]) > 1:
            p.append(f"item {i}: in {len(where[i])} lanes {where[i]}")
    p += [f"lane item {i}: not in items.json" for i in where if i not in items]
    lane_ids = {ln.get("id") for ln in lanes}
    explorers = set(plan.get("explorers", []))
    for o in outcomes:
        own = str(o.get("owner", ""))
        kind, _, name = own.partition(":")
        if own == "waived":
            if not str(o.get("reason", "")).strip():
                p.append(f"outcome {o.get('id')}: waived with no reason")
        elif kind == "lane" and name in lane_ids or kind == "explorer" and name in explorers:
            continue
        else:
            p.append(f"outcome {o.get('id')}: owner '{own}' is not a lane, a declared explorer or 'waived'")
    if m and m.get("estimate"):
        cap = m["caps"]["max_lease_min"]
        for ln in lanes:
            if lane_estimate(ln, m["estimate"])[0] * m["estimate"].get("lease_factor", 1.25) > cap:
                p.append(f"lane {ln.get('id')}: needs more than the {cap}-minute cap; split it into two lanes")
    return p


def lane_estimate(lane, est):
    """Minutes = setup + weight x count for each declared kind of work, + per-item minutes. Lease = minutes x factor, clamped."""
    work = dict(lane.get("work") or {})
    work.setdefault("item", len(lane.get("items", [])))
    w = est.get("per", {})
    minutes = est.get("setup", 0) + sum(w.get(k, 0) * n for k, n in work.items())
    lease = min(max(minutes * est.get("lease_factor", 1.25), est.get("min", 15)), est.get("max", 45))
    return round(minutes, 1), round(lease, 1)


def calibration(history_path, kind="lane"):
    """Median of actual/predicted over the last 8 samples of a kind, used only from 3 samples, clamped 0.33-3."""
    if not history_path or not os.path.isfile(history_path):
        return 1.0, 0
    with open(history_path, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f if x.strip()]
    ratios = [r["actual"] / r["predicted"] for r in rows if r.get("kind", "lane") == kind and r.get("predicted")][-8:]
    if len(ratios) < 3:
        return 1.0, len(ratios)
    return min(max(statistics.median(ratios), 0.33), 3.0), len(ratios)


def estimate(run, m, history=None):
    plan = load(os.path.join(run, "plan.json"))
    factor, n = calibration(history)
    rows = []
    for ln in plan.get("lanes", []):
        minutes, lease = lane_estimate(ln, m.get("estimate", {}))
        rows.append((ln.get("id"), round(minutes * factor, 1), lease))
    longest = max((r[1] for r in rows), default=0)
    return rows, longest, factor, n


def watch(run, stall_min, now=None):
    """A: liveness by file modification time. C: sibling deviation in both directions; zero is only the loudest case."""
    p = []
    now = now or time.time()
    rep_dir = os.path.join(run, "reports")
    counts = {}
    for name in sorted(os.listdir(rep_dir)) if os.path.isdir(rep_dir) else []:
        f = os.path.join(rep_dir, name)
        if (now - os.path.getmtime(f)) / 60 > stall_min:
            p.append(f"{name}: no write for more than {stall_min} min: stalled, whatever the agent says")
        if name.endswith(".json"):
            rep = load(f)
            counts[name] = len(rep.get("findings", rep.get("unlisted_observations", [])))
    if len(counts) >= 2:
        hi = max(counts.values())
        for name, c in counts.items():
            if c == 0 and hi > 0:
                p.append(f"{name}: 0 findings while a sibling has {hi}: a fault until explained")
            elif c and hi / c >= 3:  # the source case: 12 against 47 must be raised
                p.append(f"{name}: {c} findings against a sibling's {hi}: ask for the cause, not a re-run")
    return p


def claim(run, item, by):
    d = os.path.join(run, "claims")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, hashlib.sha1(item.encode("utf-8")).hexdigest()[:16] + ".json")
    try:
        fd = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return [f"claim {item}: already held by {load(f).get('by')}"]
    with os.fdopen(fd, "w", encoding="utf-8") as h:
        json.dump({"item": item, "by": by}, h)
    return []


def release(run, item, by):
    f = os.path.join(run, "claims", hashlib.sha1(item.encode("utf-8")).hexdigest()[:16] + ".json")
    if not os.path.isfile(f):
        return [f"release {item}: no claim"]
    if load(f).get("by") != by:
        return [f"release {item}: held by {load(f).get('by')}, not {by}"]
    os.replace(f, f + ".released")  # kept, never deleted: the trail of who held what
    return []


def lesson(path, rule, why, scope, run, approved_by=""):
    if not why.strip():
        return ["lesson refused: a lesson without a 'why' cannot be judged later"], None
    key = " ".join(rule.lower().split())
    lid = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    runs = set()
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            runs = {json.loads(line).get("run") for line in f if line.strip() and json.loads(line).get("id") == lid}
    repeat = bool(runs - {run})
    # a lesson becomes active only by a named approval: agent-written memory can carry errors forward (evidence S48, S55)
    status = "active" if approved_by else "candidate"
    rec = {"id": lid, "rule": rule, "why": why, "scope": scope, "run": run, "status": status, "repeat": repeat}
    if approved_by:
        rec["approved_by"] = approved_by
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    note = "REPEAT: seen in another run; move this rule into code or a gate" if repeat else "recorded"
    note += f" ({status})"
    return [], note


def selftest():
    here = os.path.dirname(os.path.abspath(__file__))
    ex = os.path.join(here, "..", "examples")
    m = load(os.path.join(ex, "crew.example.json"))
    assert manifest_problems(m) == [], manifest_problems(m)
    bad = json.loads(json.dumps(m))
    bad["roles"][2]["tools"].append("spawn")
    assert any("only an orchestrator may spawn" in x for x in manifest_problems(bad))
    bad = json.loads(json.dumps(m))
    for r in bad["roles"]:
        r["writes_record"] = r["function"] == "verifier"
    assert any("never writes to the system of record" in x for x in manifest_problems(bad))
    bad = json.loads(json.dumps(m))
    bad["roles"] = [r for r in bad["roles"] if r["function"] != "verifier"]
    assert any("no verifier" in x for x in manifest_problems(bad))
    bad = json.loads(json.dumps(m))
    bad["caps"]["budget_warn"] = bad["caps"]["budget_stop"]
    assert any("budget_warn" in x for x in manifest_problems(bad))
    run = os.path.join(ex, "run")
    items = load(os.path.join(run, "items.json"))
    rep = load(os.path.join(run, "reports", "lane-1.json"))
    assert report_problems(rep, m, items, run) == [], report_problems(rep, m, items, run)
    bad = json.loads(json.dumps(rep))
    bad["items"][0]["id"] = "C1"
    bad["items"][1]["evidence"] = ["../outside.png"]
    bad["items"][1]["verdict"] = "looks fine"
    got = report_problems(bad, m, items, run)
    for want in ("not in the work list", "outside the run folder", "not in [", "assigned but not reported"):
        assert any(want in x for x in got), (want, got)
    assert plan_problems(run, m) == [], plan_problems(run, m)
    rows, longest, factor, _ = estimate(run, m)
    assert rows and longest == max(r[1] for r in rows) and factor == 1.0
    with tempfile.TemporaryDirectory() as t:
        json.dump(["I-1", "I-2", "I-3"], open(os.path.join(t, "items.json"), "w"))
        json.dump({"lanes": [{"id": "a", "items": ["I-1", "I-2"], "work": {"setup_runs": 1}},
                             {"id": "b", "items": ["I-2", "I-9"], "work": {"item": 40}}]}, open(os.path.join(t, "plan.json"), "w"))
        json.dump([{"id": "O-1", "owner": "lane:a"}, {"id": "O-2", "owner": "waived"}, {"id": "O-3", "owner": "nobody"}],
                  open(os.path.join(t, "outcomes.json"), "w"))
        got = plan_problems(t, m)
        for want in ("I-3: in no lane", "I-2: in 2 lanes", "I-9: not in items.json", "waived with no reason", "'nobody'", "split it"):
            assert any(want in x for x in got), (want, got)
        h = os.path.join(t, "history.jsonl")
        with open(h, "w") as f:
            f.writelines(json.dumps({"kind": "lane", "predicted": 10, "actual": a}) + "\n" for a in (20, 20, 30, 20))
        assert calibration(h) == (2.0, 4)
        rd = os.path.join(t, "reports"); os.makedirs(rd)
        for name, n in (("a.json", 0), ("b.json", 12), ("c.json", 47)):
            json.dump({"findings": list(range(n))}, open(os.path.join(rd, name), "w"))
        old = time.time() - 3600
        os.utime(os.path.join(rd, "a.json"), (old, old))
        got = watch(t, 30)
        for want in ("a.json: no write", "a.json: 0 findings", "b.json: 12 findings"):
            assert any(want in x for x in got), (want, got)
        assert not any("c.json" in x for x in got)
    with tempfile.TemporaryDirectory() as t:
        assert claim(t, "account:A", "lane-1") == []
        assert claim(t, "account:A", "lane-2")
        assert release(t, "account:A", "lane-2")
        assert release(t, "account:A", "lane-1") == []
        assert claim(t, "account:A", "lane-2") == []
        lf = os.path.join(t, "lessons.jsonl")
        assert lesson(lf, "Wait for the save reply", "", "", "r1")[0]
        assert lesson(lf, "Wait for the save reply", "a read came back stale", "", "r1")[1] == "recorded (candidate)"
        assert lesson(lf, "wait for the  SAVE reply", "again", "", "r2")[1] == "REPEAT: seen in another run; move this rule into code or a gate (candidate)"
        assert lesson(lf, "wait for the save reply", "confirmed", "", "r3", "owner")[1].endswith("(active)")
    print("selftest PASS")
    return 0


def out(problems, ok="PASS"):
    for x in problems:
        print("FAIL", x)
    print(ok if not problems else f"FAIL: {len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(description="NJ-Crew checker")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("manifest"); s.add_argument("file")
    s = sub.add_parser("plan"); s.add_argument("run"); s.add_argument("--manifest")
    s = sub.add_parser("estimate"); s.add_argument("run"); s.add_argument("--manifest", required=True); s.add_argument("--history")
    s = sub.add_parser("watch"); s.add_argument("run"); s.add_argument("--stall-min", type=float, required=True)
    s = sub.add_parser("report"); s.add_argument("file"); s.add_argument("--manifest", required=True); s.add_argument("--items", required=True)
    for name in ("claim", "release"):
        s = sub.add_parser(name); s.add_argument("run"); s.add_argument("item"); s.add_argument("--by", required=True)
    s = sub.add_parser("lesson"); s.add_argument("file"); s.add_argument("--rule", required=True); s.add_argument("--why", default="")
    s.add_argument("--scope", default=""); s.add_argument("--run", default=""); s.add_argument("--approved-by", default="")
    a = ap.parse_args(argv)
    if a.cmd == "manifest":
        return out(manifest_problems(load(a.file)))
    if a.cmd == "plan":
        return out(plan_problems(a.run, load(a.manifest) if a.manifest else None))
    if a.cmd == "estimate":
        rows, longest, factor, n = estimate(a.run, load(a.manifest), a.history)
        for lane, minutes, lease in rows:
            print(f"lane {lane}: ~{minutes} min, lease {lease} min")
        print(f"critical path (longest lane, lanes run in parallel): ~{longest} min; calibration x{factor:.2f} from {n} sample(s)")
        return 0
    if a.cmd == "watch":
        return out(watch(a.run, a.stall_min))
    if a.cmd == "report":
        return out(report_problems(load(a.file), load(a.manifest), load(a.items), os.path.dirname(os.path.abspath(a.file)) + os.sep + ".."))
    if a.cmd == "claim":
        return out(claim(a.run, a.item, a.by))
    if a.cmd == "release":
        return out(release(a.run, a.item, a.by))
    problems, note = lesson(a.file, a.rule, a.why, a.scope, a.run, a.approved_by)
    return out(problems, note or "PASS")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
