#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN7 integrator sync (source <-> overlay).

Base b88af31ae174e9b8e010233619a04d32b1e3c32d, branch
fix/language-lab-academic-v2. Owner confirmation verbatim:
"Xác nhận, cứ xử lý repo Language Lab tiếp đi" — authorised.
Blocking only; no commit/push/merge/deploy. Idempotent,
exact-keyed. Pipeline order: reopen7_source.py -> reopen7_sync.py.

Sync job: mirror every reopen7_source C28 cue edit into overlay
academic-v2.json slots and fragment batches carrying the same
record (same EN anchor + old cue). Alt-only records have no
overlay slot; shared/primary copies do (22 overlay cue copies,
9 fragment cue copies). Overlay/fragment post-fix copy counts
are pinned exact per edit below (0 = alt-only, declared; pins
include pre-existing copies of the new cue: overlay
"retrieve an accurate, current record instantly" x1 primary,
fragment "housing demand" x1). The three de48 RECORD_EDITS are
alt-route only and are NOT mirrored: the overlay primary copies
of both old ENs (view_a_stronger body1 primary S4 after the
tax/subsidy/labelling S3, integrated body2 primary S6) are
correct in the primary route and pinned unchanged (x1 each);
the new alt ENs must stay absent from overlay/fragments (x0).
Tab3/Tab4 carry no cue copy, so no Tab3/Tab4 sync.

--check: no writes; exit 1 if any old cue remains in overlay or
fragments, if any new cue overlay/fragment count drifts from
its pin, if a new cue is not verbatim in its slot/record EN, or
if the de48 primary/new EN pins drift.
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "reopen7_source", Path(__file__).resolve().parent / "reopen7_source.py")
_src = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_src)
CUE_EDITS = _src.CUE_EDITS
RECORD_EDITS = _src.RECORD_EDITS
OLD_RECORD_EN_PINS = _src.OLD_RECORD_EN_PINS

