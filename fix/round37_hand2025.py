#!/usr/bin/env python3
"""Round 37 HAND-EDIT fixer — source 2025 only (2025.json), base de22bb0.

Owner order: rules ONLY scan candidates; every final string below was
hand-written per record (EN/VI/idea/words/structure). No text
generation: literal exact replacements (full-record rewrites keyed by
prompt + path filter + exact old EN; hand-written cue pairs applied
only where the new cue is a verbatim word-boundary substring of that
record's EN). Idempotent: second run reports zero changes.
No commit/push/overlay/JS.

Round31 readers (stance2025 A, alt+guided E, Tab3 D):
- E BLOCKING 2025: de52 cue completed to "mobile messaging allows
  everyday decisions and urgent information to be exchanged" (all
  route copies sharing EN/cue); de56 structure retains the deleted
  list item "agriculture" literally (all copies) + weak cues hand-
  completed. E minor sampled 2025 routes (#1-#12: de52/de58/de92/
  de56/de54/de36/de5/de10/de35/de113/de42/de37) weak/fragment cues
  hand-completed; de113 VI/idea subject restored to community
  programmes, structure "long" retained and short smoking-cessation
  un-slotted.
- A minors source: de9 largely_disagree body1 concession now marked
  "Admittedly, ... does offer" (attribution, not author stance);
  intro/conclusion drops restored — de98 science AND technology
  (intro2 + conclusion), de82 recycling AND waste avoidance
  (view_b intro2, integrated conclusion), de3 SKILLS and vocational
  training (largely intro2) + than-university comparator (completely
  intro2); weak Tab4 examples hand-strengthened with source detail —
  de104 largely_disagree body2 (same situational questions + set
  criteria, evidence of reliability, not many rounds), de38
  largely_agree body1 (junction gain does not make youngest teenagers
  safe elsewhere; age limit still needed), de57 agree body2 (the
  single organisation runs the regional programme).
- D chunk de9 completely_disagree conclusion "supplies" noun head:
  source EN UNCHANGED here — assembly overlay note for the overlay
  worker: chunk cut must keep "supplies" inside the subject NP
  ("the role of trade in supplementing food supplies"), not as a
  lone verb_phrase piece. No source edit.
- A BLOCKING de67/de63 position/label and de109 Tab1 are overlay-
  owned, not source; E 2026 routes and D JS/frame/cloze items are
  other slices.

Corpus scans (scratch ~/workspace/.r37h25/scan*.txt), hand-read:
- cue coordinated object + to-infinitive drop: narrow scan 20
  candidates (cue-verb/allow-object + and-NP-to-V / to-V). True:
  de52 x2 (blocking + allow students/employees), de36 misleading
  headline, de54 local businesses and artists, de43 local wildlife,
  de73 personal style, de94 far more families, de103 school
  leavers, de107 young workers, de9 require irrigation and
  subsidies, de10 detailed knowledge of methods and concepts.
  Rest complete patterns / purpose infinitives / separate VPs, false.
- structure list-item deletion, such-as lists: 18 candidates.
  True deletions (item neither literal nor slotted, list boundary
  lost): de56 agriculture, de10 law (x2 EN variants), de13
  education (x2 EN variants), de66 view_a alternative law — each
  retained literally in the frame. Rest item masked by a slot, false.
- cue transitive-verb ending: broad scan 317, object-suffix narrow
  21, hand-read. True: de2 changes which option / plan the next
  round, de56 governments can develop better policies, de60 to
  demonstrate what / force children to learn a foreign language,
  de63 damages their cognitive, physical, and social development,
  de83 create an immediate sale, de93 services that people use
  every day. Rest noun endings / object already in cue / complete
  collocations, false.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"

# (prompt, path_contains_or_None, exact old EN, {field: hand-written new})
EDITS = [
 # ===== E BLOCKING de56: structure retains agriculture list item;
 # weak cues hand-completed (all copies sharing EN)
 ("de56", None,
  "Scientific research across fields such as medicine, agriculture, environmental science and engineering can drive innovation, save lives and support economic growth.",
  {"words": ["fields such as medicine, agriculture, environmental science and engineering",
             "drive innovation, save lives and support economic growth"],
   "structure": "Scientific research across fields such as [nội dung], agriculture, environmental [nội dung] and engineering can drive [nội dung], save lives and support economic [nội dung]."}),
 # ===== A minor de9: body1 concession attribution (Admittedly)
 ("de9", "largely_disagree/body1",
  "Producing food domestically offers clear advantages, particularly in terms of national security and economic independence.",
  {"en": "Admittedly, producing food domestically does offer clear advantages, particularly in terms of national security and economic independence.",
   "vi": "Phải thừa nhận rằng sản xuất lương thực trong nước quả thực mang lại lợi thế rõ ràng, đặc biệt về an ninh quốc gia và độc lập kinh tế.",
   "idea": "Nhượng bộ: sản xuất lương thực trong nước có lợi thế về an ninh quốc gia và độc lập kinh tế",
   "words": ["national security and economic independence"],
   "structure": "Admittedly, producing [nội dung] domestically does offer clear advantages, particularly in terms of national [nội dung] and economic [nội dung]."}),
 # ===== A minor de98: science AND technology restored
 ("de98", "default/intro",
  "I argue that the arts reveal inner experience and shared meaning in ways that factual explanation alone cannot.",
  {"en": "I argue that the arts reveal inner experience and shared meaning in ways that science and technology, through factual explanation alone, cannot.",
   "vi": "Tôi cho rằng nghệ thuật hé lộ trải nghiệm nội tâm và ý nghĩa chung theo cách mà khoa học và công nghệ, chỉ bằng giải thích sự kiện, không thể làm được.",
   "idea": "Lập trường của bài: nghệ thuật hé lộ trải nghiệm nội tâm và ý nghĩa chung mà khoa học, công nghệ chỉ bằng giải thích sự kiện không làm được",
   "words": ["inner experience and shared meaning", "science and technology"],
   "structure": "I argue that the arts reveal [nội dung] experience and shared meaning in ways that science and technology, through factual [nội dung] alone, cannot."}),
 ("de98", "default/conclusion",
  "Science can explain many facts about the world, but the arts remain uniquely able to communicate subjective emotion, moral questions and cultural meaning.",
  {"en": "Science and technology can explain many facts about the world, but the arts remain uniquely able to communicate subjective emotion, moral questions and cultural meaning.",
   "vi": "Khoa học và công nghệ có thể giải thích nhiều sự thật về thế giới, nhưng nghệ thuật vẫn có khả năng độc đáo trong việc truyền đạt cảm xúc chủ quan, câu hỏi đạo đức và ý nghĩa văn hóa.",
   "idea": "Khép lập luận: khoa học, công nghệ giải thích sự thật; nghệ thuật truyền đạt cảm xúc chủ quan, câu hỏi đạo đức, ý nghĩa văn hóa",
   "words": ["Science and technology can explain many facts", "cultural meaning"],
   "structure": "Science and technology can explain many facts about the [nội dung], but the arts remain uniquely able to communicate subjective [nội dung], moral questions and cultural meaning."}),
 # ===== A minor de82: recycling AND waste avoidance restored
 ("de82", "view_b_stronger/intro",
  "While some argue that children should be taught recycling at school through organised lessons, I believe children should be taught this at home because they observe and practise waste habits daily with their families.",
  {"en": "While some argue that children should be taught recycling and waste avoidance at school through organised lessons, I believe children should be taught recycling and waste avoidance at home because they observe and practise waste habits daily with their families.",
   "vi": "Dù một số người cho rằng trẻ nên được dạy tái chế và tránh lãng phí ở trường qua bài học có hệ thống, tôi tin trẻ nên được dạy tái chế và tránh lãng phí ở nhà vì các em quan sát và thực hành thói quen xử lý rác hằng ngày cùng gia đình.",
   "idea": "Lập trường của bài: trẻ nên được dạy tái chế và tránh lãng phí ở nhà, nơi các em thực hành thói quen rác thải hằng ngày",
   "words": ["taught recycling and waste avoidance at home", "practise waste habits daily"],
   "structure": "While some argue that children should be taught recycling and waste avoidance at [nội dung] through organised lessons, I believe children should be taught recycling and waste avoidance at [nội dung] because they observe and practise waste habits daily with their families."}),
 ("de82", "integrated/conclusion",
  "Recycling habits can be reinforced when schools provide a common foundation and families continue the practice through everyday waste decisions.",
  {"en": "Recycling and waste-avoidance habits can be reinforced when schools provide a common foundation and families continue the practice through everyday waste decisions.",
   "vi": "Thói quen tái chế và tránh lãng phí có thể được củng cố khi trường học tạo nền tảng chung và gia đình tiếp tục thực hành qua những quyết định xử lý rác hằng ngày.",
   "idea": "Khép lập luận: thói quen tái chế, tránh lãng phí được củng cố khi trường tạo nền tảng chung, gia đình thực hành hằng ngày",
   "words": ["Recycling and waste-avoidance habits", "common foundation"],
   "structure": "Recycling and waste-avoidance habits can be reinforced when schools provide a common [nội dung] and families continue the practice through [nội dung] waste decisions."}),
 # ===== A minor de3: skills restored; comparator restored
 ("de3", "largely_agree/intro",
  "While I acknowledge that university education remains essential for certain advanced professions, I largely agree that governments should spend more on vocational training for practical work than on university education, because it directly addresses practical labour-market needs.",
  {"en": "While I acknowledge that university education remains essential for certain advanced professions, I largely agree that governments should spend more on skills and vocational training for practical work than on university education, because it directly addresses practical labour-market needs.",
   "vi": "Dù thừa nhận giáo dục đại học vẫn thiết yếu cho một số ngành nghề chuyên sâu, tôi phần lớn đồng ý rằng chính phủ nên chi nhiều hơn cho kỹ năng và đào tạo nghề phục vụ công việc thực tiễn so với giáo dục đại học, vì nó trực tiếp giải quyết nhu cầu thực tiễn của thị trường lao động.",
   "idea": "Lập trường của bài: phần lớn đồng ý chi nhiều hơn cho kỹ năng, đào tạo nghề thực tiễn so với đại học",
   "words": ["largely agree", "skills and vocational training for practical work"],
   "structure": "While I acknowledge that [nội dung] remains essential for certain advanced professions, I largely agree that governments should spend more on skills and vocational training for practical work than on [nội dung], because it directly addresses practical [nội dung] needs."}),
 ("de3", "completely_agree/intro",
  "I completely agree because investing more in vocational education can meet specific labour shortages and offer a shorter route into work for learners who do not need a lengthy academic degree.",
  {"en": "I completely agree that governments should spend more on skills and vocational training for practical work than on university education, because investing more in vocational education can meet specific labour shortages and offer a shorter route into work for learners who do not need a lengthy academic degree.",
   "vi": "Tôi hoàn toàn đồng ý rằng chính phủ nên chi nhiều hơn cho kỹ năng và đào tạo nghề phục vụ công việc thực tiễn so với giáo dục đại học, vì đầu tư thêm vào đào tạo nghề có thể đáp ứng nhu cầu lao động cụ thể và tạo con đường đi làm ngắn hơn cho những người không cần bằng đại học dài hạn.",
   "idea": "Lập trường của bài: hoàn toàn đồng ý chi nhiều hơn cho kỹ năng, đào tạo nghề so với đại học; đáp ứng thiếu lao động, đi làm ngắn hơn",
   "words": ["completely agree", "more on skills and vocational training for practical work than on university education"],
   "structure": "I completely agree that governments should spend more on skills and vocational training for practical [nội dung] than on university [nội dung], because investing more in vocational [nội dung] can meet specific [nội dung] shortages and offer a shorter [nội dung] into work for learners who do not need a [nội dung] academic [nội dung]."}),
 # ===== A minor weak Tab4 examples, source detail hand-strengthened
 ("de104", "largely_disagree/body2",
  "Many tech companies use multiple rounds of interviews to filter for both technical skills and cultural fit.",
  {"en": "For example, a technology company that asks every shortlisted candidate the same situational questions and scores each answer against set criteria can compare candidates' judgement consistently, rather than relying on one interviewer's first impression.",
   "vi": "Ví dụ, một công ty công nghệ đặt cùng câu hỏi tình huống cho mọi ứng viên vào vòng cuối và chấm từng câu trả lời theo tiêu chí định sẵn có thể so sánh khả năng phán đoán của ứng viên một cách nhất quán, thay vì dựa vào ấn tượng đầu tiên của một người phỏng vấn.",
   "idea": "Minh họa: cùng câu hỏi tình huống, chấm theo tiêu chí định sẵn giúp so sánh phán đoán nhất quán, không dựa ấn tượng đầu tiên",
   "words": ["asks every shortlisted candidate the same situational questions",
             "scores each answer against set criteria"],
   "structure": "For example, a technology [nội dung] that asks every shortlisted [nội dung] the same situational questions and scores each answer against set criteria can compare candidates' judgement consistently, rather than relying on one interviewer's first [nội dung]."}),
 ("de38", "largely_agree/body1",
  "For example, a town that redesigns a dangerous junction and enforces its speed limits consistently can reduce serious crashes at that junction without changing the legal driving age.",
  {"en": "For example, a town that redesigns a dangerous junction and enforces its speed limits consistently can reduce serious crashes at that junction, yet that gain does not make it safe for the youngest teenagers to drive independently on every other road; a higher age limit is still needed alongside such measures.",
   "vi": "Ví dụ, một thị trấn thiết kế lại ngã tư nguy hiểm và thực thi giới hạn tốc độ nhất quán có thể giảm tai nạn nghiêm trọng tại ngã tư đó, nhưng lợi ích ấy không khiến việc thiếu niên nhỏ tuổi nhất tự lái trên mọi con đường khác trở nên an toàn; giới hạn tuổi cao hơn vẫn cần thiết bên cạnh những biện pháp như vậy.",
   "idea": "Minh họa có giới hạn: sửa ngã tư giảm tai nạn tại đó nhưng không thay thế nâng tuổi lái xe",
   "words": ["redesigns a dangerous junction", "a higher age limit is still needed"],
   "structure": "For example, a [nội dung] that redesigns a dangerous junction and enforces its speed limits consistently can reduce serious crashes at that [nội dung], yet that gain does not make it safe for the youngest teenagers to drive independently on every other road; a higher age limit is still needed alongside such measures."}),
 ("de57", "agree/body2",
  "For instance, a regional programme could train forestry staff to interpret satellite images showing newly cleared land near a protected area.",
  {"en": "For instance, that single organisation could run a regional programme that trains forestry staff in several countries to interpret satellite images showing newly cleared land near a protected area, expertise no one poorer country could fund alone.",
   "vi": "Chẳng hạn, chính tổ chức duy nhất đó có thể vận hành một chương trình khu vực đào tạo nhân viên lâm nghiệp ở nhiều nước đọc ảnh vệ tinh cho thấy diện tích đất mới bị phát quang gần khu bảo tồn, chuyên môn mà không một nước nghèo nào tự tài trợ nổi.",
   "idea": "Minh họa: tổ chức quốc tế duy nhất vận hành chương trình khu vực đào tạo đọc ảnh vệ tinh cho nhiều nước",
   "words": ["that single organisation could run a regional programme",
             "newly cleared land near a protected area"],
   "structure": "For instance, that single organisation could run a regional [nội dung] that trains forestry staff in several countries to interpret satellite images showing newly cleared land near a protected [nội dung], expertise no one poorer country could fund alone."}),
 # ===== E minor de113: VI/idea subject, structure long + un-slot
 ("de113", "completely_agree/body2/g7_n18_113_habit2/b2s1",
  "Community programmes promoting a healthy lifestyle can improve health by helping more people adopt sustainable routines before illness develops.",
  {"vi": "Chương trình cộng đồng khuyến khích lối sống lành mạnh có thể cải thiện sức khỏe bằng cách giúp nhiều người áp dụng thói quen bền vững trước khi bệnh tật phát sinh.",
   "idea": "Luận điểm chính: chương trình cộng đồng khuyến khích lối sống lành mạnh giúp nhiều người áp dụng thói quen bền vững trước khi bệnh phát sinh",
   "words": ["Community programmes promoting a healthy lifestyle",
             "adopt sustainable routines before illness develops"]}),
 ("de113", "completely_agree/body2/g7_n18_113_habit2",
  "Accessible healthy-lifestyle advice can reach people long before a medical appointment becomes urgent.",
  {"words": ["reach people long before a medical appointment becomes urgent"],
   "structure": "Accessible [nội dung] can reach [nội dung] long before a medical appointment becomes urgent."}),
 ("de113", "completely_agree/body2/g7_n18_113_habit2",
  "A workplace partnership could provide short smoking-cessation sessions and refer willing staff to suitable support services.",
  {"structure": "A [nội dung] could provide short smoking-cessation sessions and refer willing [nội dung] to suitable support services."}),
 # ===== Scan structure such-as deletions retained literally
 ("de10", None,
  "Careers such as medicine, law, and engineering require years of focused study and rigorous training to achieve professional competence.",
  {"structure": "Careers such as [nội dung], law, and engineering require years of focused study and rigorous training to achieve professional [nội dung]."}),
 ("de10", None,
  "Careers such as medicine, law, and engineering require years of focused study and rigorous training to achieve professional competence, yet a degree contains only a fixed number of terms and advising appointments cannot simply be expanded.",
  {"structure": "Careers such as [nội dung], law, and engineering require years of focused study and rigorous training to achieve professional [nội dung], yet a [nội dung] contains only a fixed [nội dung] of terms and advising appointments cannot simply be expanded."}),
 ("de13", None,
  "A capped art budget can run alongside protected funding for essential services such as healthcare, education, and transport infrastructure.",
  {"structure": "A capped [nội dung] budget can run alongside protected funding for essential services such as [nội dung], education, and transport [nội dung]."}),
 ("de13", None,
  "Limited public funds must first be allocated to essential services such as healthcare, education, and transport infrastructure.",
  {"structure": "Limited public funds must first be allocated to essential services such as [nội dung], education, and transport [nội dung]."}),
 ("de66", None,
  "Degrees remain mandatory for prestigious professions such as medicine, law, engineering, and academia.",
  {"structure": "Degrees remain mandatory for prestigious professions such as [nội dung], law, engineering, and [nội dung]."}),
 # cue-pair copies with different EN, hand-completed per record
 ("de92", "default/intro",
  "Although online shopping gives consumers greater convenience and choice, I regard online shopping becoming increasingly popular while many local shops close as a largely negative development because it weakens local economies and community life.",
  {"words": ["online shopping gives consumers greater convenience and choice",
             "many local shops close", "largely negative development"]}),
 ("de42", "integrated/intro",
  "Artistic skill can be developed by anyone through instruction and practice, although natural aptitude still affects how quickly and how far individuals progress; artistic ability is therefore neither wholly innate nor equally distributed.",
  {"words": ["developed by anyone through instruction and practice",
             "natural aptitude still affects how quickly and how far individuals progress"]}),
 ("de42", "integrated/conclusion",
  "Artistic ability is best understood as a combination of learnable skill and unequal natural aptitude, since practice can develop talent without making everyone equally capable.",
  {"words": ["combination of learnable skill and unequal natural aptitude",
             "practice can develop talent without making everyone equally capable"]}),
 ("de37", "agree/body1",
  "Young people who commit serious crimes should be punished in the same way as adults who commit serious crimes.",
  {"words": ["Young people who commit serious crimes",
             "punished in the same way as adults"]}),
]

# Hand-written cue completions: (prompt, old cue, new cue). Applied
# only where new cue is verbatim in that record's EN.
CUE_PAIRS = [
 # E BLOCKING de52 + minor weak cues, sampled route #1
 ("de52", "mobile messaging allows everyday decisions",
  "mobile messaging allows everyday decisions and urgent information to be exchanged"),
 ("de52", "Urgent news", "respond while it still matters"),
 ("de52", "working in another city",
  "coordinate childcare with relatives through a short video call"),
 # E minor sampled routes #2-#12 weak/fragment cues hand-completed
 ("de58", "immediate emotional effect", "value lies in enabling timely decisions"),
 ("de92", "online shopping", "growth of online shopping has brought clear benefits"),
 ("de92", "compare products", "compare products from many sellers"),
 ("de92", "uncommon musical instrument",
  "replacement part for an uncommon musical instrument"),
 ("de92", "purchase possible", "makes the purchase possible"),
 ("de56", "trials and diagnostic studies", "Clinical trials and diagnostic studies"),
 ("de54", "local businesses and artists",
  "allow local businesses and artists to reach customers"),
 ("de54", "small ceramics studio", "collaborate with an overseas gallery"),
 ("de54", "traditional craftsmanship",
  "makes traditional craftsmanship more attractive to younger workers"),
 ("de36", "misleading headline", "allow a misleading headline to be copied widely"),
 ("de36", "current evidence", "old photograph circulated as current evidence"),
 ("de36", "first inaccurate impression",
  "decisions influenced by the first inaccurate impression"),
 ("de5", "Reliable household equipment",
  "make routine cleaning and food storage easier to manage safely"),
 ("de5", "daily pressure", "reduces daily pressure and makes planning meals"),
 ("de10", "broader study", "encourage broader study in addition to a main field"),
 ("de10", "Job roles", "move into occupations that did not exist"),
 ("de10", "change quickly", "Job roles and technologies change quickly"),
 ("de10", "basic programming course", "discover an interest in analysing medical data"),
 ("de10", "additional exposure", "creates an informed route into further training"),
 ("de35", "distinguish independently checked performance from claims",
  "distinguish independently checked performance from claims made solely by an operator itself"),
 ("de35", "waste management",
  "independent assessments of water treatment and waste management"),
 ("de113", "lifestyle-related diseases",
  "reduce the risk of developing some lifestyle-related diseases"),
 ("de113", "maintain their routines",
  "change behaviour while they still feel well enough to maintain their routines"),
 ("de42", "second view", "artistic ability is an innate talent"),
 ("de42", "natural aptitude",
  "point to unusually rapid progress as evidence of individual differences"),
 ("de42", "motor coordination", "control a bow, brush or chisel steadily"),
 ("de42", "produce a clean line", "produce a clean line or note"),
 ("de42", "physical head start",
  "spend lesson time on expression rather than basic control"),
 ("de42", "basic control",
  "does not make sustained training or access to opportunities irrelevant"),
 ("de42", "equal outcomes", "instruction does not produce equal outcomes"),
 ("de42", "exceptional achievement",
  "ability to create art, which teaching and practice can develop"),
 ("de37", "the same punishment",
  "applying the same punishment to young people who commit serious crimes"),
 ("de37", "serious crimes", "as to adults who commit them"),
 ("de37", "continuing danger", "prevent further attacks"),
 ("de37", "the same penalty", "impose the same penalty as for an adult"),
 ("de37", "structured education and treatment",
  "provided within that penalty rather than instead of it"),
 ("de37", "every serious offence",
  "treats every serious offence by a young person consistently"),
 ("de37", "also protecting potential victims",
  "protecting potential victims where a danger continues"),
 # Scan1 coordinated object / allow-object + to-infinitive true finds
 ("de52", "allow students to keep learning",
  "allow students to keep learning and employees to continue working from home"),
 ("de43", "local wildlife", "allow local wildlife to survive near the city"),
 ("de73", "personal style", "allows personal style to develop alongside shared trends"),
 ("de94", "far more families", "allow far more families to access organised activities"),
 ("de103", "school leavers", "allows school leavers to make decisions"),
 ("de107", "young workers",
  "force many young workers to live in cramped or distant accommodation"),
 ("de9", "require expensive irrigation",
  "require expensive irrigation and subsidies merely to maintain output"),
 ("de10", "detailed knowledge of methods",
  "detailed knowledge of methods and concepts"),
 # Scan3 transitive-verb-ending true finds
 ("de2", "new constraint changes", "changes which option is most useful"),
 ("de2", "public services and plan", "plan the next round differently"),
 ("de56", "funding social sciences, governments can develop",
  "governments can develop better policies for education, welfare, and public health"),
 ("de60", "to demonstrate", "demonstrate what they can communicate"),
 ("de60", "force children to learn", "force children to learn a foreign language"),
 ("de63", "excessive viewing damages",
  "damages their cognitive, physical, and social development"),
 ("de83", "a memorable emotional reaction does not necessarily create",
  "does not necessarily create an immediate sale or change the basket"),
 ("de93", "people use", "services that people use every day"),
]

def records(data, pid):
    out = []
    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out

def verbatim(en, cue):
    return re.search(r"(?<![A-Za-z])" + re.escape(cue) + r"(?![A-Za-z])",
                     en, re.I) is not None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    data = json.loads(SRC.read_text(encoding="utf-8"))
    changes = []
    unmatched = []
    for pid, path_contains, old_en, fields in EDITS:
        matched = already = 0
        for path, r in records(data, pid):
            if path_contains and path_contains not in path:
                continue
            is_old = r["en"] == old_en
            is_new = "en" in fields and r["en"] == fields["en"]
            if is_old or is_new:
                if is_old and not all(r.get(f) == v for f, v in fields.items()):
                    matched += 1
                else:
                    already += 1
                for f, new in fields.items():
                    if r.get(f) != new:
                        changes.append((path, f))
                        r[f] = new
        print(f"{pid} edit matched={matched} already={already} :: {old_en[:70]}")
        if not matched and not already:
            unmatched.append(f"{pid} [{path_contains}]: {old_en}")
    for pid, old_cue, new_cue in CUE_PAIRS:
        n = skipped = 0
        for path, r in records(data, pid):
            if old_cue in r["words"]:
                if verbatim(r["en"], new_cue):
                    r["words"] = [new_cue if w == old_cue else w
                                  for w in r["words"]]
                    changes.append((path, "words"))
                    n += 1
                else:
                    skipped += 1
        print(f"{pid} cue x{n} skipped={skipped} :: {old_cue!r} -> {new_cue!r}")
        if skipped:
            unmatched.append(f"{pid} cue skipped={skipped}: {old_cue!r} -> {new_cue!r}")
        if not n and not skipped:
            # already applied on a previous run (old cue gone)
            print(f"{pid} cue already-applied :: {old_cue!r}")
    touched = {c[0] for c in changes}
    errors = []
    for pid in data:
        for path, r in records(data, pid):
            if path not in touched:
                continue
            for cue in r["words"]:
                if not verbatim(r["en"], cue):
                    errors.append(f"{path} cue not verbatim: {cue!r}")
            if r["idea"].strip() == r["vi"].strip():
                errors.append(f"{path} idea == vi")
            if r["structure"].strip() == r["en"].strip():
                errors.append(f"{path} structure == en")
    print(f"changes={len(changes)} touched_records={len(touched)} "
          f"errors={len(errors)} unmatched={len(unmatched)}")
    for e in errors + unmatched:
        print("ERR", e, file=sys.stderr)
    if errors or unmatched:
        return 1
    if args.dry_run:
        print("dry-run: no write")
    elif changes:
        SRC.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        print(f"wrote {SRC}")
    else:
        print("no changes (idempotent no-op)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
