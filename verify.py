# SPDX-License-Identifier: MIT
# Copyright (c) 2026 wdlpiaoyi
"""Offline audit of the Clock Injection evidence snapshot (Python 3.10+, standard library)."""
from collections import Counter, defaultdict
from itertools import product, permutations
import math
from pathlib import Path
from statistics import median
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "evidence"
STATES = "013"
PLANS = ("01", "03", "10", "13", "30", "31", "131", "313", "1313", "3131")
LANES = tuple(STATES) + PLANS
STEM = ("01", "03", "13", "31")
SEEDS = "abcd"
M_ARMS = tuple("M" + course + z for course in "CG" for z in SEEDS)


def unique(pairs):
    data = dict(pairs)
    assert len(data) == len(pairs), "duplicate field"
    return data


def read(name):
    return json.loads((DATA / (name + ".json")).read_bytes(), object_pairs_hook=unique)


def rows(name):
    with (DATA / (name + ".jsonl")).open(encoding="utf-8") as stream:
        return [json.loads(line, object_pairs_hook=unique) for line in stream]


def files():
    # Manifest entries are relative POSIX paths. No executable or network inputs.
    checked = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        h, key = line.split("  ", 1)
        assert re.fullmatch(r"[a-f0-9]{64}", h)
        assert re.fullmatch(r"(?:evidence/)?[a-zA-Z0-9_.-]+", key)
        assert key not in checked and key != "SHA256SUMS"
        f = ROOT / key
        assert f.is_file() and f.resolve().is_relative_to(ROOT) and not f.is_symlink(), key
        if hashlib.sha256(f.read_bytes()).hexdigest() != h:
            raise ValueError("digest mismatch for " + key)
        checked.add(key)
    present = {f.relative_to(ROOT).as_posix() for f in DATA.rglob("*") if f.is_file()}
    assert present == {q for q in checked if q.startswith("evidence/")}
    top = {".gitattributes", "verify.py", "J.png", "README.md", "README.zh-CN.md",
           "REPORT.md", "REPORT.zh-CN.md", "TABLES.md", "DATA.md", "REPRODUCE.md",
           "SOURCES.md", "RIGHTS.md", "LICENSE", "LICENSE-CONTENT.md"}
    assert {key for key in checked if "/" not in key} == top
    assert len(present) == 19 and "evidence/sources.json" in present
    source = read("sources")
    assert source["algorithm"] == "SHA-256"
    assert set(source["archives"]) == set(map(str, range(3, 12)))
    assert len(source["anchors"]) == 36 and len(source["groups"]) == 14
    hashes = list(source["archives"].values()) + list(source["anchors"].values())
    for entry in source["groups"].values():
        assert entry["files"] > 0
        hashes.append(entry["sha256"])
    for model in read("models").values():
        assert re.fullmatch(r"[0-9a-f]{40}", model["revision"])
        hashes.extend(model["sha256"].values())
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for h in hashes)
    return len(checked)


