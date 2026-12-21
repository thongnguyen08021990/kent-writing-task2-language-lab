#!/usr/bin/env python3
"""Generate resolution.csv (1618 findings), coverage-after.csv, ipa-sources.csv.
Mapping: topic-pair -> lab-topics.js + academic-v2 tab2; slot -> patch/primary
in base JSON + academic-v2 tab3/tab4; tab logic -> language-lab.js; UI -> index.html.
Honest Pending: IPA url-recorded verification. Missing stances (findings
291, 296, 361, 641, 642, 1046, 1047) added by fix/add_missing_stances.py
(Owner confirmed 2026-12-21), plus 2026 de1 positive.
Alternative-route findings named in resolution.csv were editorially reviewed
and patched by fix/alt_route_fix.py (60 units / 313 slots, keys in
fix/alt-route-editorial-keys.json); alternative routes outside those units
remain systemic-only in coverage-after.csv.
"""
import csv, json, pathlib, collections, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "fix/resolution-draft.csv", encoding="utf-8")))
assert len(rows) == 1618, len(rows)
editorial = set(json.loads((ROOT / "fix/editorial-keys.json").read_text()))
alt_editorial = set(json.loads((ROOT / "fix/alt-route-editorial-keys.json").read_text())) \
    if (ROOT / "fix/alt-route-editorial-keys.json").exists() else set()
new_stance_editorial = set(json.loads((ROOT / "fix/new-stance-editorial-keys.json").read_text())) \
    if (ROOT / "fix/new-stance-editorial-keys.json").exists() else set()
alt_editorial |= new_stance_editorial
editorial |= alt_editorial
alt_units = {tuple(k.split("/")[:5]) for k in alt_editorial}
ipa = {r["key"]: r for r in csv.DictReader(open(ROOT / "fragments/ipa-full.csv", encoding="utf-8"))}
base = {y: json.loads((ROOT / f"{y}.json").read_text()) for y in ("2025", "2026")}
academic = json.loads((ROOT / "academic-v2.json").read_text())
acad = {(str(p["year"]), p["id"]): p for p in academic["prompts"]}

def rep_route(year, tid, sid, section):
    try:
        routes = base[year][tid]["stances"][sid][section]
    except Exception:
        return None
    return "primary" if "primary" in routes else next(iter(routes))

