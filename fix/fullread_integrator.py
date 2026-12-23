#!/usr/bin/env python3
"""HT-06 fullread integrator hand edits (after A source + B overlay).

Owner authorisations (verbatim, relayed by parent): 21/12 "Xác nhận,
cứ xử lý repo Language Lab tiếp đi"; 08:49 23/12 stop rule hand-read
100% Tab3+alt; 10:35 23/12 "Tao xác nhận" apply fullread fixes
despite execution-risk warning, no merge/deploy.

- 2025-01:B13 (B ALT_ONLY blocking): alt cue severed relative clause
  -> complete constituent, exact record.
- 2025-05:M07 (B ALT_ONLY minor): proportionate_assessment title
  Cân trọng lượng -> Hệ quả (+ idea prefix), exact record.
- Frame override mirror: B's 23 [nội dung: ...] formula_label edits
  mirrored to source structure of the EN-identical source record so
  a future sync cannot revert them. Exact bracket index + old label.
Idempotent. Usage: fullread_integrator.py [--check]
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import fullread_overlay_specs as specs
import fullread_source as A

ROOT = Path(__file__).parent.parent
check = '--check' in sys.argv
srcs = {y: json.load(open(ROOT / f'{y}.json', encoding='utf-8'))
        for y in (2025, 2026)}
acad = json.load(open(ROOT / 'academic-v2.json', encoding='utf-8'))
prompts = {(p['year'], p['id']): p for p in acad['prompts']}
changes = []

# B13 alt cue
for loc, r in A.iter_records(srcs[2025], 2025):
    if loc[5] == 'b1g7_n23_de8_completely_disagree_body1_distinct_s3':
        assert r['en'].startswith('Active play also reduces the amount')
        old, new = 'amount of time children', \
            'the amount of time children spend sitting still'
        if old in r['words']:
            r['words'][r['words'].index(old)] = new
            changes.append(f'B13 cue {loc}')
        assert new in r['words'] and new in r['en']
# M07 title
for loc, r in A.iter_records(srcs[2025], 2025):
    if loc[1] == 'de39' and loc[4] == 'proportionate_assessment_2025' and loc[5].startswith('b2b2_'):
        if r['title'] == 'Cân trọng lượng':
            r['title'] = 'Hệ quả'
            r['idea'] = r['idea'].replace('Cân trọng lượng:', 'Hệ quả:', 1)
            changes.append(f'M07 title {loc}')
        assert r['title'] == 'Hệ quả', (loc, r['title'])
# Frame mirror 23
mirrored = 0
for fid, key, field, old, new in specs.FIELD_EDITS:
    if not field.startswith('formula_label'):
        continue
    idx = int(field.split(':')[1])
    year, de, stance, slot = key
    s = [x for x in prompts[(year, de)]['stances'][stance]['slots']
         if x['slot'] == slot][0]
    assert f'[{new}]' in s['structure'], (fid, key, 'overlay override gone')
    hits = [(loc, r) for loc, r in A.iter_records(srcs[year], year)
            if loc[1] == de and loc[2] == stance and loc[5] == slot
            and r['en'] == s['en']]
    assert hits, (fid, key, 'no EN-identical source record')
    for loc, r in hits:
        labs = list(re.finditer(r'\[([^\]]+)\]', r['structure']))
        assert idx < len(labs), (fid, loc)
        cur = labs[idx].group(1)
        if cur == new:
            mirrored += 1
            continue
        assert cur == old, (fid, loc, cur, old)
        a, b = labs[idx].span(1)
        r['structure'] = r['structure'][:a] + new + r['structure'][b:]
        mirrored += 1
        changes.append(f'frame-mirror {fid} {loc}')

# B field edits (words/idea/title) mirror to EN-identical source
for fid, key, field, old, new in specs.FIELD_EDITS:
    if field.startswith(('formula_label', 'cloze')):
        continue
    year, de, stance, slot = key
    s = [x for x in prompts[(year, de)]['stances'][stance]['slots']
         if x['slot'] == slot][0]
    hits = [(loc, r) for loc, r in A.iter_records(srcs[year], year)
            if loc[1] == de and loc[2] == stance and loc[5] == slot
            and r['en'] == s['en'] and loc[4] in ('primary', '-')]
    if not hits and stance.startswith('guided'):
        continue  # handwriting-guided record: overlay-owned
    assert hits, (fid, key, 'no EN-identical primary source')
    for loc, r in hits:
        if field.startswith('words:'):
            if new in r['words']:
                continue
            assert old in r['words'], (fid, loc, r['words'])
            r['words'][r['words'].index(old)] = new
        else:
            if r[field] == new:
                continue
            assert r[field] == old, (fid, loc, r[field])
            r[field] = new
        changes.append(f'field-mirror {fid} {loc} {field}')


# A mirror collision: alt employment rewrite overwrote overlay
# school-route slot sharing old EN. Restore school EN/formula/chunk.
_p = prompts[(2025, 'de70')]['stances']['completely_agree']
_slot = [x for x in _p['slots'] if x['slot'] == 'b2s2'][0]
assert _slot['route'] == 'g7_n11_school'
_src = srcs[2025]['de70']['stances']['completely_agree']['body2']['g7_n11_school']['b2s2']
_t = [x for x in _p['tab3_sentence_structure'] if x['slot'] == 'b2s2'][0]
if _slot['en'] != _src['en']:
    _slot['en'] = _src['en']; _t['example_en'] = _src['en']
    _t['formula'] = _src['structure']
    for _c in _t['assembly']['chunks']:
        if _c['text'] == 'sleep routines or reliable transport to a job.':
            _c['text'] = 'school attendance, sleep routines or reliable transport to a job.'
    changes.append('de70 school-route restore')
    # write overlay back below via flag
    globals()['_overlay_dirty'] = True
# Guided title mirror (B 2026-01:M06)
_hw = json.load(open(ROOT / 'handwriting.json', encoding='utf-8'))
_rec = _hw['negative']['b1_six_a_detail']
if _rec['title'] == 'Cụ thể hóa':
    _rec['title'] = 'Minh họa'
    _rec['idea'] = _rec['idea'].replace('Cụ thể hóa:', 'Minh họa:', 1)
    changes.append('guided title mirror')
    globals()['_hw_dirty'] = True

# C F08 hand-mask: de78 agree conclusion literal "small" -> slot
_f08_old = 'gained is often small for the'
_f08_new = 'gained is often [tính từ bổ ngữ] for the'
_p78 = prompts[(2026, 'de78')]['stances']['agree']
_s78 = [x for x in _p78['slots'] if x['slot'] == 'conclusion'][0]
_t78 = [x for x in _p78['tab3_sentence_structure']
        if x['slot'] == 'conclusion'][0]
if _f08_old in _s78['structure']:
    _s78['structure'] = _s78['structure'].replace(_f08_old, _f08_new)
    _t78['formula'] = _t78['formula'].replace(_f08_old, _f08_new)
    changes.append('F08 small hand-mask overlay')
    globals()['_overlay_dirty'] = True
assert _f08_new in _s78['structure'] and _f08_new in _t78['formula']
_src78 = srcs[2026]['de78']['stances']['agree']['conclusion']['conclusion']
if _f08_old in _src78['structure']:
    _src78['structure'] = _src78['structure'].replace(_f08_old, _f08_new)
    changes.append('F08 small hand-mask source')
assert _f08_new in _src78['structure']

# Round38 severed rechunks (exact records, hand-edited):
# complement merging object + coordinated VP split; has +
# disadvantaged citizens merged as main clause (has = possess,
# disadvantaged = adjective); and-VP merged into complement.
_SEVERED38 = {
    (2025, 'de64', 'view_a_stronger', 'b2s2'): [
        ('c1', 'subject_np', 'Every country'),
        ('c2', 'main_clause',
         'has disadvantaged citizens, including the homeless, '
         'the poor, and the vulnerable,'),
        ('c3', 'relative_clause', 'whose needs may be overlooked.')],
    (2026, 'de142', 'view_a_stronger', 'b2s2'): [
        ('c1', 'subject_np', 'Every country'),
        ('c2', 'main_clause',
         'has disadvantaged citizens, including the homeless, '
         'the poor and the vulnerable,'),
        ('c3', 'relative_clause', 'whose needs may be overlooked'),
        ('c4', 'condition_clause',
         'if charitable funds are sent abroad'),
        ('c5', 'concession_clause',
         'while local services remain underfunded.')],
    (2026, 'de31', 'integrated', 'b2s2'): [
        ('c1', 'prepositional_phrase', 'In such units'),
        ('c2', 'subject_np', 'every member'),
        ('c3', 'verb_phrase', 'may have to carry'),
        ('c4', 'complement', 'heavy equipment'),
        ('c5', 'verb_phrase', 'or rescue colleagues without warning,'),
        ('c6', 'main_clause',
         'and a test passed in training cannot guarantee that '
         'capacity under combat conditions.')],
    (2026, 'de93', 'disadvantages_outweigh', 'intro2'): [
        ('c1', 'subject_np', 'Keeping personal information digitally'),
        ('c2', 'verb_phrase', 'can improve'),
        ('c3', 'complement', 'continuity'),
        ('c4', 'verb_phrase', 'and help resolve errors,'),
        ('c5', 'main_clause',
         'but I believe the disadvantages outweigh those gains,'),
        ('c6', 'subordinate_clause',
         'because large-scale retention creates copied records and '
         'decisions a person cannot challenge, producing lasting '
         'privacy and security risks that individuals cannot '
         'control.')],
    (2026, 'de124', 'default', 'intro2'): None,  # part 2 below
    (2025, 'de64', 'integrated', 'b1s2'): [
        ('c1', 'subject_np', 'Every country'),
        ('c2', 'main_clause',
         'has disadvantaged citizens, including the homeless, '
         'the poor, and the vulnerable,'),
        ('c3', 'relative_clause', 'whose needs may be overlooked.')],
    (2025, 'de64', 'view_b_stronger', 'b1s2'): [
        ('c1', 'subject_np', 'Every country'),
        ('c2', 'main_clause',
         'has disadvantaged citizens, including the homeless, '
         'the poor, and the vulnerable,'),
        ('c3', 'relative_clause', 'whose needs may be overlooked.')],
    (2026, 'de87', 'largely_disagree', 'b1s2'): [
        ('c1', 'subject_np',
         'Publishing identities, methods or unverified accusations '
         'before legal processes are complete'),
        ('c2', 'verb_phrase', 'can create'),
        ('c3', 'complement',
         'irreversible reputational damage and interfere with '
         'investigations.')],
    (2026, 'de87', 'largely_agree', 'b2s2'): [
        ('c1', 'subject_np',
         'Publishing identities, methods or unverified accusations '
         'before legal processes are complete'),
        ('c2', 'verb_phrase', 'can create'),
        ('c3', 'complement',
         'irreversible reputational damage and interfere with '
         'investigations.')],
}
for (_y, _de, _sid, _slot), _chunks in _SEVERED38.items():
    _st = prompts[(_y, _de)]['stances'][_sid]
    _t = [x for x in _st['tab3_sentence_structure']
          if x['slot'] == _slot][0]
    if _chunks is None:
        _part = _t['assembly'][1]
        _chunks = [
            ('c1', 'adverbial', 'To make cycling practical again,'),
            ('c2', 'subject_np', 'cities'),
            ('c3', 'verb_phrase', 'need'),
            ('c4', 'complement',
             'a connected network with safe crossings'),
            ('c5', 'complement',
             'and secure parking at workplaces and stations.')]
    else:
        _part = _t['assembly']
    _new = [{'id': i, 'role': r, 'text': tx}
            for i, r, tx in _chunks]
    if _part['chunks'] != _new:
        _old_movable = _part.get('movable') or []
        _part['chunks'] = _new
        _ids = [c['id'] for c in _new]
        _part['precedence'] = [[_ids[i], _ids[i + 1]]
                                for i in range(len(_ids) - 1)
                                if _new[i]['role'] != 'linker'
                                and _new[i + 1]['role']
                                not in ('concession_clause',
                                        'subordinate_clause',
                                        'condition_clause')]
        # Keep movable groups whose ids still exist with the
        # same chunk text (de31/de124 c1, de142 while c6->c5).
        _kept = []
        for _g in _old_movable:
            _texts = []
            _ok = True
            for _id in _g['ids']:
                _match = [c for c in _new if c['id'] == _id]
                if not _match:
                    _ok = False
                    break
                _texts.append(_match[0]['text'])
            if _ok and _g['ids'] == ['c1']:
                _kept.append(_g)
        if (_y, _de) == (2026, 'de142'):
            _kept = [{'ids': ['c5'], 'variants': {'c5': {
                'initial': 'While local services remain underfunded,',
                'final': ', while local services remain '
                         'underfunded'}}}]
        _part['movable'] = _kept
        changes.append(f'severed38 rechunk {_y}/{_de}/{_sid}/{_slot}')
        globals()['_overlay_dirty'] = True

# Frame-override audit stored-wrong labels (61 records hand-read;
# derivation classes in language-lab.js fullreadRelabel). Exact
# record + bracket index + old label; mirror to source.
_PP = 'nội dung'  # stored generic; normalized PP-head was wrong
_OBJ = 'nội dung'  # stored generic; normalized object-head was wrong
_SUBJ = 'nội dung'  # stored generic; normalized subject-head was wrong
_NMOD = 'danh từ bổ nghĩa'
_AMOD = 'tính từ bổ nghĩa'
_LABEL_FIXES = [
    (2025, 'de12', 'largely_agree', 'b2s5', 0, _PP, _NMOD),
    (2025, 'de12', 'largely_disagree', 'b1s5', 0, _PP, _NMOD),
    (2025, 'de22', 'view_a_stronger', 'b2s5', 2, _PP, 'danh từ đầu cụm tân ngữ'),
    (2025, 'de94', 'largely_agree', 'b2s4', 3, _OBJ, _AMOD),
    (2025, 'de94', 'largely_disagree', 'b1s4', 3, _OBJ, _AMOD),
    (2025, 'de106', 'default', 'b2s1', 2, _PP, _AMOD),
    (2026, 'de17', 'largely_agree',
     'b1partialfix_de17_largely_agree_body1_primary_ill1',
     3, _OBJ, 'tính từ bổ ngữ'),
    (2026, 'de52', 'default', 'b2s1', 3, _OBJ, _NMOD),
    (2026, 'de90', 'largely_disagree', 'conclusion', 2, _OBJ, _NMOD),
    (2026, 'de131', 'largely_agree', 'b2s2', 3, _OBJ, _AMOD),
    (2026, 'de131', 'largely_disagree', 'intro2', 1, _OBJ, _AMOD),
    (2026, 'de131', 'largely_disagree', 'b1_six_p_branch',
     3, _OBJ, _AMOD),
    (2026, 'de131', 'completely_agree', 'b1_six_p_branch',
     3, _OBJ, _AMOD),
    (2026, 'de81', 'integrated', 'b1_six_p_result',
     1, _SUBJ, 'trạng ngữ'),
    (2026, 'de81', 'view_a_stronger', 'b2_six_p_result',
     1, _SUBJ, 'trạng ngữ'),
    (2026, 'de81', 'view_b_stronger', 'b1_six_p_result',
     1, _SUBJ, 'trạng ngữ'),
    (2025, 'de70', 'largely_agree', 'intro2', 1, _SUBJ, _NMOD),
    (2026, 'de74', 'largely_agree', 'intro2', 4, 'nội dung', 'danh từ đầu cụm chủ ngữ'),
    (2026, 'de105', 'default', 'b2_six_p_result', 3, 'nội dung', 'danh từ đầu cụm chủ ngữ'),
    (2026, 'de100', 'largely_disagree', 'intro2',
     3, _SUBJ, 'cụm danh từ chủ ngữ'),
]
def _relabel_bracket(text, idx, old, new, ctx):
    labs = list(re.finditer(r'\[([^\]]+)\]', text))
    assert idx < len(labs), (ctx, idx, text)
    cur = labs[idx].group(1)
    if cur == new:
        return text, False
    assert cur == old, (ctx, idx, cur, old)
    a, b = labs[idx].span(1)
    return text[:a] + new + text[b:], True
for _y, _de, _sid, _slot, _idx, _old, _new in _LABEL_FIXES:
    _st = prompts[(_y, _de)]['stances'][_sid]
    _s = [x for x in _st['slots'] if x['slot'] == _slot][0]
    _t = [x for x in _st['tab3_sentence_structure']
          if x['slot'] == _slot][0]
    _s['structure'], _c1 = _relabel_bracket(
        _s['structure'], _idx, _old, _new, (_y, _de, _sid, _slot))
    _t['formula'], _c2 = _relabel_bracket(
        _t['formula'], _idx, _old, _new, (_y, _de, _sid, _slot))
    if _c1 or _c2:
        changes.append(f'label-fix {_y}/{_de}/{_sid}/{_slot}[{_idx}]')
        globals()['_overlay_dirty'] = True
    for _loc, _r in A.iter_records(srcs[_y], _y):
        if (_loc[1] == _de and _loc[2] == _sid
                and _loc[5] == _slot and _r['en'] == _s['en']):
            _r['structure'], _c3 = _relabel_bracket(
                _r['structure'], _idx, _old, _new, _loc)
            if _c3:
                changes.append(f'label-fix-src {_loc}[{_idx}]')

assert mirrored >= 23, mirrored
print(f'changes={len(changes)} frame_mirrored_records={mirrored}')
for c in changes:
    print(' ', c)
if check:
    print('CHECK OK (no writes)')
else:
    for y in (2025, 2026):
        (ROOT / f'{y}.json').write_text(
            json.dumps(srcs[y], ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8')
    if globals().get('_overlay_dirty'):
        (ROOT / 'academic-v2.json').write_text(
            json.dumps(acad, ensure_ascii=False, indent=1) + '\n',
            encoding='utf-8')
    if globals().get('_hw_dirty'):
        (ROOT / 'handwriting.json').write_text(
            json.dumps(_hw, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8')
    print('APPLIED')