def historical():
    clocks = defaultdict(Counter)
    groups = {}
    records = rows("clock")
    for x in records:
        key = (x["model"], x["item"], x["extra"], x["delay"], x["seconds"])
        g = groups.setdefault(key, {})
        assert x["clock"] not in g and x["prefix_match_length"] == 7
        g[x["clock"]] = x
        label = f"{x['model']} {x['clock']} +{x['extra']}s / {x['seconds']}s"
        c = clocks[label]
        c["n"] += 1
        c["ends"] += x["eos"]
        c[x["outcome"]] += 1
        if x["eos"] and x["finish"] <= x["seconds"]:
            c[x["outcome"] + "_in_time"] += 1
    assert len(records) == 96 and len(groups) == 48
    for k, g in groups.items():
        assert g["wall"]["prefix_match_length"] == g["frozen"]["prefix_match_length"]
        assert g["frozen"]["at_resume"] == 0
    binding = read("binding")
    trace = binding["history"]
    assert len(trace) == 21 and all(r["logits_equal"] for r in trace)
    assert all((r["readings"] == r["other"]) == (i >= 6) for i, r in enumerate(trace))
    last = trace[-1]["history"]
    phase = binding["phase"]
    assert len(phase) == 15 and all(not any(r["cache_changed"].values()) for r in phase)
    flipped = sum(r["changed_top"] for r in phase)
    deferred = 0
    for r in binding["bursts"]:
        # Two candidates and the version observed at each of three reads.
        a, b, c = r["reads"]
        assert a != b
        assert r["committed"] is (b == c)
        deferred += b != c
    stage = read("bridges")
    brief = {}
    for split, actions in stage["brief"].items():
        brief[split] = {m: [sum(v) for v in zip(*plan.values())] for m, plan in actions.items()}
    songs = [sum(map(sum, group)) for group in zip(*stage["songs"], strict=True)]
    compose = {}
    for k, item in stage["compose"].items():
        assert len(item["documents"]) == 20 and len(item["actions"]) == 10
        assert sum(item["actions"].values()) == sum(item["documents"])
        compose[k] = sum(item["documents"])
    starts = stage["starts"]
    assert all(len(v) == 64 and max(v) <= 10 for v in starts.values())
    h_joint = []
    for k, (fixed, delivered, passed, kept, base, gates) in stage["H"].items():
        assert 0 <= kept <= min(base, passed) <= 24 and max(fixed, delivered) <= 640
        if all(gates.values()) and retained(base, kept, passed):
            h_joint.append(k)
    order = {seed: [sum(c) for c in group] for seed, group in stage["order"].items()}
    return dict(clock=clocks, divergent_buffers=last, phase_flips=flipped,
                bursts_deferred=[deferred, len(binding["bursts"])], brief=brief, songs=songs,
                composition=compose, fixed_development={k: sum(v) for k, v in starts.items()},
                H_joint=h_joint, training_tail=order)


def retained(base, kept, passed):
    return base >= 6 and 3 * kept >= 2 * base and passed >= base - 2


