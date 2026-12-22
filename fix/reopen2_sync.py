#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN2 integrator sync (source <-> overlay).

Base 00b4d0c93623f91b468a73d03fd5142835bc33c2, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only; no merge/deploy/main. Idempotent, exact-keyed.

Pipeline order: reopen2_source.py -> reopen2_ovb.py
academic-v2.json academic-v2.json -> reopen2_sync.py.
JS patch (language-lab.js/check.js/integration-guide.md) is
applied by the integrator separately (git apply), then pins in
check.js are recounted exact on the synced tree.

Sync jobs:
1. C21 formula mirror: reopen2_ovb exposed the adverb tail in
   85 overlay tab3 formulas + 85 stance slot structures. The
   source stance slot `structure` strings (2025.json/2026.json)
   still carry the old formula verbatim (98 strings: 16 in
   2025, 82 in 2026 — shared formulas repeat across stances).
   Exact old->new replacement of every C21 spec string in
   source; fragments carry none (asserted in --check).
2. C31 guidance parity: reopen2_source added route_guidance to
   2025/de113 largely_agree/largely_disagree in 2025.json (the
   rendered copy) + FORBIDDEN_COMBOS locks in index.html.
   Mirror that guidance into overlay academic-v2.json de113
   stances (de112 overlay already carries route_guidance on all
   4 stances, older wording, left untouched).

--check: no writes; exit 1 if any old C21 formula remains in
source/overlay/fragments, if synced new-formula counts drift
(source 98, overlay 170), or if de113 guidance parity breaks.
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "reopen2_ovb", ROOT / "fix" / "reopen2_ovb.py")
_ovb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ovb)
FORMULA_MAP = dict(_ovb.C21_SPECS)
NEW_FORMULAS = set(FORMULA_MAP.values())
GUIDANCE_STANCES = ("largely_agree", "largely_disagree")


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


def walk_strings(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from walk_strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_strings(value)
    elif isinstance(node, str):
        yield node


def replace_formulas(node):
    """Exact old->new on any string value; returns hit count."""
    hits = 0
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, str) and value in FORMULA_MAP:
                node[key] = FORMULA_MAP[value]
                hits += 1
            else:
                hits += replace_formulas(value)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            if isinstance(value, str) and value in FORMULA_MAP:
                node[i] = FORMULA_MAP[value]
                hits += 1
            else:
                hits += replace_formulas(value)
    return hits


def de113_overlay(acad):
    return next(p for p in acad["prompts"]
                if p["year"] == 2025 and p["id"] == "de113")


def apply_sync():
    changed = []
    for fn in ("2025.json", "2026.json"):
        data = load(fn)
        hits = replace_formulas(data)
        if hits:
            save(fn, data, indent=2)
            changed.append(f"{fn} C21 structure mirror x{hits}")
    src = load("2025.json")
    acad = load("academic-v2.json")
    prompt = de113_overlay(acad)
    dirty = False
    for sid in GUIDANCE_STANCES:
        text = src["de113"]["stances"][sid]["route_guidance"]
        cur = prompt["stances"][sid].get("route_guidance")
        if cur != text:
            assert cur is None, f"overlay de113/{sid} guidance {cur!r}"
            prompt["stances"][sid]["route_guidance"] = text
            changed.append(f"academic-v2.json de113/{sid} route_guidance")
            dirty = True
    if dirty:
        save("academic-v2.json", acad, indent=1)
    return changed


def check():
    problems = []
    counts = {}
    for fn in ("2025.json", "2026.json", "academic-v2.json"):
        strings = list(walk_strings(load(fn)))
        old = sum(1 for s in strings if s in FORMULA_MAP)
        new = sum(1 for s in strings if s in NEW_FORMULAS)
        counts[fn] = (old, new)
        if old:
            problems.append(f"{fn}: {old} old C21 formulas remain")
    if counts["2025.json"][1] + counts["2026.json"][1] != 98:
        problems.append(f"source new-formula count {counts} != 98")
    if counts["academic-v2.json"][1] != 170:
        problems.append(f"overlay new-formula count {counts} != 170")
    for fn in sorted(glob.glob(str(ROOT / "fragments" / "*.json"))):
        old = sum(1 for s in walk_strings(load(Path(fn).relative_to(ROOT)))
                  if s in FORMULA_MAP)
        if old:
            problems.append(f"{fn}: {old} old C21 formulas")
    src = load("2025.json")
    prompt = de113_overlay(load("academic-v2.json"))
    for sid in GUIDANCE_STANCES:
        if (prompt["stances"][sid].get("route_guidance")
                != src["de113"]["stances"][sid].get("route_guidance")):
            problems.append(f"de113/{sid} guidance parity broken")
    return problems, counts


def main(argv):
    if argv[1:] == ["--check"]:
        problems, counts = check()
        print(f"reopen2_sync guard: counts={counts} "
              f"problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_sync()
    problems, counts = check()
    assert not problems, problems
    print("reopen2_sync changed:", changed or "none (idempotent)")
    print(f"reopen2_sync post counts={counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