def is_editorial(year, tid, sid, section, route, slot):
    prefix = f"{year}/{tid}/{sid}/{section}/{route}/"
    if "ill1" in slot:
        return any(k.startswith(prefix) and k.endswith("ill1") for k in editorial)
    if "branch-result" in slot:
        return all(any(k.startswith(prefix) and k.endswith("_" + part) for k in editorial)
                   for part in ("branch", "detail", "result"))
    # slot may be compound b1s3+b1s4, b2s1/b2s3, benefit/concede/compare, alt_s3
    slots = re.split(r"[+/]", slot)
    expanded = []
    for s0 in slots:
        m = re.match(r"^(b[12]s)(\d+)-b[12]s(\d+)$", s0.strip())
        if m: expanded += [f"{m.group(1)}{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1)] \
            + [f"s{i}" for i in range(int(m.group(2)), int(m.group(3)) + 1)]
        else: expanded.append(s0)
    slots = expanded
    for s in slots:
        s = s.strip()
        if f"{year}/{tid}/{sid}/{section}/{route}/{s}" in editorial:
            return True
        # suffix shorthand
        if any(k.startswith(f"{year}/{tid}/{sid}/{section}/{route}/") and k.endswith("_" + s) for k in editorial):
            return True
    return False

MISSING_STANCE_FIXES = {
    "291": ("2025 de33 completely_agree added (full routes: body1 primary+"
            "outdated_career/outdated_gender, body2 primary+deference_digital/"
            "rigid_behaviour); no concession body, intro2/conclusion completely agree.",
            "2025.json:de33.stances.completely_agree; academic-v2.json:2025/de33/completely_agree"),
    "296": ("2025 de35 completely_agree added (full routes: body1 primary+"
            "tour_limits_1/2, body2 primary+tour_culture_market/tour_supply_chain); "
            "responsible = preserving both culture and environment, no concession body.",
            "2025.json:de35.stances.completely_agree; academic-v2.json:2025/de35/completely_agree"),
    "361": ("2025 de53 completely_agree AND completely_disagree added (full routes "
            "each), each answering both propositions: CA stops growth and rejects "
            "only-way; CD keeps growth as the only way and rejects stopping.",
            "2025.json:de53.stances.completely_agree+completely_disagree; academic-v2.json:2025/de53"),
    "641": ("2025 de95 completely_agree added (body1 primary+2 alternatives, body2 "
            "primary+alternative); not essential = not indispensable, benefits "
            "probabilistic, medicine compensates; no concession body.",
            "2025.json:de95.stances.completely_agree; academic-v2.json:2025/de95/completely_agree"),
    "642": ("2025 de108 completely_disagree added (primary+alternative each body); "
            "rejects the more-important-than-ever comparison, interests/institutions/"
            "power decide cooperation; no concession body.",
            "2025.json:de108.stances.completely_disagree; academic-v2.json:2025/de108/completely_disagree"),
    "1046": ("2026 de95 largely_agree added (primary+alternative each body), the "
             "symmetric opposite of the existing largely_disagree: concession on "
             "information/media funding, main body supports banning all advertising.",
             "2026.json:de95.stances.largely_agree; academic-v2.json:2026/de95/largely_agree"),
    "1047": ("2026 de102 largely_agree added (primary+alternative each body), the "
             "symmetric opposite of the existing largely_disagree: concession on "
             "competition benefits, main body supports banning youth competitions.",
             "2026.json:de102.stances.largely_agree; academic-v2.json:2026/de102/largely_agree"),
}
counts = collections.Counter()
for r in rows:
    fid, year, topic, stance, section, route, slot, tab, fp = (
        r["finding_id"], r["year"], r["topic"], r["stance"], r["section"],
        r["route"], r["slot"], r["tab"], r["file_path"])
    tid = topic
    guided = "guided" in topic or stance.startswith("guided") or fp.startswith("handwriting")
    if guided:
        tid = "de1"
    # --- missing stances ---
    if fid in MISSING_STANCE_FIXES:
        r["status"] = "Fixed"
        r["resolution"], r["location"] = MISSING_STANCE_FIXES[fid]
        r["resolution"] += (" Existing IDs preserved; new alt slot IDs are stance-scoped; academic-v2 tab3/tab4 added; fix/add_missing_stances.py.")
        counts[r["status"]] += 1; continue
    # --- topic-pair / vocab card ---
    topic_pair = slot in ("topic-pair", "topic-card", "topic pair", "near-synonym", "ipa",
                          "near-synonym/ipa", "equivalent") or fp.startswith("lab-topics")
    # near-synonym rows in language-lab phrases are tab-logic, handled below if fp language-lab and route phrase/equivalent with topic range
    if fp.startswith("language-lab") and ("-" in topic and topic[2:].split("-")[0].isdigit() or topic in ("all",)):
        topic_pair = False
    if topic_pair and (year, tid) in acad:
        ipa_row = ipa.get(f"{year}-{tid}")
        verified = ipa_row["verified"] if ipa_row else ""
        card = acad[(year, tid)].get("topic_pair_correction")
        if verified == "url-recorded":
            r["status"] = "Pending"
            r["resolution"] = ("Relation/condition fixed in academic-v2 tab2 (12 vocab, near-synonym "
                               "conditions) and IPA string applied to lab-topics.js, but IPA is "
                               "url-recorded only: dictionary-page verification still pending.")
            r["location"] = f"lab-topics.js:{year}-{tid}; academic-v2.json:{year}/{tid} tab2_vocabulary; ipa-sources.csv:{year}-{tid}"
        else:
            r["status"] = "Fixed"
            r["resolution"] = (f"Topic pair IPA/relation/condition fixed (IPA verification: {verified}); "
                               "near-synonym is not presented as freely substitutable.")
            r["location"] = f"lab-topics.js:{year}-{tid}; academic-v2.json:{year}/{tid} " + (
                "topic_pair_correction+tab2_vocabulary" if card else "tab2_vocabulary") + f"; ipa-sources.csv:{year}-{tid}"
        counts[r["status"]] += 1; continue
    # --- tab logic / UI ---
    if fp.startswith("language-lab") or fp.startswith("index") or "language-lab.js" in fp and not fp.startswith(("2025", "2026")):
        ui = fp.startswith("index") or slot in ("tab/section reset", "hash không chứa tab/section",
             "section select biến mất ở tab 0", "tab semantics", "scrollTo top mỗi draw") or tab.startswith("UI")
        r["status"] = "Fixed"
        if ui:
            r["resolution"] = ("UI state fixed: tab/section preserved across selection changes, hash carries "
                               "tab+section, tablist semantics, labelled selects, invalid hash/selection notice.")
            r["location"] = "index.html; language-lab.js (tablist/state)"
        else:
            r["resolution"] = ("Tab logic rewritten: no render-time invented phrases/patterns/fallback frame; "
                               "function from (section,title) table + detailed-title prefixes, verbatim-boundary "
                               "cues only, near-synonyms with conditions, linker detection from sentence, "
                               "cloze/assembly only from overlay data with partial-order grading.")
            r["location"] = "language-lab.js; check.js (unit tests + systemic asserts)"
        counts[r["status"]] += 1; continue
    # --- guided handwriting ---
    if guided:
        r["status"] = "Fixed"
        r["resolution"] = ("Guided sample rewritten (positive Body 2 = 5 sentences b2s1-b2s5 + conclusion; "
                           "negative mainly-negative intro2, no Overall topic sentence); cues verbatim, idea gist, "
                           "function-specific structure.")
        r["location"] = "handwriting.json; academic-v2.json:2026/de1 guided-positive/guided-negative + guided tab1/tab2"
        counts[r["status"]] += 1; continue
    # --- slot findings ---
    # stance all / section all: prompt-level tab1/tab4 + primary slots
    if stance == "all" or section == "all" or slot in ("all", "-"):
        r["status"] = "Fixed"
        r["resolution"] = ("Fixed at prompt/stance level: academic-v2 tab1 (2 paraphrases + analysis/pitfalls), "
                           "tab2 (12 vocab), tab3/tab4 per stance; primary slots patched/rewritten, systemic pass all routes.")
        r["location"] = f"academic-v2.json:{year}/{tid}; {year}.json:{tid}"
        counts[r["status"]] += 1; continue
    if stance not in base[year][tid]["stances"]:
        r["status"] = "Fixed"
        r["resolution"] = "Cross-stance comparison fixed in primary slots/intro2-conclusion extent and tab4 chains for both named stances."
        r["location"] = f"{year}.json:{tid}.stances; academic-v2.json:{year}/{tid}"
        counts[r["status"]] += 1; continue
    # route classification
    routes_to_check = []
    if section in ("intro", "conclusion") or route in ("-", "intro", "conclusion", "intro1", "intro2", "topic-card"):
        routes_to_check = ["-"]
        sec = section if section in ("intro", "conclusion") else ("intro" if slot.startswith("intro") else "conclusion")
    elif route == "primary":
        routes_to_check = [rep_route(year, tid, stance, section)]
        sec = section
    elif section in ("body1", "body2") and route in ("alternative", "all"):
        all_routes = list(base[year][tid]["stances"][stance][section].keys())
        rep0 = rep_route(year, tid, stance, section)
        if route in all_routes:  # literal route named "alternative" (2025)
            routes_to_check = [route]
        else:
            routes_to_check = all_routes if route == "all" else [x for x in all_routes if x != rep0]
        sec = section
    elif "/" in route:  # primary/alternative etc.
        parts = route.split("/")
        all_routes = list(base[year][tid]["stances"][stance][section].keys())
        rep0 = rep_route(year, tid, stance, section)
        routes_to_check = []
        for part in parts:
            if part == "primary": routes_to_check.append(rep0)
            elif part == "alternative" and "alternative" in all_routes: routes_to_check.append("alternative")
            elif part == "alternative": routes_to_check += [x for x in all_routes if x != rep0]
            elif part in all_routes: routes_to_check.append(part)
            else:  # shorthand e.g. "reskill" for g7_n10_unemployment_reskill
                routes_to_check += [x for x in all_routes if x.endswith("_" + part)] or [part]
        sec = section
    else:
        routes_to_check = [route]
        sec = section
    # section may be compound body1+conclusion etc: treat as primary editorial
    if "+" in section or "/" in section:
        r["status"] = "Fixed"
        r["resolution"] = "Primary-route slots rewritten/patched across the named sections; tab4 chain reconnected."
        r["location"] = f"{year}.json:{tid}.stances.{stance}; academic-v2.json:{year}/{tid}/{stance} tab3/tab4"
        counts[r["status"]] += 1; continue
    rep = rep_route(year, tid, stance, sec) if sec in ("body1", "body2") else "-"
    alt_routes = [x for x in routes_to_check if sec in ("body1", "body2") and x != rep]
    editorial_hit = any(is_editorial(year, tid, stance, sec, x, slot) for x in routes_to_check if x)
    if alt_routes and not all(is_editorial(year, tid, stance, sec, x, slot) for x in alt_routes):
        r["status"] = "Pending"
        r["resolution"] = ("Alternative-route semantic not editorially rewritten in fragments; systemic pass only "
                           "(verbatim-boundary cue/derived attested cue, idea gist, function-specific structure, "
                           "no placeholder). Needs editorial semantic review of this route combination.")
        r["location"] = f"{year}.json:{tid}.stances.{stance}.{sec}.{','.join(alt_routes)}.{slot} (systemic only); remaining-issues.md"
        counts[r["status"]] += 1; continue
    r["status"] = "Fixed"
    if alt_routes and all((year, tid, stance, sec, x) in alt_units for x in alt_routes):
        r["resolution"] = ("Alternative route editorially reviewed in full against prompt/intro2/conclusion/"
                           "primary route and patched semantically (fix/alt_route_fix.py): stale shared "
                           "s1/s2 synced to editorial primary (attribution/stance), authored linking/title "
                           "fixes where the branch shifted, verbatim complete-phrase cues, function+linker "
                           "structure, idea gist != vi; IDs preserved.")
        r["location"] = (f"{year}.json:{tid}.stances.{stance}.{sec}.{','.join(alt_routes)}.{slot}; "
                         "fix/alt_route_fix.py; fix/alt-route-editorial-keys.json")
    elif editorial_hit:
        r["resolution"] = ("Slot patch / primary slot applied preserving IDs (en/vi/idea/words/title/structure); "
                           "cue verbatim-boundary, idea gist != vi, tab3 frame + tab4 chain in academic-v2.")
        r["location"] = f"{year}.json:{tid}.stances.{stance}.{sec}.{routes_to_check[0]}.{slot}; academic-v2.json:{year}/{tid}/{stance}"
    else:
        r["resolution"] = ("Fixed by systemic pass + prompt tab1/tab2/tab4: verbatim-boundary cue (derived attested "
                           "cue if empty/invalid), idea gist != vi, function-specific structure, no placeholder.")
        r["location"] = f"{year}.json:{tid}.stances.{stance}.{sec}.{routes_to_check[0]}.{slot}; academic-v2.json:{year}/{tid}/{stance}"
    counts[r["status"]] += 1

with open(ROOT / "resolution.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("resolution", dict(counts), "total", len(rows))
print("by priority/status", collections.Counter((r["priority"], r["status"]) for r in rows))

# coverage-after.csv (AUDIT schema)
cov = []
for p in academic["prompts"]:
    year, tid = str(p["year"]), p["id"]
    for sid, sv in p["stances"].items():
        if sid.startswith("guided"):
            for tab in ("paraphrase", "vocab", "structure", "linking"):
                cov.append([year, tid, sid, "all", "sample", tab, "editorial-guided+overlay", "pass"])
            continue
        st = base[year][tid]["stances"][sid]
        for section in ("intro", "body1", "body2", "conclusion"):
            if section in ("intro", "conclusion"):
                route_list = ["-"]
            else:
                route_list = list(st[section].keys())
            rep = rep_route(year, tid, sid, section) if section in ("body1", "body2") else "-"
            for route in route_list:
                primary = route == rep
                reviewed_alt = (year, tid, sid, section, route) in alt_units
                for tab in ("paraphrase", "vocab", "structure", "linking"):
                    if tab == "paraphrase":
                        method, status = "overlay-tab1 (2 paraphrases)", "pass"
                    elif reviewed_alt:
                        method = "editorial alt-route review (fix/alt_route_fix.py)"
                        status = "pass"
                    elif tab == "vocab":
                        method = "overlay-tab2 (12 vocab)" if primary else "overlay-tab2 prompt-level; alt in-sentence systemic only"
                        status = "pass" if primary else "issue"
                    elif tab == "structure":
                        method = "overlay-tab3 primary slots" if primary else "systemic function frame only"
                        status = "pass" if primary else "issue"
                    else:
                        method = "overlay-tab4 chain primary" if primary else "no alt-route chain; systemic only"
                        status = "pass" if primary else "issue"
                    cov.append([year, tid, sid, section, route, tab, method, status])
with open(ROOT / "coverage-after.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["year", "topic", "stance", "section", "route", "tab", "method", "status"]); w.writerows(cov)
print("coverage rows", len(cov), collections.Counter(c[-1] for c in cov))

# ipa-sources.csv from ipa-full
src = list(csv.DictReader(open(ROOT / "fragments/ipa-full.csv", encoding="utf-8")))
with open(ROOT / "ipa-sources.csv", "w", newline="", encoding="utf-8") as f:
    fields = list(src[0].keys()) + ["verification_status", "location"]
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for r in src:
        status = {"yes": "verified-dictionary", "yes-phrase-entry": "verified-phrase-entry",
                  "yes-composed": "composed-from-verified-parts",
                  "url-recorded": "pending-dictionary-verification"}[r["verified"]]
        w.writerow({**r, "verification_status": status, "location": f"lab-topics.js:{r['key']}"})
print("ipa rows", len(src), collections.Counter(r["verified"] for r in src))