def score(book):
    scale = 2 if book == "J" else 1
    tables = 4 * scale
    layouts = {"".join(t) for t in product("rd", "sd", "fl")}
    refs = read(book + "_ledger")
    plain = read(book + "_ordinary")
    # The four cells are both pass, native only, adapted only, neither.
    sizes = (12, 12) if book == "L" else (24,)
    native = plain["native"]
    assert len(native) == len(sizes)
    assert all(group[1:3] == [0, 0] for group in native)
    base = sum(group[0] for group in native)
    for groups in plain.values():
        for group, ref, total in zip(groups, native, sizes, strict=True):
            assert len(group) == 4 and all(type(n) is int and n >= 0 for n in group)
            assert sum(group) == total and sum(group[:2]) == ref[0]
    blocks = defaultdict(dict)
    for r in rows(book):
        bucket = blocks[r["arm"]]
        key = (r["table"], r["layout"])
        assert key not in bucket
        bucket[key] = r
    assert blocks.keys() == refs.keys() and set(plain) == (set(refs) - {"idle", "oracle"}) | {"native"}
    results, paired = {}, {}
    for arm, grid in blocks.items():
        assert set(grid) == set(product(range(tables), layouts))
        fixed, full, cells, plans = Counter(), Counter(), Counter(), Counter()
        lags, visible = [], []
        local = 0
        reread_conflicts = 0
        for (table, layout), row in grid.items():
            assert len(row["fixed"]) == (0 if arm == "idle" else 10)
            for v in row["fixed"]:
                assert len(v) == 3 and set(v) <= set("013-")
                fixed[table] += v[1:] == "13"
            assert len(row["both"]) == len(PLANS) and set(row["both"]) <= set("01")
            assert all(len(row[k]) == 10 for k in ("matched", "reread", "eligible", "local", "choice", "lag"))
            assert all(set(row[k]) <= set("01") for k in ("matched", "reread", "eligible", "local"))
            assert set(row["choice"]) <= set("COT-")
            chain = {}
            for i, key in enumerate(PLANS):
                prev = key[:-1]
                can = row["eligible"][i] == "1"
                hit = row["local"][i] == "1"
                choice = row["choice"][i]
                probe = row["reread"][i] == "1"
                assert not (probe or can) or row["matched"][i] == "1"
                reread_conflicts += row["matched"][i] == "1" and not probe
                assert hit == (can and choice == "C")
                local += hit
                chain[key] = hit and probe and (len(prev) == 1 or chain[prev])
                passed = chain[key] and row["both"][i] == "1"
                paired[arm, table, layout, key] = can, choice, passed
                assert passed == (row["lag"][i] is not None)
                if passed:
                    full[table, key] += 1
                    cells[table // (tables // 2), layout[0]] += 1
                    plans[key] += 1
                    delay, seen = row["lag"][i]
                    assert 1 <= delay <= seen <= 100
                    lags.append(delay)
                    visible.append(seen)
        f, n = sum(fixed.values()), sum(plans.values())
        floor = min(fixed[i] for i in range(tables))
        cross = sum(v == 8 for v in full.values())
        control = (f >= 256 * scale and floor >= 40 and n >= 192 * scale and
                   len(cells) == 4 and min(cells.values()) >= 40 * scale and
                   min(plans[j] for j in REPEATED_PLANS) >= 16 * scale and cross >= 16 * scale)
        groups = plain.get(arm, native)
        kept = sum(group[0] for group in groups)
        by_type = [group[0] + group[2] for group in groups]
        ordinary = sum(by_type)
        retention = retained(base, kept, ordinary)
        joint = control and retention
        assert refs[arm] == [f, n, control, retention, joint], (arm, book)
        results[arm] = dict(fixed=f, fixed_floor=floor, local=local, delivered=n, layouts=cross,
                            ordinary=ordinary, kept=kept, native=base,
                            short_answers=by_type[0] if book == "L" else None,
                            open_answers=by_type[-1],
                            control=control, retention=retention, joint=joint, plans=dict(plans),
                            reread_conflicts=reread_conflicts,
                            response=median(lags) if n else None, full_value=median(visible) if n else None)
    return results, paired


REPEATED_PLANS = ("131", "313", "1313", "3131")


def common(pairs):
    counts = {z: Counter() for z in SEEDS}
    seen = set()
    for seed, table, layout, plan, offset in rows("common"):
        key = (seed, table, layout, plan)
        assert key not in seen and 0 < offset < 100
        seen.add(key)
        a, b = [pairs[t + seed, table, layout, plan] for t in ("NG", "MG")]
        v = counts[seed]
        v["shared"] += 1
        if a[0] and b[0]:
            v["eligible"] += 1
            v["N_old"] += a[1] == "O"
            v["M_current"] += b[1] == "C"
            v["M_delivered"] += b[2]
    return counts

def transfer():
    """Selected swaps on L. Recompute fixed, local, paired and coverage criteria."""
    data = read("bridges")["transfer"]
    assert len(data) == 12
    result = {}
    grid = set(product(range(4), ("".join(v) for v in product("rd", "sd", "fl"))))
    for name, arm in data.items():
        assert name[:3] in M_ARMS and name[3:] in M_ARMS and name[3:] + name[:3] in data
        assert len(arm["rows"]) == len(grid)
        assert {(r[0], r[1]) for r in arm["rows"]} == grid
        fixed, plans, cells, groups = Counter(), Counter(), Counter(), Counter()
        local = 0
        for table, layout, fx, hits, deliveries in arm["rows"]:
            assert all(len(s) == 10 and set(s) <= set("01") for s in (fx, hits, deliveries))
            fixed[table] += fx.count("1")
            local += hits.count("1")
            for i, p in enumerate(PLANS):
                if deliveries[i] == "1":
                    assert hits[i] == "1"
                    plans[p] += 1
                    cells[table // 2, layout[0]] += 1
                    groups[table, p] += 1
        n, total = sum(fixed.values()), sum(plans.values())
        covered = sum(v == 8 for v in groups.values())
        good = n >= 256 and min(fixed.values()) >= 40
        control = (good and total >= 192 and len(cells) == 4 and min(cells.values()) >= 40
                   and min(plans[p] for p in REPEATED_PLANS) >= 16 and covered >= 16)
        assert (good, control) == (arm["fixed"], arm["control"])
        result[name] = dict(fixed=n, local=local, delivered=total, layouts=covered,
                            fixed_pass=good, control=control)
    return result


def positions():
    unique_name, word, stem = Counter(), Counter(), Counter()
    pivots, variants, cells = set(), set(), set()
    for arm, i, key, both in rows("unique"):
        assert (arm, i, key) not in pivots
        pivots.add((arm, i, key))
        unique_name["all"] += 1
        if both is not None:
            unique_name["eligible"] += 1
            for goal, actual, eos, passed in both:
                assert not passed or (eos and goal == actual)
            unique_name["both"] += all(q[3] for q in both)
    assert pivots == set(product(M_ARMS, range(32), PLANS[:6]))
    by_arm = {arm: Counter() for arm in M_ARMS}
    for arm, table, axis, history, early, late in rows("order"):
        assert (arm, table, history) not in variants and axis in ("first", "last")
        variants.add((arm, table, history))
        for k, flag in [("early", early), ("late", late)]:
            by_arm[arm][k] += flag.endswith("13")
            word[k] += flag.endswith("13")
    assert variants == set(product(M_ARMS, range(32), (0, 1, 3)))
    offsets = []
    # Per trigger group: both passed, early only, late only, neither.
    timing = {key: [0] * 4 for key in ("aligned", "different_prefix", "not_reached")}
    for r in rows("stem"):
        arm = r["arm"]
        key = arm, r["table"], r["layout"]
        assert key not in cells
        cells.add(key)
        assert len(r["late"]) == 4 and len(r["original"]) == len(r["early"]) == 6
        for field in ("original", "early", "constant"):
            stem[field] += r[field].count("1")
        flags = []
        for plan, trial in zip(STEM, r["late"]):
            start, goal = plan
            early = int(r["early"][PLANS.index(plan)])
            stem["early_four"] += early
            stem["all"] += 1
            flags.append(False)
            if trial is None:
                timing["not_reached"][1 if early else 3] += 1
                stem["missed"] += 1
                continue
            at, hold, changed, shared, passed, offset = trial
            assert at > 0 and hold[0] == changed[0]
            assert early in (0, 1) and passed in (0, 1) and shared in (0, 1)
            category = "aligned" if shared else "different_prefix"
            timing[category][3 - 2 * early - int(passed)] += 1
            if shared:
                stem["aligned"] += 1
                assert early == passed
            if changed[0] != start:
                stem["first_wrong"] += 1
            elif hold[1] != start:
                stem["hold_wrong"] += 1
            else:
                stem["eligible"] += 1
                if changed[1] == goal:
                    stem["current"] += 1
                else:
                    assert changed[1] in STATES
                    error = "old" if changed[1] == start else "third"
                    stem[error] += 1
                    if changed[2:] == goal * 2:
                        stem["recovered"] += 1
                        stem[error + "_recovered"] += 1
                        assert offset is not None and offset > 0
                        offsets.append(offset)
                if passed:
                    assert hold == start * 4 and changed == start + 3 * goal
                    flags[-1] = True
            assert flags[-1] == bool(passed)
            stem["delivered"] += passed
        by_arm[arm]["two_from_zero"] += all(flags[:2])
        stem["two_from_zero"] += all(flags[:2])
        stem["two_reversals"] += all(flags[2:])
        stem["all_four"] += all(flags)
    assert cells == set(product(M_ARMS, range(4), ("sf", "sl", "df", "dl")))
    assert sum(sum(v) for v in timing.values()) == stem["all"]
    assert sum(v[0] + v[1] for v in timing.values()) == stem["early_four"]
    assert sum(v[0] + v[2] for v in timing.values()) == stem["delivered"]
    return dict(unique=unique_name, position=word, stem=stem, arms=by_arm, timing=timing,
                offsets=[min(offsets), median(offsets), max(offsets)])


def cost_and_cache():
    training = read("training")
    cond = training["conditions"]
    for course, z in product("CG", SEEDS):
        a, b = (cond[m + course + z] for m in "NM")
        assert all(a[f] == b[f] for f in ("seed", "initial", "order"))
        assert a["seed"] == 84031 + SEEDS.index(z)
        r = cond["R" + course + z]
        assert all(r[f] == b[f] for f in ("seed", "initial", "order"))
        assert r["start"] == 162 and a["start"] == b["start"] == 0
    assert len(cond) == 28
    assert all(len(q["last27"]) == 27 and 0 <= min(q["last27"]) <= max(q["last27"]) <= 16
               for q in cond.values())
    times = {k: median(cond[k + z]["seconds"] for z in SEEDS) for k in ("MC", "MG", "NC", "NG", "SC")}
    step = {}
    for tag, a in training["batch_ms"].items():
        assert len(a) == 64 and all(n > 0 and v > 0 for n, v in a)
        step[tag] = sum(v for n, v in a) / sum(n for n, v in a)
    cache = {"J": Counter(), "L": Counter()}
    selected = set()
    for book, arm, i, row in rows("cache"):
        assert (book, arm, i) not in selected
        selected.add((book, arm, i))
        assert row["steps"] * 66 == row["tensors"] and row["slots"] == 13 * row["steps"]
        for field in ("changed", "meta", "hidden", "moved", "unsafe", "different_vocabularies", "different_greedy"):
            assert row[field] == 0, (arm, field)
        cache[book].update(row)
    assert selected == {(book, arm, i) for book, arms in [
        ("J", ("NCa", "SCa", "NGb", "NCb", "MCa", "MGb")), ("L", ("RCa", "RGb"))]
                        for arm in arms for i in range(4)}
    return dict(cache=cache, seconds=times, batch_step_ms=step,
                peak_MiB=max(q["peak_MiB"] for q in cond.values() if q["start"] == 0),
                train_tail={k: sum(v["last27"]) for k, v in cond.items()})


def assignment(logp):
    """Extra M term for three distinct labels. Row constants cancel exactly in real arithmetic."""
    assert len(logp) == 3 and all(len(r) == 3 for r in logp)
    terms = [sum(logp[i][j] - logp[i][i] for i, j in enumerate(order))
             for order in permutations(range(3))]
    pivot = max(terms)
    return (pivot + math.log(sum(math.exp(x - pivot) for x in terms))) / 3


def arithmetic():
    # These are held-out scores, never an optimizer input. Check the calculations, not training history.
    recorded = {q["arm"]: q["fixed"] for q in rows("J") if q["table"] == 0 and q["layout"] == "rsf"}
    by_arm = defaultdict(dict)
    for s in rows("scores"):
        matrix, code = s["logp"], s["choice"]
        assert len(code) == 3 and set(code) <= set("013-") and 0 <= s["tv"] <= 1.000001
        k, i = s["arm"], s["probe"]
        assert i not in by_arm[k] and recorded[k][i] == code
        assert all(all(math.isfinite(x) and x <= 0 for x in r) for r in matrix)
        direct = -sum(r[j] for j, r in enumerate(matrix)) / 3
        matched = assignment(matrix)
        assert 0 <= matched <= direct + 1e-5
        by_arm[k][i] = [direct, matched, code]
    assert set(by_arm) == {"".join(p) for p in product("NM", "CG", SEEDS)}
    assert all(set(q) == set(range(10)) for q in by_arm.values())
    return by_arm


def example():
    reduced = read("case")
    cases = reduced["rows"]
    paths = {(r["arm"], r["table"], r["layout"]): r["late"] for r in rows("stem")}
    trace = {}
    assert reduced["same_prefix"] is True
    assert [arm for arm, _ in cases] == ["MCd", "MGb"]
    assert {y["length"] for _, examples in cases for y in examples.values()} == {11}
    for arm, examples in cases:
        trace[arm] = {}
        for state in STATES:
            r = examples[state]
            assert r["state_before"] == 0 and r["state_after"] == int(state) and r["eos"]
            if state != "0":
                at, old, changed, *_ = paths[arm, 0, "sf"][STEM.index("0" + state)]
                assert r["length"] == at and old == examples["0"]["values"] and changed == r["values"]
            assert r["next_choice"] == r["values"][1]
            trace[arm][state] = [r["next_choice"], r["values"]]
    return {"shared_prefix_tokens": 11, "next_option_and_four_slots": trace}


def compute():
    j, outcomes = score("J")
    l, _ = score("L")
    return dict(history=historical(), J=j, L=l, common=common(outcomes), transfer=transfer(),
                diagnostics=positions(), resources=cost_and_cache(), example=example(), loss_replay=arithmetic())


def show(results, details=False):
    early = results["history"]
    print("R1 | decoder-clock replays:", sum(v["n"] for v in early["clock"].values()))
    print("R2 | last two-gauge differences:", early["divergent_buffers"])
    print("R2 | phase top changes:", early["phase_flips"], "| burst deferrals:", early["bursts_deferred"])
    print("R3 | tail pair count / opportunities:", {k: v["tail"] for k, v in early["brief"].items()})
    print("R4-5 | playlist venue flags, native / tour A / tour B:", early["songs"])
    print("R6 | two-run intersections:", early["composition"])
    print("R7-8 | development dual hits:", early["fixed_development"])
    print("R9 | H joint passes:", early["H_joint"])
    print("R10 | final training window P/M/L/B:", early["training_tail"])
    for key in ("J", "L"):
        table = results[key]
        print(key, "| joint passes:", ", ".join(k for k, q in table.items() if q["joint"]))
        print(key, "| old-read conflicts on matched paths:",
              {k: v["reread_conflicts"] for k, v in table.items() if v["reread_conflicts"]})
        if details:
            print("arm       fixed   local  delivered   ordinary   retained  control  joint")
            for k, q in table.items():
                print(f"{k:<9}{q['fixed']:>6}{q['local']:>8}{q['delivered']:>11}"
                      f"{q['ordinary']:>11}{q['kept']:>11}{int(q['control']):>9}{int(q['joint']):>7}")
    print("J | G course, pairs out of 640 per start")
    for k in ("NG", "MG"):
        print(k, [results["J"][k + z]["delivered"] for z in SEEDS])
    print("Conditional four-path overlap:", {k: c["eligible"] for k, c in results["common"].items()})
    swaps = results["transfer"]
    print("Selected L swaps | fixed / control / total:",
          sum(v["fixed_pass"] for v in swaps.values()), sum(v["control"] for v in swaps.values()), len(swaps))
    d = results["diagnostics"]
    print("Distinct first word:", dict(d["unique"]))
    print("Shared first word:", dict(d["stem"]))
    print("Timing [both pass, early only, late only, neither]:", d["timing"])
    print("Cache tensor comparisons:", {k: v["tensors"] for k, v in results["resources"]["cache"].items()})


def main():
    if not __debug__:
        raise RuntimeError("Use standard Python without -O. Validation requires assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    for name in ("tables", "case", "scores", "json"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    n = files()
    results = compute()
    if args.scores:
        print(json.dumps(results["loss_replay"], indent=2, sort_keys=True))
    elif args.json or args.case:
        print(json.dumps(results["example"] if args.case else results, indent=2, sort_keys=True))
    else:
        print("Verified", n, "manifest entries. Offline recount, no model execution.")
        show(results, args.tables)


if __name__ == "__main__":
    main()
