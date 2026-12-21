#!/usr/bin/env python3
"""Editorial semantic fix for the 62 Pending alternative-route findings.

Scope (Owner-confirmed): the 60 alternative-route units named by those
findings in resolution.csv (313 slots). Every unit was read in full against
its prompt, intro2, conclusion, the other body paragraph and the primary
route. This script applies, preserving all topic/stance/route/slot IDs:

1. Shared s1/s2 slots that had gone stale against the editorially fixed
   primary route are synced to the primary en/vi/title. This removes the
   five P0 "Supporters of this view..." attributions in 2026
   de31/de35/de40/de50/de59 view_a_stronger Body 1 (the opposing view was
   being presented as "this view"), the same fault in de29/de31-integrated/
   de31-view_b, and stance-weakening topic sentences (de67 "some functions"/
   "not obsolete", de68 costs vs deposit reward, de69 missing
   "substantially", de73 "opposing view"/vi "học tại nhà", de81 added
   "social background"/"also", de87/de90 concessions endorsing the opposing
   position, de124 "Cycling use", de130 absolute "cannot replicate",
   de140 "also help" vs priority, de144 "may wish to limit" vs cap,
   de148 "a major purpose" vs main purpose, de34 "renewable" vs the
   prompt's solar/wind, de66 unnamed "second view").
   Vietnamese is corrected where the primary vi itself mismatched the
   fixed English (de50/de59 "quan điểm này" -> "quan điểm đối lập",
   de66 wording).
2. Authored linking fixes where an alternative branch shifted argument
   without a linker: de82 (local services as a different response, not a
   consequence of relocation), de108 (deterrence depends on detection,
   limiting the prison concession), de144 (progressive tax explicitly
   "rather than a rigid cap", matching the integrated stance).
3. Title/function corrections: illustrate routes de29/de35 branch
   "Minh họa" -> "Cơ chế" (detail carries the example -> "Minh họa"),
   de29 evaluate branch -> "Ý nghĩa rộng hơn", de35 evaluate branch and
   de108 branch -> "Giới hạn/điều kiện".
4. Cue repair in every reviewed slot: cues must occur verbatim in en;
   fragment cues ("view argue", cues ending in a preposition/modal/
   dangling adjective) are dropped or extended to a complete phrase.
5. Structure rewritten per slot function with the sentence's real linker
   and its relation to the previous slot (branch/detail/result chain),
   naming the repaired cue.
6. idea re-gisted (clause boundary, != vi) wherever en/vi changed.

Routes outside these 60 units are untouched and remain systemic-only;
see remaining-issues.md. academic-v2.json contains primary routes only,
so it is not rebuilt here.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent

UNITS = [
    ('2025', 'de61', 'largely_disagree', 'body1', 'g7_n10_unemployment_health'),
    ('2025', 'de61', 'largely_disagree', 'body1', 'g7_n10_unemployment_reskill'),
    ('2026', 'de108', 'largely_agree', 'body1', 'alternative'),
    ('2026', 'de121', 'largely_disagree', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de121', 'largely_disagree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de123', 'advantages_outweigh', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de124', 'default', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de128', 'largely_agree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de130', 'default', 'body1', 'alternative'),
    ('2026', 'de131', 'completely_agree', 'body2', 'alternative'),
    ('2026', 'de131', 'largely_agree', 'body2', 'alternative'),
    ('2026', 'de140', 'view_b_stronger', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de141', 'advantages_outweigh', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de144', 'integrated', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de147', 'default', 'body2', 'alternative'),
    ('2026', 'de148', 'completely_agree', 'body1', 'alternative'),
    ('2026', 'de152', 'default', 'body1', 'alternative'),
    ('2026', 'de152', 'default', 'body2', 'alternative'),
    ('2026', 'de27', 'completely_agree', 'body2', 'alternative'),
    ('2026', 'de27', 'completely_disagree', 'body2', 'alternative'),
    ('2026', 'de27', 'largely_agree', 'body1', 'alternative'),
    ('2026', 'de29', 'integrated', 'body1', 'illustrate'),
    ('2026', 'de29', 'integrated', 'body1', 'illustrate_and_evaluate'),
    ('2026', 'de29', 'integrated', 'body2', 'illustrate'),
    ('2026', 'de29', 'integrated', 'body2', 'illustrate_and_evaluate'),
    ('2026', 'de30', 'largely_disagree', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de30', 'largely_disagree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de31', 'integrated', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de31', 'view_a_stronger', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de31', 'view_a_stronger', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de31', 'view_b_stronger', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de32', 'default', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de34', 'negative', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de34', 'positive', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de35', 'view_a_stronger', 'body1', 'illustrate'),
    ('2026', 'de35', 'view_a_stronger', 'body1', 'illustrate_and_evaluate'),
    ('2026', 'de39', 'default', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de40', 'view_a_stronger', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de42', 'default', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de50', 'view_a_stronger', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de52', 'default', 'body2', 'alternative'),
    ('2026', 'de56', 'completely_agree', 'body1', 'alternative'),
    ('2026', 'de56', 'largely_agree', 'body1', 'alternative'),
    ('2026', 'de57', 'default', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de59', 'view_a_stronger', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de66', 'integrated', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de67', 'largely_agree', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de67', 'largely_agree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de68', 'default', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de69', 'largely_agree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de73', 'view_a_stronger', 'body1', 'alternative'),
    ('2026', 'de74', 'largely_agree', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de78', 'disagree', 'body2', 'alternative'),
    ('2026', 'de79', 'negative', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de81', 'view_b_stronger', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de82', 'largely_disagree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de85', 'largely_disagree', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de87', 'largely_disagree', 'body1', 'editorial_2026_alternative'),
    ('2026', 'de89', 'default', 'body2', 'editorial_2026_alternative'),
    ('2026', 'de90', 'largely_disagree', 'body1', 'editorial_2026_alternative'),
]

# Authored overrides: (year, topic, stance, section, route, slot) -> fields.
# vi-only entries correct the synced primary Vietnamese.
OVERRIDES = {
    ('2026', 'de50', 'view_a_stronger', 'body1', 'editorial_2026_alternative', 'b1s1'): {
        'vi': 'Những người ủng hộ quan điểm đối lập cho rằng người trưởng thành thông thường nên được tự do chọn thể thao mạo hiểm vì người có đầy đủ thông tin vẫn chấp nhận rủi ro trong nhiều lĩnh vực của cuộc sống.'},
    ('2026', 'de59', 'view_a_stronger', 'body1', 'editorial_2026_alternative', 'b1s1'): {
        'vi': 'Những người ủng hộ quan điểm đối lập cho rằng việc áp dụng robot quá nhanh có thể gây hại khi máy móc thay thế việc làm hoặc đưa ra quyết định quan trọng mà thiếu trách nhiệm giải trình.'},
    ('2026', 'de66', 'integrated', 'body2', 'editorial_2026_alternative', 'b2s1'): {
        'vi': 'Những người ủng hộ việc nghiên cứu quá khứ cho rằng lịch sử vẫn có giá trị vì thể chế và xung đột hiện nay là sản phẩm của những quyết định và mối quan hệ trước đây.'},
    ('2026', 'de82', 'largely_disagree', 'body2', 'editorial_2026_alternative', 'b2_six_a_branch'): {
        'en': 'Reducing journeys where people already live is a different response: residents of a small town may drive to a city for routine appointments because similar services are unavailable nearby.',
        'vi': 'Giảm nhu cầu đi lại ngay tại nơi người dân đang sống là một cách ứng phó khác: cư dân thị trấn nhỏ có thể phải lái xe vào thành phố cho những cuộc hẹn thường lệ vì gần nhà không có dịch vụ tương tự.'},
    ('2026', 'de108', 'largely_agree', 'body1', 'alternative', 'b1_six_a_branch'): {
        'en': 'Deterrence, however, depends on detection: a person considering an offence may pay little attention to the length of a prison sentence if they assume they will never be identified.',
        'vi': 'Tuy nhiên, tác dụng răn đe phụ thuộc vào khả năng bị phát hiện: người đang cân nhắc phạm tội có thể ít để ý đến độ dài án tù nếu cho rằng mình sẽ không bao giờ bị nhận diện.',
        'title': 'Giới hạn/điều kiện'},
    ('2026', 'de108', 'largely_agree', 'body1', 'alternative', 'b1_six_a_result'): {
        'en': 'The same prison sentence can therefore deter in one place and fail to deter in another, depending on how likely detection is.',
        'vi': 'Vì vậy, cùng một án tù có thể răn đe ở nơi này nhưng không răn đe được ở nơi khác, tùy thuộc khả năng bị phát hiện cao hay thấp.'},
    ('2026', 'de144', 'integrated', 'body2', 'editorial_2026_alternative', 'b2_six_a_detail'): {
        'en': 'A progressive tax, rather than a rigid cap, can take a higher share from the top portion of that income without preventing the employer from making the award.',
        'vi': 'Thuế lũy tiến, thay vì một mức trần cứng, có thể lấy tỷ lệ cao hơn từ phần thu nhập trên cùng mà không ngăn người sử dụng lao động trao khoản thưởng đó.'},
    # Title/function corrections on illustrate/evaluate routes.
    ('2026', 'de29', 'integrated', 'body1', 'illustrate', 'b1_six_i_branch'): {'title': 'Cơ chế'},
    ('2026', 'de29', 'integrated', 'body1', 'illustrate', 'b1_six_i_detail'): {'title': 'Minh họa'},
    ('2026', 'de29', 'integrated', 'body2', 'illustrate', 'b2_six_i_branch'): {'title': 'Cơ chế'},
    ('2026', 'de29', 'integrated', 'body1', 'illustrate_and_evaluate', 'b1_six_e_branch'): {'title': 'Ý nghĩa rộng hơn'},
    ('2026', 'de35', 'view_a_stronger', 'body1', 'illustrate', 'b1_six_i_branch'): {'title': 'Cơ chế'},
    ('2026', 'de35', 'view_a_stronger', 'body1', 'illustrate', 'b1_six_i_detail'): {'title': 'Minh họa'},
    ('2026', 'de35', 'view_a_stronger', 'body1', 'illustrate_and_evaluate', 'b1_six_e_branch'): {'title': 'Giới hạn/điều kiện'},
}

BAD_CUE_END = {
    'without', 'in', 'of', 'to', 'for', 'with', 'on', 'at', 'by', 'from',
    'the', 'a', 'an', 'can', 'could', 'may', 'might', 'should', 'would',
    'also', 'argue', 'make', 'transform', 'improve', 'face', 'physical',
    'personal', 'develop', 'streets', 'long-term', 'monitored', 'both',
    'produced', 'opens', 'faces', 'impractical', 'protecting',
    'adequate', 'real', 'every', 'opposing', 'first', 'second',
}
DROP_CUES = {'view argue', 'supporters of the first', 'supporters of the opposing',
             'supporters of the second', 'supporters of this view'}

FRAMES = {
    'Luận điểm chính': '[Luận điểm đoạn: phía/lập trường được nêu tên] + [lý do hoặc phạm vi]',
    'Lý do trực tiếp': '[Lý do trực tiếp] giải thích luận điểm đoạn bằng [cơ chế/hệ quả gần]',
    'Cơ chế': '[Cơ chế] mở nhánh từ luận điểm đoạn: [điều kiện/hành động] → [kết quả trung gian]',
    'Lý do bổ sung': '[Lý do bổ sung] độc lập với lý do trực tiếp, cùng đỡ luận điểm đoạn',
    'Cụ thể hóa': '[Cụ thể hóa] chi tiết của nhánh vừa mở, nối với [kết quả ở câu sau]',
    'Minh họa': '[Minh họa] trường hợp cụ thể khớp luận điểm đoạn, không thêm luận điểm mới',
    'Minh họa có giới hạn': '[Minh họa có giới hạn] trường hợp ngoại lệ + [giới hạn không khái quát]',
    'Hệ quả': '[Hệ quả] khép nhánh: [chi tiết/điều kiện trước] → [kết quả quay về luận điểm]',
    'Giới hạn/điều kiện': '[Giới hạn/điều kiện] điều kiện làm luận điểm chính xác hơn',
    'Ý nghĩa rộng hơn': '[Ý nghĩa rộng hơn] từ hệ quả gần → [ý nghĩa cho đề bài]',
    'Cân trọng lượng': '[Cân trọng lượng] hai yếu tố → [yếu tố nặng hơn + tiêu chí cân]',
    'Nối về đề bài': '[Nối về đề bài] kết quả của đoạn → [câu trả lời trực tiếp cho đề]',
}
LINKERS = ['Admittedly', 'However', 'For example', 'For instance', 'More importantly',
           'In contrast', 'Nevertheless', 'Even where', 'Even when', 'Although',
           'While', 'Because', 'If', 'When', 'Supporters of the opposing view argue that',
           'Supporters of the first view argue that', 'Supporters of the second view argue that',
           'Supporters of this view argue that', 'Supporters of teaching at home argue that',
           'Supporters of studying the past argue that']


def gist(vi):
    vi = vi.strip().rstrip('.')
    first = re.split(r'[;,]', vi)[0].strip()
    if 6 <= len(first.split()) and len(first) <= 95:
        g = first
    else:
        words = vi.split()
        cut = 13
        for i in range(9, min(17, len(words))):
            if words[i].strip(',;') in ('và', 'nhưng', 'vì', 'khi', 'để', 'mà', 'rồi', 'thì', 'nên', 'nếu'):
                cut = i
                break
        g = ' '.join(words[:cut]).strip(',;')
    tail = ('và', 'nhưng', 'vì', 'khi', 'để', 'mà', 'là', 'có', 'thể', 'của',
            'cho', 'với', 'trong', 'một', 'các', 'những', 'được', 'sẽ', 'đã',
            'cũng', 'chỉ', 'này', 'đó', 'rồi', 'thì', 'nên', 'nếu', 'theo',
            'về', 'từ', 'đến', 'sau', 'trước', 'giúp', 'nhằm')
    while len(g.split()) > 6 and g.split()[-1] in tail:
        g = ' '.join(g.split()[:-1])
    return g


def repair_cues(en, words):
    out = []
    for cue in words or []:
        cue = cue.strip()
        if not cue or cue.lower() in DROP_CUES:
            continue
        idx = en.lower().find(cue.lower())
        if idx < 0:
            continue
        cue = en[idx:idx + len(cue)]
        # Extend fragment cues to a complete phrase using following words.
        guard = 0
        while cue.split()[-1].lower().strip('.,;') in BAD_CUE_END and guard < 3:
            rest = en[idx + len(cue):].strip()
            if not rest:
                break
            nxt = rest.split()[0].strip('.,;')
            if not nxt:
                break
            cue = f'{cue} {nxt}'
            guard += 1
        if cue.split()[-1].lower().strip('.,;') in BAD_CUE_END and len(cue.split()) > 2:
            cue = ' '.join(cue.split()[:-1])
        if cue.lower() not in [c.lower() for c in out]:
            out.append(cue)
    out = [c for c in out if not any(c.lower() != o.lower() and c.lower() in o.lower() for o in out)]
    if not out:
        # Derive a verbatim content phrase: words after any opening linker.
        body = re.sub(r'^(Admittedly|However|For example|For instance),?\s+', '', en)
        toks = [t.strip('.,;') for t in body.split()]
        out = [' '.join(toks[:4])]
    return out[:2]


def structure_for(rec):
    frame = FRAMES.get(rec['title'], '[Chủ thể] + [động từ chính] + [bổ ngữ/phạm vi]')
    linker = next((l for l in LINKERS if rec['en'].startswith(l)), None)
    cue = rec['words'][0]
    if linker:
        return f'{linker}, {frame} — cụm then chốt: {cue}.'
    return f'{frame} — cụm then chốt: {cue}.'


def rep_route(stance, section):
    routes = stance[section]
    return 'primary' if 'primary' in routes else next(iter(routes))


def main():
    base = {y: json.loads((ROOT / f'{y}.json').read_text(encoding='utf-8'))
            for y in ('2025', '2026')}
    stats = {'units': 0, 'slots': 0, 'synced_shared': 0, 'overrides': 0,
             'cue_repairs': 0, 'structure_rewrites': 0, 'idea_regists': 0}
    editorial_keys = []
    for year, tid, sid, section, route in UNITS:
        stance = base[year][tid]['stances'][sid]
        primary = stance[section][rep_route(stance, section)]
        rows = stance[section][route]
        stats['units'] += 1
        for slot, rec in rows.items():
            stats['slots'] += 1
            editorial_keys.append(f'{year}/{tid}/{sid}/{section}/{route}/{slot}')
            changed = False
            # 1. Sync stale shared slots to the editorial primary route.
            if slot in primary and primary[slot]['en'] != rec['en']:
                rec['en'] = primary[slot]['en']
                rec['vi'] = primary[slot]['vi']
                rec['title'] = primary[slot]['title']
                stats['synced_shared'] += 1
                changed = True
            # 2. Authored overrides.
            ov = OVERRIDES.get((year, tid, sid, section, route, slot))
            if ov:
                for field, value in ov.items():
                    if rec.get(field) != value:
                        rec[field] = value
                        changed = True
                stats['overrides'] += 1
            # 3. Cue repair (verbatim, complete phrases).
            new_words = repair_cues(rec['en'], rec.get('words'))
            if new_words != rec.get('words'):
                rec['words'] = new_words
                stats['cue_repairs'] += 1
            # 4. Structure by function + real linker + cue.
            new_structure = structure_for(rec)
            if new_structure != rec.get('structure'):
                rec['structure'] = new_structure
                stats['structure_rewrites'] += 1
            # 5. Re-gist where en/vi changed.
            if changed:
                new_idea = gist(rec['vi'])
                if new_idea and new_idea != rec['vi'] and new_idea != rec.get('idea'):
                    rec['idea'] = new_idea
                    stats['idea_regists'] += 1
            assert rec['idea'] != rec['vi'], (year, tid, sid, section, route, slot)
            assert rec['words'] and all(w.lower() in rec['en'].lower() for w in rec['words']), \
                (year, tid, sid, section, route, slot, rec['words'], rec['en'])
    for year in ('2025', '2026'):
        (ROOT / f'{year}.json').write_text(
            json.dumps(base[year], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (ROOT / 'fix/alt-route-editorial-keys.json').write_text(
        json.dumps(sorted(editorial_keys), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    main()
