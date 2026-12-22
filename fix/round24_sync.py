#!/usr/bin/env python3
"""Round-24 integrator sync: overlay (academic-v2.json) from source.

Pipeline (integrator round 24): ... round23_source ->
round23_sync -> round23_overlay -> round24_source ->
round24_sync -> round24_overlay -> node check.js.

The sync logic is shared with round23_sync and runs after BOTH
source rounds: round23_sync after round23_source, this script
after round24_source.  It syncs every overlay slot's
en/vi/idea/words/structure/title/mark from its source record
(primary/named route slot in 2025.json/2026.json, guided slots
from handwriting.json), prompt title/question, the matching tab3
entry's example_en/formula/function (= synced en/structure/
title), stance position where it quoted a changed VI verbatim,
and tab4 chains rebuilt from the actual slot VI.

Preserved: tab1 paraphrases, tab2 vocabulary (except usage_kind
attestation recomputed word-boundary against the synced slot
ENs), tab3 cloze/assembly except where EN changed (cloze span
re-anchored or nulled with a reason here; assembly parts whose
join no longer matches the synced EN are re-chunked by
round24_overlay, which runs after this script).  Round-24 title
and formula edits live in the source records (propagated by
round24_source section E), so syncing titles/structure from
source preserves them instead of undoing the overlay edits.

Idempotent: every write is set-to-source-value; a second run
reports zero changes.  No commit.
"""
import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(
        str(Path(__file__).resolve().parent / "round23_sync.py"),
        run_name="__main__")
