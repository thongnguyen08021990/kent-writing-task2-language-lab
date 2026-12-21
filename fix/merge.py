#!/usr/bin/env python3
"""Merge Language Lab fragments (batch A-P + pilot) into base data.

Order: pilot primary slots -> batch primary slots / slot_patches ->
systemic pass over ALL routes (words cue verbatim-boundary or derived
attested cue, idea gist != vi, function-specific structure, no
undefined/null/placeholder) -> academic-v2.json (270 prompts).
IDs are preserved; exceptions are documented in FIX_REPORT.md
(guided-positive body2 slot IDs, one inserted synthesis slot).
No push/deploy. Run from repo root: python3 fix/merge.py
"""
import copy, csv, glob, json, re, collections, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def dump(p, obj, indent=2):
    (ROOT / p).write_text(json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")

stats = collections.Counter()
editorial = set()   # canonical keys touched by fragment editorial content
patch_targets = set()

base = {str(y): load(f"{y}.json") for y in (2025, 2026)}
handwriting = load("handwriting.json")
ipa_rows = {r["key"]: r for r in csv.DictReader(open(ROOT / "fragments/ipa-full.csv", encoding="utf-8"))}
lab_fixed = {k: json.loads(v) for k, v in re.findall(r'"(\d+-de\d+)":\s*(\[.*?\])',
             (ROOT / "fragments/lab-topics-fixed.js").read_text(encoding="utf-8"))}

# ---------- fragment prompts ----------
batch_files = sorted(glob.glob(str(ROOT / "fragments/batch-*.json")))
fragments = []  # (source, prompt) in apply order: pilot first, then batches
pilot = load("pilot/pilot-data.json")
for p in pilot["prompts"]:
    fragments.append(("pilot/pilot-data.json", p))
batch_prompts = {}
for f in batch_files:
    d = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
    for p in d["prompts"]:
        fragments.append((f"fragments/{pathlib.Path(f).name}", p))
        batch_prompts[(str(p["year"]), p["id"])] = p

def rep_route(stance, section):
    routes = stance[section]
    return "primary" if "primary" in routes else next(iter(routes))

def get_record(year, tid, sid, section, route, slot):
    st = base[str(year)][tid]["stances"][sid]
    if section in ("intro", "conclusion"):
        return st[section][slot]
    return st[section][route][slot]

def apply_fields(rec, data, key):
    for field in ("en", "vi", "idea", "words", "title", "structure", "mark"):
        if data.get(field) not in (None, ""):
            rec[field] = copy.deepcopy(data[field])
    editorial.add(key)

def apply_patch(year, tid, sid, section, route, slot, data, insert_after=None):
    key = f"{year}/{tid}/{sid}/{section}/{route}/{slot}"
    st = base[str(year)][tid]["stances"][sid]
    if insert_after is not None:
        rows = st[section][route]
        if slot in rows:
            apply_fields(rows[slot], data, key); return
        new = {}
        for k, v in rows.items():
            new[k] = v
            if k == insert_after:
                rec = {"section": section, "mark": "S6"}
                apply_fields(rec, data, key)
                # canonical field order
                new[slot] = {f: rec[f] for f in ("section", "en", "vi", "idea", "words", "mark", "title", "structure") if f in rec}
        st[section][route] = new
        stats["inserted_slots"] += 1
        patch_targets.add(key)
        return
    if section in ("body1", "body2"):
        rows = st[section][route]
        if slot not in rows:  # fragment shorthand e.g. alt_s3 -> ..._alt_s3 (preserve base ID)
            cands = [k for k in rows if k.endswith("_" + slot)]
            if len(cands) == 1: slot = cands[0]
    rec = get_record(year, tid, sid, section, route, slot)
    apply_fields(rec, data, key)
    patch_targets.add(key)
    stats["patch_targets_applied"] += 1

def apply_primary(year, tid, sid, slots):
    """slots: fragment primary-route list. Map by slot ID; if ID absent in
    representative route, map by position within section (preserves base IDs)."""
    st = base[str(year)][tid]["stances"][sid]
    by_section = collections.defaultdict(list)
    for s in slots: by_section[s["section"]].append(s)
    for section, sec_slots in by_section.items():
        if section in ("intro", "conclusion"):
            rows, route = st[section], "-"
        else:
            route = rep_route(st, section); rows = st[section][route]
        base_ids = list(rows.keys())
        frag_order = []
        for i, s in enumerate(sec_slots):
            slot = s["slot"] if s["slot"] in rows else (base_ids[i] if i < len(base_ids) else s["slot"])
            if slot not in rows:
                stats["primary_slot_unmapped"] += 1; continue
            frag_order.append(slot)
            apply_fields(rows[slot], s, f"{year}/{tid}/{sid}/{section}/{route}/{slot}")
            stats["primary_slots_applied"] += 1
        # reorder route keys to fragment order for present IDs, omitted IDs keep place
        if section in ("body1", "body2") and frag_order:
            it = iter(frag_order)
            new_order = [next(it) if k in frag_order else k for k in base_ids]
            if new_order != base_ids:
                st[section][route] = {k: rows[k] for k in new_order}
                stats["routes_reordered"] += 1

guided_prompt = None
for source, p in fragments:
    year, tid = p["year"], p["id"]
    if tid in ("guided", "de1-guided"):
        guided_prompt = p
        for sid, sv in p["stances"].items():  # positive / negative
            rows = {}
            for s in sv.get("slots", []):
                rec = {"section": s["section"]}
                for f in ("en", "vi", "idea", "words", "mark", "title", "structure"):
                    if s.get(f) not in (None, ""): rec[f] = copy.deepcopy(s[f])
                rows[s["slot"]] = {f: rec[f] for f in ("section", "en", "vi", "idea", "words", "mark", "title", "structure") if f in rec}
                editorial.add(f"2026/de1/guided-{sid}/{s['section']}/sample/{s['slot']}")
                stats["guided_slots_applied"] += 1
            handwriting[sid] = rows
        # extra patches targeting 2026.json de1 default
        for x in p.get("extra_slot_patches", []) or []:
            target = x.get("target", "")
            m = re.match(r"2026\.json:de1\.stances\.default\.(intro|conclusion)\.(\w+)$", target)
            m2 = re.match(r"2026\.json:de1\.stances\.default\.(body1|body2)\.(\w+)\.(\w+)$", target)
            if m:
                apply_patch(2026, "de1", "default", m.group(1), "-", m.group(2), x)
            elif m2:
                apply_patch(2026, "de1", "default", m2.group(1), m2.group(2), m2.group(3), x)
            else:
                stats["extra_patch_unapplied_stance_list"] += 1  # new stance: pending
        continue
    # primary slots (stances with slots)
    for sid, sv in (p.get("stances") or {}).items():
        if sv.get("slots"):
            apply_primary(year, tid, sid, sv["slots"])
        for x in sv.get("slot_patches", []) or []:
            data = x.get("fields") or x
            if x.get("action") == "insert":
                apply_patch(year, tid, sid, x["section"], x.get("route", "-"), x["slot"], data,
                            insert_after=x.get("insert_after"))
            else:
                apply_patch(year, tid, sid, x["section"], x.get("route", "-"), x["slot"], data)
    # top-level slot_patches (variants A/B/C/I)
    for x in p.get("slot_patches", []) or []:
        data = x.get("patched") or x.get("patch") or x
        if x.get("applies_to"):
            targets = [(a["stance"], a["section"], a.get("route", "-"), a["slot"]) for a in x["applies_to"]]
        else:
            targets = [(x["stance"], x["section"], x.get("route", "-"), x["slot"])]
        for sid, section, route, slot in targets:
            apply_patch(year, tid, sid, section, route, slot, data)
    # alternative-route patches (G) and extra patches (H de108)
    for x in p.get("alternative_route_patches", []) or []:
        for s in x["slots"]:
            apply_patch(year, tid, x["stance"], x["section"], x["route"], s["slot"], s)
    for x in p.get("extra_slot_patches", []) or []:
        if x.get("stance") and x.get("route"):
            section = "body1" if "body1" in x["route"] else "body2"
            apply_patch(year, tid, x["stance"], section, x["route"], x["slot"], x)

# ---------- systemic pass over ALL routes ----------
WORD = re.compile(r"[A-Za-z0-9'’-]")
def cue_hits(en, cue):
    out, hay, needle = [], en.lower(), str(cue).strip().lower()
    if not needle: return out
    i = hay.find(needle)
    while i != -1:
        end = i + len(needle)
        before = en[i-1] if i else ""
        after = en[end] if end < len(en) else ""
        if not WORD.match(before or " ") and not WORD.match(after or " "):
            out.append((i, end))
        i = hay.find(needle, i + 1)
    return out

LINKERS = ["on the other hand", "more importantly", "in contrast", "for example",
           "for instance", "as a result", "in addition", "in conclusion", "in practice",
           "on balance", "this means that", "one reason is that", "admittedly", "however",
           "nevertheless", "furthermore", "moreover", "consequently", "therefore", "overall", "thus"]
STOP = set("""the a an and or but if then than that this these those there here it its is are was were be been being
have has had do does did will would can could should may might must of in on at to for with by from as into over under
between about after before when while because although so such more most other some any no not only also very just
they them their he she we you i people one two""".split())

def derive_cue(en, vocab_terms):
    for term in sorted(vocab_terms, key=len, reverse=True):
        if term.lower() in LINKERS: continue
        hits = cue_hits(en, term)
        if hits:
            s, e = hits[0]; return en[s:e]
    # best content-word window (2-4 tokens, no punctuation crossing)
    tokens = [(m.group(), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'’-]*", en)]
    best, best_score = None, -1
    for n in (2, 3, 4):
        for i in range(len(tokens) - n + 1):
            win = tokens[i:i+n]
            text = en[win[0][1]:win[-1][2]]
            if re.search(r"[,.;:!?()\"“”]", text): continue
            if win[0][0].lower() in STOP or win[-1][0].lower() in STOP: continue
            before = en[win[0][1]-1] if win[0][1] else ""
            after = en[win[-1][2]] if win[-1][2] < len(en) else ""
            if WORD.match(before or " ") or WORD.match(after or " "): continue
            content = sum(1 for t, _, _ in win if t.lower() not in STOP and len(t) > 2)
            stop_mid = sum(1 for t, _, _ in win[1:-1] if t.lower() in STOP or t.lower() in ("where","which","who","without","within","across","through","during","against","towards","toward"))
            score = content * 3 - stop_mid * 5 - (n - 2) + sum(2 for t, _, _ in win if re.search(r"(tion|sion|ness|ment|ity|ance|ence|ship|hood)$", t.lower())) + sum(1 for t, _, _ in win if re.search(r"(ous|ive|al|ic|ful|less)$", t.lower()))
            if score > best_score:
                best, best_score = text, score
    if best: return best
    return tokens[0][0] if tokens else en.split()[0]

INCOMPLETE_END = set("của và để trong một các những là có được cho với khi nếu vì nên nhưng mà ở trên dưới về theo bằng từ đến thể bị đã sẽ còn cũng như hay hoặc rồi thì thay gần khỏi qua tới vào ra lên xuống giữa quanh dọc nhờ bởi tại ngoài trước sau thêm nữa đang rất quá khá hơi vẫn chỉ mới đều cả mỗi mọi từng chính riêng".split())
def gist(vi):
    text = re.sub(r"\s+", " ", vi).strip().rstrip(".")
    text = re.sub(r"^(Ví dụ|Chẳng hạn|Tuy nhiên|Do đó|Vì vậy|Nhìn chung|Tóm lại|Thật vậy|Ngược lại|Hơn nữa|Ngoài ra|Trong thực tế),\s*", "", text)
    clauses = re.split(r"\s*[,;:]\s*|\s+—\s+", text)
    out = clauses[0]
    for c in clauses[1:]:
        if len(out) >= 55: break
        if len(out) + 2 + len(c) <= 85: out = f"{out}, {c}"
        else:
            # add words from next clause up to limit so short first clauses
            # (lists, fronted phrases) do not become the whole gist
            room = 78 - len(out) - 2
            if room > 12:
                part = c[:room].rsplit(" ", 1)[0]
                out = f"{out}, {part}"
            break
    if len(out) > 82:
        cut = out[:82]
        # cut at last conjunction/comma boundary if reasonably late
        m = list(re.finditer(r"\s+(vì|nên|nhưng|trong khi|đồng thời|thay vì|mà|khi|qua|đến|cho|với|và)\s+", cut))
        if m and m[-1].start() > 40:
            out = cut[:m[-1].start()]
        else:
            out = cut.rsplit(" ", 1)[0]
    words = out.split()
    while len(words) > 4 and words[-1].strip(",").lower() in INCOMPLETE_END:
        words.pop()
    out = " ".join(words).strip(" ,;:")
    if out and out[0].islower(): out = out[0].upper() + out[1:]
    if out == vi.strip().rstrip(".") or out == vi.strip():
        out = " ".join(out.split()[:10]).strip(" ,;:")
        words = out.split()
        while len(words) > 4 and words[-1].lower() in INCOMPLETE_END: words.pop()
        out = " ".join(words)
    return out

GENERIC_STRUCTURES = {
    "Một luận điểm rõ ràng mà toàn đoạn sẽ bảo vệ",
    "Luận điểm chính → lý do trực tiếp giải thích vì sao luận điểm đáng tin",
    "Chuỗi lập luận đã có → hệ quả trực tiếp tiếp theo",
    "Nguyên nhân/điều kiện → mắt xích giải thích → kết quả",
    "Lập luận khái quát → tình huống cụ thể minh họa đúng logic",
    "Hai body + thesis → một act of closure hoàn chỉnh, không thêm reasoning mới",
    "Cùng lập trường → một lý do độc lập khác, không lặp lại lý do cũ",
    "Ý chung → thành phần, điều kiện hoặc khía cạnh cụ thể",
    "External View A ↔ External View B → tiêu chí quyết định → Position C của người viết",
    "Hai yếu tố → yếu tố nào đáng được coi trọng hơn và vì sao",
    "Luận điểm → giới hạn hoặc điều kiện để luận điểm chính xác hơn",
}
GENERIC_PREFIXES = ("Hướng 1 —", "Nhượng bộ ngắn →", "Tổng hợp giá trị", "Nêu lập trường trả lời trực tiếp")

def canonical_title(section, title):
    t = (title or "").strip()
    rules = [
        ("Luận điểm chính", "Luận điểm chính"), ("Quan điểm đối lập", "Luận điểm chính"),
        ("Cơ chế", "Cơ chế"), ("Hệ quả", "Hệ quả"), ("Minh họa", "Minh họa"),
        ("So sánh", "So sánh"), ("Nhượng bộ", "Nhượng bộ"),
        ("Báo trước", "Lập trường của bài"), ("Nêu lập trường", "Lập trường của bài"),
        ("Diễn đạt lại đề", "Diễn đạt lại đề"),
    ]
    for prefix, canon in rules:
        if t.startswith(prefix): return canon
    return t

FRAMES = {
    "Diễn đạt lại đề": "[Chủ thể/phạm vi của đề giữ nguyên] + [động từ chính] + [vế còn lại của đề]",
    "Lập trường của bài": "[Nhượng bộ ngắn nếu có], + [lập trường + mức độ] + because/although [lý do chính]",
    "Luận điểm chính": "[Luận điểm chính của đoạn] + [phạm vi/điều kiện]",
    "Lý do trực tiếp": "[Chủ thể] + [động từ chính] + [lý do trực tiếp]",
    "Lý do bổ sung": "[Lý do độc lập bổ sung] + [phạm vi áp dụng]",
    "Cơ chế": "[Nguyên nhân/điều kiện] → [cơ chế vận hành] → [kết quả]",
    "Cụ thể hóa": "[Ý chung] + [thành phần/điều kiện cụ thể]",
    "Minh họa": "For example, [trường hợp cụ thể] + [kết quả minh họa đúng logic]",
    "Bằng chứng": "[Bằng chứng/số liệu] + [điều bằng chứng cho thấy]",
    "Hệ quả": "[Chuỗi lập luận trước] → [hệ quả trực tiếp]",
    "So sánh": "[Đối tượng A] + [tiêu chí so sánh] + than [đối tượng B]",
    "Nhượng bộ": "Admittedly, [điểm nhượng bộ có giới hạn], but [phần chính nặng hơn]",
    "Cân trọng lượng": "[Hai yếu tố] → [yếu tố nặng hơn] + [tiêu chí cân]",
    "Giới hạn/điều kiện": "[Luận điểm] + [giới hạn/điều kiện để luận điểm chính xác]",
    "Khía cạnh bổ sung": "[Khía cạnh bổ sung] + [quan hệ với luận điểm chính]",
    "Ý nghĩa rộng hơn": "[Hệ quả gần] → [ý nghĩa rộng hơn]",
    "Làm rõ ý": "[Ý cần làm rõ] + [cách hiểu chính xác]",
    "Nối về đề bài": "[Luận điểm đoạn] → [nối về yêu cầu đề]",
    "Tổng hợp Position C": "[Tổng hợp hai phía] + [điều kiện/tiêu chí quyết định]",
    "Khép lập luận": "Overall, [tổng hợp hai thân bài] + [lập trường giữ nguyên mức độ]",
    "Kết luận": "Overall, [tổng hợp hai thân bài] + [lập trường giữ nguyên mức độ]",
    "evaluation": "[Hai yếu tố] → [yếu tố nặng hơn] + [tiêu chí cân]",
}

def all_records():
    for year in ("2025", "2026"):
        for tid, topic in base[year].items():
            for sid, st in topic["stances"].items():
                for section in ("intro", "conclusion"):
                    for slot, rec in st.get(section, {}).items():
                        yield year, tid, sid, section, "-", slot, rec
                for section in ("body1", "body2"):
                    for route, rows in st[section].items():
                        for slot, rec in rows.items():
                            yield year, tid, sid, section, route, slot, rec
    for name, rows in handwriting.items():
        for slot, rec in rows.items():
            yield "2026", "de1", f"guided-{name}", rec["section"], "sample", slot, rec

vocab_by_prompt = {}
for (year, tid), p in batch_prompts.items():
    if tid.endswith("guided"): continue
    vocab_by_prompt[(year, tid)] = [v["term"] for v in p["tab2_vocabulary"]]

for year, tid, sid, section, route, slot, rec in all_records():
    key = f"{year}/{tid}/{sid}/{section}/{route}/{slot}"
    stats["records_total"] += 1
    if key in editorial: stats["records_editorial"] += 1
    else: stats["records_systemic_only"] += 1
    # clean placeholders / nulls
    for f in ("en", "vi", "idea", "title", "structure", "mark"):
        v = rec.get(f)
        if v is None: rec[f] = ""; stats["null_fields_cleaned"] += 1
        elif isinstance(v, str):
            nv = re.sub(r"\b(undefined|null|TODO|TBD|placeholder|lorem ipsum)\b", "", v, flags=re.I).strip()
            nv = re.sub(r"\s{2,}", " ", nv)
            if nv != v: rec[f] = nv; stats["placeholder_fields_cleaned"] += 1
    if not rec.get("mark"):
        rec["mark"] = "S1"; stats["marks_filled"] += 1
    # words cues: verbatim boundary, exact casing, dedupe, drop contained
    kept = []
    for cue in rec.get("words") or []:
        hits = cue_hits(rec["en"], cue)
        if not hits:
            stats["cues_dropped_nonverbatim"] += 1; continue
        exact = rec["en"][hits[0][0]:hits[0][1]]
        if exact.lower() not in [k.lower() for k in kept]:
            kept.append(exact)
    kept = [k for k in kept if not any(k.lower() != o.lower() and k.lower() in o.lower() for o in kept)]
    if len(kept) > 1:
        kept = [k for k in kept if not (len(k.split()) == 1 and (k.lower().endswith("'s") or k.lower() in STOP))] or kept
    non_linker = [k for k in kept if k.lower() not in LINKERS]
    if not non_linker:
        derived = derive_cue(rec["en"], vocab_by_prompt.get((year, tid), []))
        if derived.lower() not in [k.lower() for k in kept]:
            kept.append(derived); stats["cues_derived"] += 1
    rec["words"] = kept
    # idea gist
    idea, vi = (rec.get("idea") or "").strip(), (rec.get("vi") or "").strip()
    truncated_prefix = bool(idea and vi.startswith(idea) and len(idea) < len(vi)
                            and vi[len(idea):len(idea)+1] not in (" ", ",", ".", ";", ":"))
    editorial_truncated = key in editorial and idea and idea in vi and len(idea) >= 55
    if not idea or idea == vi or truncated_prefix or editorial_truncated:
        rec["idea"] = gist(vi); stats["ideas_registed"] += 1
    # structure function-specific; "[NP]" placeholder frames (batch L
    # blanked verbs/adverbs as [NP] too) are invalid: derive a real
    # frame from the sentence + function instead.
    structure = (rec.get("structure") or "").strip()
    if "[NP]" in structure:
        sys.path.insert(0, str(ROOT / "fix"))
        from structure_frames import derive_structure
        rec["structure"] = derive_structure(rec["en"], rec.get("title"),
                                            rec.get("words"))
        stats["structures_derived_np"] += 1
    elif not structure or structure in GENERIC_STRUCTURES or structure.startswith(GENERIC_PREFIXES):
        canon = canonical_title(section, rec.get("title"))
        frame = FRAMES.get(canon, "[Chủ thể] + [động từ chính] + [bổ ngữ/phạm vi]")
        cue = non_linker[0] if non_linker else kept[0]
        rec["structure"] = f"{frame} — cụm then chốt: {cue}."
        stats["structures_derived"] += 1

# ---------- academic-v2.json ----------
STANCE_LABELS = {"default": "Mặc định", "largely_agree": "Đồng ý phần lớn",
    "largely_disagree": "Không đồng ý phần lớn", "completely_agree": "Đồng ý hoàn toàn",
    "completely_disagree": "Không đồng ý hoàn toàn", "agree": "Đồng ý", "disagree": "Không đồng ý",
    "partly_agree": "Đồng ý một phần", "view_a_stronger": "Quan điểm A mạnh hơn",
    "view_b_stronger": "Quan điểm B mạnh hơn", "integrated": "Tích hợp hai phía",
    "balanced": "Cân bằng hai phía", "advantages_outweigh": "Lợi ích lớn hơn",
    "disadvantages_outweigh": "Bất lợi lớn hơn", "positive": "Tích cực", "negative": "Tiêu cực"}

def tab4_chain(year, tid, sid, prompt, primary_slots):
    sv = (prompt.get("stances") or {}).get(sid) or {}
    chain = sv.get("tab4_argument_chain")
    if isinstance(chain, list) and chain and all(isinstance(x, str) for x in chain):
        return chain
    chains = prompt.get("tab4_chains")
    if isinstance(chains, list):
        for c in chains:
            if c.get("stance") == sid and c.get("chain"): return c["chain"]
    # generate from primary sequence (batch B steps keep relation labels)
    steps = ((prompt.get("tab4_argument_chains") or {}).get(sid) or {}).get("steps") if isinstance(prompt.get("tab4_argument_chains"), dict) else None
    out = []
    if steps:
        slot_title = {s["slot"]: s["title"] for s in primary_slots}
        for stp in steps:
            frm, to = stp.get("from", ""), stp.get("to", "")
            to_slot = to.split("/")[-1]
            linker = stp.get("linker_or_reference")
            out.append(f"{frm} → {to}: {stp.get('relation','')} — {slot_title.get(to_slot,'')}"
                       + (f"; từ nối/tham chiếu: {linker}" if linker else "; không có từ nối tường minh"))
        return out
    seq = " → ".join(f"{s['slot']} [{s['title']}]" for s in primary_slots)
    return [f"Chuỗi primary: {seq}",
            "intro2 báo trước lập trường/mức độ; Body 1 và Body 2 triển khai đúng báo trước; conclusion tổng hợp hai thân bài, giữ nguyên mức độ, không thêm luận điểm mới."]

prompts_out = []
for year in ("2025", "2026"):
    for tid in sorted(base[year], key=lambda x: int(x[2:])):
        topic = base[year][tid]
        p = batch_prompts[(year, tid)]
        card = p.get("topic_pair_correction") or p.get("topic_card_patch") or p.get("topic_pair_patch")
        ipa = ipa_rows[f"{year}-{tid}"]
        entry = {"year": int(year), "id": tid, "title": topic["title"], "question": topic["question"],
                 "task_type": p.get("task_type", ""), "tab1_paraphrase": p["tab1_paraphrase"],
                 "tab2_vocabulary": p["tab2_vocabulary"]}
        if card and (card.get("term") or card.get("corrected_term")):
            entry["topic_pair_correction"] = {
                "term": card.get("term") or card.get("corrected_term"),
                "ipa_br": card.get("ipa_br") or card.get("corrected_ipa_br") or f"/{ipa['new']}/",
                "vi": card.get("vi") or card.get("corrected_vi") or "",
                "near_synonym": card.get("near_synonym", ""),
                "near_synonym_ipa_br": card.get("near_synonym_ipa_br", ""),
                "relation": card.get("relation", "related_not_substitutable"),
                "near_synonym_conditions": card.get("near_synonym_conditions") or card.get("condition", ""),
                "source_url": card.get("source_url", ""), "source_name": card.get("source_name", "Cambridge Dictionary (UK)"),
                "ipa_verification": ipa["verified"]}
        elif ipa["verified"] != "url-recorded":
            entry["topic_pair_correction"] = {
                "term": ipa["phrase"], "ipa_br": f"/{ipa['new']}/", "vi": lab_fixed[f"{year}-{tid}"][2],
                "near_synonym": ipa["alt"], "near_synonym_ipa_br": f"/{ipa['new_alt']}/",
                "relation": ipa["relation"], "near_synonym_conditions": ipa["condition"],
                "source_url": ipa["source_urls"], "source_name": "Cambridge Dictionary (UK)",
                "ipa_verification": ipa["verified"]}
        else:
            entry["topic_pair_pending"] = {
                "term": ipa["phrase"], "near_synonym": ipa["alt"], "relation": ipa["relation"],
                "near_synonym_conditions": ipa["condition"], "source_urls": ipa["source_urls"],
                "ipa_verification": "url-recorded — IPA in lab-topics.js, dictionary verification pending"}
        stances_out = {}
        for sid, st in topic["stances"].items():
            frag_stance = (p.get("stances") or {}).get(sid) or {}
            slots = []
            for section in ("intro", "body1", "body2", "conclusion"):
                if section in ("intro", "conclusion"):
                    rows, route = st.get(section, {}), "-"
                else:
                    route = rep_route(st, section); rows = st[section][route]
                for slot, rec in rows.items():
                    slots.append({"slot": slot, "section": section, "route": route, "mark": rec["mark"],
                                  "title": rec["title"], "en": rec["en"], "vi": rec["vi"], "idea": rec["idea"],
                                  "words": rec["words"], "structure": rec["structure"]})
            stances_out[sid] = {
                "label": frag_stance.get("label") or STANCE_LABELS.get(sid, sid),
                "position": frag_stance.get("position") or next((s["idea"] for s in slots if s["slot"] == "intro2"), ""),
                "slots": slots,
                "tab3_sentence_structure": [{"slot": s["slot"], "function": s["title"],
                                             "formula": s["structure"], "example_en": s["en"]} for s in slots],
                "tab4_argument_chain": tab4_chain(year, tid, sid, p, slots)}
        if year == "2026" and tid == "de1" and guided_prompt:
            for sid, sv in guided_prompt["stances"].items():
                slots = []
                for slot, rec in handwriting[sid].items():
                    slots.append({"slot": slot, "section": rec["section"], "route": "sample", "mark": rec["mark"],
                                  "title": rec["title"], "en": rec["en"], "vi": rec["vi"], "idea": rec["idea"],
                                  "words": rec["words"], "structure": rec["structure"]})
                stances_out[f"guided-{sid}"] = {
                    "label": sv.get("label") or f"Guided {sid}", "position": sv.get("position", ""),
                    "slots": slots,
                    "tab3_sentence_structure": [{"slot": s["slot"], "function": s["title"],
                                                 "formula": s["structure"], "example_en": s["en"]} for s in slots],
                    "tab4_argument_chain": sv.get("tab4_argument_chain", [])}
            entry["guided"] = {"tab1_paraphrase": guided_prompt["tab1_paraphrase"],
                               "tab2_vocabulary": guided_prompt["tab2_vocabulary"]}
        entry["stances"] = stances_out
        prompts_out.append(entry)

academic = {"version": "academic-v2",
            "generatedFrom": {"commit": "db5ccee", "files": ["2025.json", "2026.json", "lab-topics.js", "handwriting.json"],
                              "fragments": "fragments/batch-A..P + pilot/pilot-data.json + fragments/ipa-full.csv"},
            "counts": {"prompts": len(prompts_out),
                       "vocab_items": sum(len(p["tab2_vocabulary"]) for p in prompts_out),
                       "paraphrases": sum(len(p["tab1_paraphrase"]["paraphrases"]) for p in prompts_out)},
            "prompts": prompts_out}

dump("2025.json", base["2025"]); dump("2026.json", base["2026"])
dump("handwriting.json", handwriting); dump("academic-v2.json", academic, indent=1)
# lab-topics.js replaced with fixed verbatim
(ROOT / "lab-topics.js").write_text((ROOT / "fragments/lab-topics-fixed.js").read_text(encoding="utf-8"), encoding="utf-8")
print(json.dumps(dict(stats), ensure_ascii=False, indent=1))
print("academic counts", academic["counts"])
(ROOT / "fix/merge-stats.json").write_text(json.dumps(dict(stats), ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "fix/editorial-keys.json").write_text(json.dumps(sorted(editorial), ensure_ascii=False), encoding="utf-8")