# Pinned overlay / fragment post-fix copy counts per edit, keyed
# by (old cue, new cue) — "cannot easily control" has two edits
# with different anchors/new cues. 0 = alt-only, no copy.
OVERLAY_CUE_PINS = {
    ('engineering calculations alone miss', 'barriers that engineering calculations alone miss'): 0,
    ('individuals cannot easily control', 'risks that individuals cannot easily control'): 0,
    ('cannot easily control', 'risks that individuals cannot easily control'): 1,
    ('cannot easily control', 'ways that people cannot easily control'): 1,
    ('no alternative route combines', 'networks that no alternative route combines'): 1,
    ('remaining unemployed would interrupt', 'a pattern that remaining unemployed would interrupt'): 1,
    ('local shop stocks', 'equipment that no local shop stocks'): 1,
    ('measure achieves', 'reduces crashes caused by impulsivity as well as inexperience'): 1,
    ('public still needs to understand', 'issues that the public still needs to understand'): 1,
    ('repeatedly require', 'duties that a full-time role would repeatedly require'): 0,
    ('take for granted', 'process that better-equipped households take for granted'): 2,
    ('does not supply', 'compulsion that a screen at home does not supply'): 0,
    ('aptitude than in practice time', 'more in aptitude than in practice time'): 0,
    ('pupil the same ear', 'give a pupil the same ear for sounds'): 0,
    ('sounds considerably more slowly', 'memorise words and sounds considerably more slowly'): 0,
    ('housing demand more widely', 'housing demand'): 1,
    ('current record instantly', 'retrieve an accurate, current record instantly'): 1,
    ('fast food occasionally', 'consume fast food occasionally'): 1,
    ('parental approval too closely', 'parental approval'): 0,
    ('practical skills independently', 'learn many practical skills independently'): 2,
    ('routine information quickly', 'sort large volumes of routine information quickly'): 0,
    ('same food shortage differently', 'describe the same food shortage differently'): 0,
    ('scheduled physics tutorial remotely', 'attend a scheduled physics tutorial remotely'): 0,
    ('unsafe action immediately', 'stop an unsafe action immediately'): 1,
    ('online banking, shopping and socialising faster', 'make online banking, shopping and socialising faster'): 2,
    ('food stalls harder', 'make traditional food stalls harder to maintain'): 1,
    ('public-service information hard to use independently', 'make routine health and public-service information hard to use independently'): 0,
    ('could produce faster', 'could produce faster environmental gains'): 2,
    ('requires less energy overall, the longer', 'requires less energy overall'): 1,
    ('If the coach sees only', 'If the coach sees only that the child continues practising'): 2,
}
FRAGMENT_CUE_PINS = {
    ('engineering calculations alone miss', 'barriers that engineering calculations alone miss'): 0,
    ('individuals cannot easily control', 'risks that individuals cannot easily control'): 0,
    ('cannot easily control', 'risks that individuals cannot easily control'): 1,
    ('cannot easily control', 'ways that people cannot easily control'): 1,
    ('no alternative route combines', 'networks that no alternative route combines'): 0,
    ('remaining unemployed would interrupt', 'a pattern that remaining unemployed would interrupt'): 0,
    ('local shop stocks', 'equipment that no local shop stocks'): 0,
    ('measure achieves', 'reduces crashes caused by impulsivity as well as inexperience'): 0,
    ('public still needs to understand', 'issues that the public still needs to understand'): 1,
    ('repeatedly require', 'duties that a full-time role would repeatedly require'): 0,
    ('take for granted', 'process that better-equipped households take for granted'): 2,
    ('does not supply', 'compulsion that a screen at home does not supply'): 0,
    ('aptitude than in practice time', 'more in aptitude than in practice time'): 0,
    ('pupil the same ear', 'give a pupil the same ear for sounds'): 0,
    ('sounds considerably more slowly', 'memorise words and sounds considerably more slowly'): 0,
    ('housing demand more widely', 'housing demand'): 1,
    ('current record instantly', 'retrieve an accurate, current record instantly'): 0,
    ('fast food occasionally', 'consume fast food occasionally'): 2,
    ('parental approval too closely', 'parental approval'): 0,
    ('practical skills independently', 'learn many practical skills independently'): 2,
    ('routine information quickly', 'sort large volumes of routine information quickly'): 0,
    ('same food shortage differently', 'describe the same food shortage differently'): 0,
    ('scheduled physics tutorial remotely', 'attend a scheduled physics tutorial remotely'): 0,
    ('unsafe action immediately', 'stop an unsafe action immediately'): 0,
    ('online banking, shopping and socialising faster', 'make online banking, shopping and socialising faster'): 0,
    ('food stalls harder', 'make traditional food stalls harder to maintain'): 0,
    ('public-service information hard to use independently', 'make routine health and public-service information hard to use independently'): 0,
    ('could produce faster', 'could produce faster environmental gains'): 0,
    ('requires less energy overall, the longer', 'requires less energy overall'): 0,
    ('If the coach sees only', 'If the coach sees only that the child continues practising'): 2,  # CONFIRM10FIX fragment copies
}
# de48 record EN pins: old EN stays x1 in overlay (primary copy),
# x0 in fragments; new alt EN x0 in both.
OVERLAY_OLD_RECORD_EN_PINS = {en: 1 for en in OLD_RECORD_EN_PINS}
FRAGMENT_OLD_RECORD_EN_PINS = {en: 0 for en in OLD_RECORD_EN_PINS}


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
                    frag_changed.append(
                        f"{Path(fn).name} words {old!r} -> {new!r}")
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
    en_counts = {}
    new_cues = {new for _c, _o, new, _a, _p in CUE_EDITS}
    for _prompt, _sid, slot in overlay_slots(acad):
        en_counts[slot.get("en")] = en_counts.get(slot.get("en"), 0) + 1
        for cue in slot.get("words", []):
            cue_counts[cue] = cue_counts.get(cue, 0) + 1
            if cue in new_cues and cue not in slot.get("en", ""):
                problems.append(f"overlay new cue not verbatim: {cue!r}")
    for _cls, old, new, _anchor, _pin in CUE_EDITS:
        if cue_counts.get(old, 0):
            problems.append(
                f"overlay old cue remains x{cue_counts[old]}: {old!r}")
    # Pins are per edit; expected total per new cue sums edits
    # sharing it ("risks that individuals cannot easily control").
    overlay_expected = {}
    for (old, new), pin in OVERLAY_CUE_PINS.items():
        overlay_expected[new] = overlay_expected.get(new, 0) + pin
    for new, pin in overlay_expected.items():
        if cue_counts.get(new, 0) != pin:
            problems.append(
                f"overlay new cue count {cue_counts.get(new, 0)} "
                f"!= pin {pin}: {new!r}")
    for en, pin in OVERLAY_OLD_RECORD_EN_PINS.items():
        if en_counts.get(en, 0) != pin:
            problems.append(
                f"overlay old record EN count {en_counts.get(en, 0)} "
                f"!= pin {pin}: {en!r}")
    for *_x, fields in RECORD_EDITS:
        if en_counts.get(fields["en"], 0):
            problems.append(
                f"overlay new alt record EN present: {fields['en']!r}")
    old_strings = {old for _c, old, _n, _a, _p in CUE_EDITS}
    frag_cue_counts = {}
    frag_en_counts = {}
    for fn in fragment_files():
        data = load(Path(fn).relative_to(ROOT))
        hits = [s for s in walk_strings(data) if s in old_strings]
        if hits:
            problems.append(f"{fn}: old strings remain {hits!r}")
        for rec in fragment_records(data, []):
            frag_en_counts[rec.get("en")] = \
                frag_en_counts.get(rec.get("en"), 0) + 1
            for cue in rec.get("words", []):
                frag_cue_counts[cue] = frag_cue_counts.get(cue, 0) + 1
                if cue in new_cues and cue not in rec.get("en", ""):
                    problems.append(
                        f"fragment new cue not verbatim: {cue!r}")
    fragment_expected = {}
    for (old, new), pin in FRAGMENT_CUE_PINS.items():
        fragment_expected[new] = fragment_expected.get(new, 0) + pin
    for new, pin in fragment_expected.items():
        if frag_cue_counts.get(new, 0) != pin:
            problems.append(
                f"fragment new cue count {frag_cue_counts.get(new, 0)} "
                f"!= pin {pin}: {new!r}")
    for en, pin in FRAGMENT_OLD_RECORD_EN_PINS.items():
        if frag_en_counts.get(en, 0) != pin:
            problems.append(
                f"fragment old record EN count "
                f"{frag_en_counts.get(en, 0)} != pin {pin}: {en!r}")
    for *_x, fields in RECORD_EDITS:
        if frag_en_counts.get(fields["en"], 0):
            problems.append(
                f"fragment new alt record EN present: {fields['en']!r}")
    counts = {
        "cue_new_total": sum(
            cue_counts.get(new, 0)
            for _c, _o, new, _a, _p in CUE_EDITS),
        "fragment_cue_new_total": sum(
            frag_cue_counts.get(new, 0)
            for _c, _o, new, _a, _p in CUE_EDITS),
    }
    return problems, counts


def main(argv):
    if argv[1:] == ["--check"]:
        problems, counts = check()
        print(f"reopen7_sync guard: counts={counts} "
              f"problems={len(problems)}")
        for problem in problems:
            print("FAIL", problem)
        return 1 if problems else 0
    changed = apply_sync()
    problems, counts = check()
    assert not problems, problems
    print(f"reopen7_sync changed: {len(changed)} overlay fields")
    for line in changed:
        print(" ", line)
    print(f"reopen7_sync post counts={counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
