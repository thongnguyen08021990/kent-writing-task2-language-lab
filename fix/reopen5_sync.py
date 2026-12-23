#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN5 integrator sync (source <-> overlay).

Base 24cf57c6066590e34abe9b009f39d7375780ce05, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only; no commit/push/merge/deploy. Idempotent,
exact-keyed. Pipeline order: reopen5_source.py -> reopen5_sync.py.

Sync job: mirror every reopen5_source C28 (a/b/c/d/e) cue edit into overlay
academic-v2.json slots carrying the same record (same EN anchor +
old cue). Alt-only records have no overlay slot; shared
b1s1/b1s2-type records do. Overlay copy counts are pinned exact
per edit below (0 = alt-only, declared). Tab3/Tab4 carry no cue
copy (formula/example_en/VI chain), so no Tab3/Tab4 sync.
Fragment batches (fragments/*.json) carry primary-route copies
of some records and are mirrored the same way, preserving each
file's indent/newline format. Fragment pin 1 for 'bus or rail'
is a pre-existing completed 'bus or rail stop' copy (no old cue
in fragments); every other fragment pin is 0.

--check: no writes; exit 1 if any old cue remains in overlay or
fragments, if any new cue overlay/fragment count drifts from
its pin, or if a new cue is not verbatim in its slot/record EN.
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "reopen5_source", Path(__file__).resolve().parent / "reopen5_source.py")
_src = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_src)
CUE_EDITS = _src.CUE_EDITS

# Pinned overlay / fragment copy counts per edit, keyed by old
# string (0 = alt-only, no overlay/fragment copy).
OVERLAY_CUE_PINS = {
    'A television': 0,
    'analytical ability to compare the long-term': 0,
    'better-informed decision about long-term': 1,
    'brief written': 0,
    'bus or rail': 1,
    'contemporary street': 0,
    'environmental measures around local land': 0,
    'funded university': 1,
    'has replaced the core': 0,
    'initial construction': 0,
    'may reduce some communication': 0,
    'nearest accessible bus': 0,
    'performing dangerous, repetitive and highly precise': 0,
    'priority or road': 3,
    'protect the food': 0,
    'publish jointly verified water-quality': 0,
    'Reducing the income': 0,
    'separated cycle': 0,
    'shopper facing several unfamiliar': 0,
    'short cycle': 0,
    'short outdoor': 1,
    'staffing and facilities': 0,
    'unaffordable tuition': 0,
    'working hours and irregular': 0,
    'turn casual viewers': 1,
    'starts to fall': 0,
    'reduce inequality by giving teenagers': 1,
    'offering displaced staff': 0,
    'show future employers': 0,
    'agree to report': 0,
    'ask candidates to demonstrate': 1,
    'control pace, annotate and revisit': 1,  # CONFIRM10FIX overlay copy completed
    'force the applicant to disclose': 0,
    'strengthen independence and clarify': 0,
}
FRAGMENT_CUE_PINS = {
    'A television': 0,
    'analytical ability to compare the long-term': 0,
    'better-informed decision about long-term': 0,
    'brief written': 0,
    'bus or rail': 1,
    'contemporary street': 0,
    'environmental measures around local land': 0,
    'funded university': 0,
    'has replaced the core': 0,
    'initial construction': 0,
    'may reduce some communication': 0,
    'nearest accessible bus': 0,
    'performing dangerous, repetitive and highly precise': 0,
    'priority or road': 0,
    'protect the food': 0,
    'publish jointly verified water-quality': 0,
    'Reducing the income': 0,
    'separated cycle': 0,
    'shopper facing several unfamiliar': 0,
    'short cycle': 0,
    'short outdoor': 0,
    'staffing and facilities': 0,
    'unaffordable tuition': 0,
    'working hours and irregular': 0,
    'turn casual viewers': 0,
    'starts to fall': 0,
    'reduce inequality by giving teenagers': 0,
    'offering displaced staff': 0,
    'show future employers': 0,
    'agree to report': 0,
    'ask candidates to demonstrate': 0,
    'control pace, annotate and revisit': 0,
    'force the applicant to disclose': 0,
    'strengthen independence and clarify': 0,
}


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


def overlay_slots(acad):
    for prompt in acad["prompts"]:
        for sid, stance in prompt["stances"].items():
            for slot in stance["slots"]:
                yield prompt, sid, slot


def fragment_files():
    return sorted(glob.glob(str(ROOT / "fragments" / "*.json")))


def fragment_records(node, out):
    if isinstance(node, dict):
        if "en" in node and ("words" in node or "idea" in node):
            out.append(node)
        for value in node.values():
            fragment_records(value, out)
    elif isinstance(node, list):
        for value in node:
            fragment_records(value, out)
    return out


def save_preserving_format(path, data):
    raw = Path(path).read_text(encoding="utf-8")
    for indent in (1, 2, 4):
        for newline in ("", "\n"):
            if raw == json.dumps(data, ensure_ascii=False,
                                  indent=indent) + newline:
                return  # unchanged under its own format; no write
    # Changed: re-detect format from the original text shape.
    for indent in (1, 2, 4):
        for newline in ("", "\n"):
            candidate = json.dumps(json.loads(raw), ensure_ascii=False,
                                   indent=indent) + newline
            if candidate == raw:
                Path(path).write_text(
                    json.dumps(data, ensure_ascii=False, indent=indent)
                    + newline, encoding="utf-8")
                return
    raise AssertionError(f"unknown JSON format: {path}")


def apply_sync():
    acad = load("academic-v2.json")
    changed = []
    for prompt, sid, slot in overlay_slots(acad):
        where = (f"academic-v2.json {prompt['year']}/{prompt['id']}/"
                 f"{sid}/{slot.get('section')}/{slot.get('route')}/"
                 f"{slot.get('slot')}")
        for _cls, old, new, anchor, _pin in CUE_EDITS:
            if anchor in slot.get("en", "") and old in slot.get("words", []):
                words = slot["words"]
                words[words.index(old)] = new
                slot["words"] = words
                changed.append(f"{where}.words {old!r} -> {new!r}")
    if changed:
        save("academic-v2.json", acad, indent=1)
    for fn in fragment_files():
        data = load(Path(fn).relative_to(ROOT))
        frag_changed = []
        for rec in fragment_records(data, []):
            for _cls, old, new, anchor, _pin in CUE_EDITS:
                if anchor in rec.get("en", "") and old in rec.get("words", []):
                    words = rec["words"]
                    words[words.index(old)] = new
                    rec["words"] = words
                    frag_changed.append(f"{Path(fn).name} words {old!r} -> {new!r}")
        if frag_changed:
            save_preserving_format(fn, data)
            changed.extend(frag_changed)
    return changed


def walk_strings(node):
    if isinstance(node, dict):
        for value in node.values():
            yield from walk_strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_strings(value)
    elif isinstance(node, str):
        yield node


def check():
    problems = []
    acad = load("academic-v2.json")
    cue_counts = {}
    new_cues = {new for _c, _o, new, _a, _p in CUE_EDITS}
    for _prompt, _sid, slot in overlay_slots(acad):
        for cue in slot.get("words", []):
            cue_counts[cue] = cue_counts.get(cue, 0) + 1
            if cue in new_cues and cue not in slot.get("en", ""):
                problems.append(f"overlay new cue not verbatim: {cue!r}")
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(f"overlay old cue remains x{cue_counts[old]}: {old!r}")
        pin = OVERLAY_CUE_PINS.get(old)
        if pin is not None and cue_counts.get(new, 0) != pin:
            problems.append(
                f"overlay new cue count {cue_counts.get(new, 0)} != pin {pin}: {new!r}")
    old_strings = {old for _c, old, _n, _a, _p in CUE_EDITS}
    frag_cue_counts = {}
    for fn in fragment_files():
        data = load(Path(fn).relative_to(ROOT))
        hits = [s for s in walk_strings(data) if s in old_strings]
        if hits:
            problems.append(f"{fn}: old strings remain {hits!r}")
        for rec in fragment_records(data, []):
            for cue in rec.get("words", []):
                frag_cue_counts[cue] = frag_cue_counts.get(cue, 0) + 1
                if cue in new_cues and cue not in rec.get("en", ""):
                    problems.append(f"fragment new cue not verbatim: {cue!r}")
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        pin = FRAGMENT_CUE_PINS.get(old)
        if pin is not None and frag_cue_counts.get(new, 0) != pin:
            problems.append(
                f"fragment new cue count {frag_cue_counts.get(new, 0)} "
                f"!= pin {pin}: {new!r}")
    counts = {
        "cue_new_total": sum(cue_counts.get(new, 0)
                             for _c, _o, new, _a, _p in CUE_EDITS),
        "fragment_cue_new_total": sum(
            frag_cue_counts.get(new, 0) for _c, _o, new, _a, _p in CUE_EDITS),
    }
    return problems, counts


def main(argv):
    if argv[1:] == ["--check"]:
        problems, counts = check()
        print(f"reopen5_sync guard: counts={counts} problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_sync()
    problems, counts = check()
    assert not problems, problems
    print(f"reopen5_sync changed: {len(changed)} overlay fields")
    for line in changed:
        print(" ", line)
    print(f"reopen5_sync post counts={counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
