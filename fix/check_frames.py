#!/usr/bin/env python3
"""Guard for round-3b formula frames + assembly roles.

Fails (exit 1) if any formula in academic-v2.json / 2025.json /
2026.json / handwriting.json:
- contains a parse-style bracket-colon frame, in particular
  "[chu the: <incomplete NP>] + <noun>" subject/verb splits;
- names a discourse/concession/reason marker (For example, Overall,
  Although, because, ...) that the sentence does not contain;
- is a generic skeleton or verbatim copy of the sentence;
or if any assembly chunk role is not verifiable from the chunk text
(verb_phrase only for an unambiguous verb head -- never a noun,
adjective or modal alone; subject_np only for a complete NP before a
verified verb phrase; linker only for an exact linker phrase; clause
roles only with their actual starter), or tab3 formula/example_en
drift from the slot structure/en.

    python3 fix/check_frames.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from round3b_frames import (  # noqa: E402
    formula_bad_reasons, source_records, verified_role,
)

ALLOWED_ROLES = {
    "linker", "subject_np", "verb_phrase", "that_clause", "main_clause",
    "subordinate_clause", "concession_clause", "condition_clause",
    "relative_clause", "adverbial", "prepositional_phrase", "object_np",
    "complement", "example_phrase", "part",
}


def main():
    counts = Counter()
    failures = []

    def check_formula(formula, en, title, words, where):
        counts["formulas"] += 1
        if "[chủ thể:" in str(formula or "").lower():
            counts["chu_the_parse"] += 1
        for marker in ("for example", "overall"):
            if re.search(r"\b" + marker + r"\b", str(formula or ""), re.I) \
                    and not re.search(r"\b" + marker + r"\b",
                                      str(en or ""), re.I):
                counts[f"invented_{marker.replace(' ', '_')}"] += 1
        reasons = formula_bad_reasons(formula, en, title, words)
        if reasons:
            counts["formulas_bad"] += 1
            if len(failures) < 40:
                failures.append(
                    f"{where}: {reasons} formula={formula!r} en={en!r}")

    academic = json.loads((ROOT / "academic-v2.json")
                          .read_text(encoding="utf-8"))
    for prompt in academic["prompts"]:
        for stance_name, stance in prompt["stances"].items():
            slots = {s["slot"]: s for s in stance["slots"]}
            for slot in stance["slots"]:
                check_formula(slot.get("structure"), slot.get("en"),
                              slot.get("title"), slot.get("words"),
                              f"academic {prompt['year']}/{prompt['id']}/"
                              f"{stance_name}/{slot['slot']}")
            for entry in stance.get("tab3_sentence_structure", []):
                slot = slots[entry["slot"]]
                if entry.get("formula") != slot["structure"]:
                    counts["tab3_formula_drift"] += 1
                    failures.append(f"tab3 formula drift {prompt['id']}/"
                                    f"{stance_name}/{entry['slot']}")
                if entry.get("example_en") != slot["en"]:
                    counts["tab3_example_drift"] += 1
                    failures.append(f"tab3 example drift {prompt['id']}/"
                                    f"{stance_name}/{entry['slot']}")
                assembly = entry.get("assembly")
                parts = assembly if isinstance(assembly, list) \
                    else [assembly] if assembly else []
                for part in parts:
                    chunks = part["chunks"]
                    for i, chunk in enumerate(chunks):
                        counts["chunks"] += 1
                        counts[f"role:{chunk['role']}"] += 1
                        if chunk["role"] not in ALLOWED_ROLES:
                            counts["chunks_bad"] += 1
                            failures.append(
                                f"unknown role {chunk['role']!r} "
                                f"{prompt['id']}/{entry['slot']}")
                            continue
                        want = verified_role(chunk, chunks, i)
                        if want != chunk["role"]:
                            counts["chunks_bad"] += 1
                            if len(failures) < 40:
                                failures.append(
                                    f"role {chunk['role']}->{want} "
                                    f"{prompt['year']}/{prompt['id']}/"
                                    f"{stance_name}/{entry['slot']} "
                                    f"chunk={chunk['text']!r} "
                                    f"en={slot['en']!r}")
    for name in ("2025.json", "2026.json"):
        data = json.loads((ROOT / name).read_text(encoding="utf-8"))
        for rec in source_records(data):
            check_formula(rec.get("structure"), rec.get("en"),
                          rec.get("title"), rec.get("words"), name)
    hand = json.loads((ROOT / "handwriting.json")
                      .read_text(encoding="utf-8"))
    for rows in hand.values():
        for rec in rows.values():
            check_formula(rec.get("structure"), rec.get("en"),
                          rec.get("title"), rec.get("words"),
                          "handwriting")

    print(json.dumps(dict(sorted(counts.items())), ensure_ascii=False,
                     indent=1))
    if failures:
        print("\nFAILURES (first %d):" % len(failures), file=sys.stderr)
        for failure in failures:
            print(" -", failure, file=sys.stderr)
        return 1
    print("check_frames: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
