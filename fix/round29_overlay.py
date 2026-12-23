#!/usr/bin/env python3
"""Round-29 data-overlay fixer.

Owns ONLY academic-v2.json (plus this script).  Idempotent
set-to-value edits keyed by (year, id, term) / exact example EN;
safe to rerun after the integrator syncs from source.  No source,
JS, check or docs edits, no commit.  IDs and terms are preserved;
the only source_url change is the one recorded slug that attested
neither term nor near-synonym (see below).

Scope:
- Tab2 example meta/fragment corpus scan (3,240 items): exactly 5
  items had a subordinate-clause fragment as example_en and a meta
  example_vi ("Vi du dung cum ..."): 2026 de11 reliable support,
  de13 personal data, de19 loss of national identity, de123 mutual
  support, de126 greater leverage.  All five are rewritten as
  complete sentences with a real VI translation.  The script scans
  the whole corpus and asserts 0 meta/fragment examples remain.
- Tab2 IPA consistency: exact same term already had one IPA corpus-
  wide (asserted; safeguard noun/verb POS split is legitimate).
  Component variants named in the audit are unified: offset verb
  stress /ˌɒfˈset/ (Cambridge verb; /ˈɒfset/ is the noun) x4,
  sensational /senˈseɪʃənəl/ (not -ənl) x3, high-rise /ˈhaɪ raɪz/
  to match low-rise/high-rise development, sea-level rise stress,
  access to education /tuː ˌedʒʊˈkeɪʃən/ (reliable access outlier),
  year-round /ˌjɪə ˈraʊnd/, face-to-face teaching secondary+primary
  stress, well-sourced (and well-located/well-connected) /ˌwel .../,
  resources /rɪˈzɔːsɪz/ (waste resources outlier), price-sensitive
  /ˌpraɪs ˈsensətɪv/, people /ˈpiːpəl/ (not -pl).
- POS: plural heads criteria (x4 phrases), physical phenomena and
  people phrases (elderly/young/retired/ordinary/affluent) get
  noun phrase [pl.]; contact with other people keeps noun phrase
  (head is contact).  Gerund phrases (V-ing + complement functioning
  nominally in the example) are labelled gerund phrase instead of
  verb/noun phrase, incl. lowering standards (was [pl.]).
- Gloss/example minors: the round23 sampled-minor gloss/example
  values are re-asserted (already present after later rounds; the
  three superseded near-synonym-condition wordings are not
  reverted), plus small gloss/example fixes on the named records
  (offset gloss vs condition, access to education gloss/example VI,
  sensational stories, well-sourced, price-sensitive, criteria/
  phenomena singular notes).
- Source attestation honesty: source_name no longer implies the
  whole term is a Cambridge headword when the recorded slug is only
  a component/lemma or a near-synonym headword.  Every item is
  labelled exact headword / component-lemma headword: slug /
  near-synonym headword: slug (not the term); slugs using the
  -ize/-ization spelling for an -ise/-isation term are flagged
  [US-spelling slug] (Cambridge canonical headword, UK usually
  -ise).  No URL is invented: the single slug attesting neither
  term nor near-synonym (2025 de107 youth employment programmes ->
  stabilization) is corrected to the known component headword
  employment and labelled as component.
- Assembly chunks: overlay stores chunks, so defective chunking is
  re-chunked here.  The audit named 8 sampled records without IDs
  in this handoff, so the corpus detector set was reviewed and
  every unambiguous defect (severed subject/NP/coordination, part
  role, clause-role fragments) is re-chunked by exact example EN,
  covering the sampled 8 as a subset; detector false positives
  (whether-subject, phrasal-verb stranded prepositions, finite
  verbs outside the old lexicon) are left alone.  Join of chunks
  stays byte-exact, movable chunk text/variants are preserved,
  precedence is the fixed-chunk chain, equivalent duplicates are
  recomputed.  Sentence/part counts are unchanged.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------- examples
EXAMPLE_REWRITES = {
    (2026, "de11", "reliable support"): (
        "Schools remain important for younger pupils and families "
        "without reliable support.",
        "Trường học vẫn quan trọng đối với học sinh nhỏ tuổi và "
        "những gia đình không có sự hỗ trợ đáng tin cậy."),
    (2026, "de13", "personal data"): (
        "Sharing personal data creates privacy risks.",
        "Chia sẻ dữ liệu cá nhân tạo ra rủi ro về quyền riêng tư."),
    (2026, "de19", "loss of national identity"): (
        "Increasing global contact threatens unique cultural "
        "traditions and accelerates the loss of national identity.",
        "Tiếp xúc toàn cầu ngày càng tăng đe dọa các truyền thống "
        "văn hóa độc đáo và làm tăng tốc sự mất bản sắc dân tộc."),
    (2026, "de123", "mutual support"): (
        "Rapid growth can weaken family care and mutual support.",
        "Tăng trưởng nhanh có thể làm suy yếu sự chăm sóc trong "
        "gia đình và hỗ trợ lẫn nhau."),
    (2026, "de126", "greater leverage"): (
        "Governments and large companies have greater leverage "
        "over infrastructure and production than individual "
        "consumers.",
        "Chính phủ và các công ty lớn có đòn bẩy/sức ảnh hưởng "
        "lớn hơn đối với hạ tầng và sản xuất so với từng người "
        "tiêu dùng."),
}

META_RE = re.compile(
    r"Ví dụ dùng cụm|example uses|this example|dùng cụm “", re.I)
FRAGMENT_RE = re.compile(
    r"^(Although|Though|While|Because|Since|If|When|Unless|"
    r"Whereas)\b[^,]*\.$")

# --------------------------------------------------------------- IPA
IPA_EDITS = {
    (2025, "de21", "offset"): "/ˌɒfˈset/",
    (2025, "de92", "offset"): "/ˌɒfˈset/",
    (2026, "de21", "offset"): "/ˌɒfˈset/",
    (2026, "de24", "offset"): "/ˌɒfˈset/",
    (2025, "de27", "sensational stories"):
        "/senˈseɪʃənəl ˈstɔːriz/",
    (2026, "de88", "sensational stories"):
        "/senˈseɪʃənəl ˈstɔːriz/",
    (2026, "de136", "sensational or false stories"):
        "/senˈseɪʃənəl ɔː fɔːls ˈstɔːriz/",
    (2025, "de43", "high-rise buildings"):
        "/ˈhaɪ raɪz ˈbɪldɪŋz/",
    (2026, "de85", "sea-level rise"): "/ˌsiː ˈlevəl ˈraɪz/",
    (2026, "de153", "reliable access to education"):
        "/rɪˈlaɪəbl ˈækses tuː ˌedʒʊˈkeɪʃən/",
    (2026, "de20", "year-round availability"):
        "/ˌjɪə ˈraʊnd əˌveɪləˈbɪləti/",
    (2026, "de135", "face-to-face teaching"):
        "/ˌfeɪs tə ˈfeɪs ˈtiːtʃɪŋ/",
    (2026, "de136", "well-sourced reporting"):
        "/ˌwel ˈsɔːst rɪˈpɔːtɪŋ/",
    (2026, "de143", "well-located housing"):
        "/ˌwel ləʊˈkeɪtɪd ˈhaʊzɪŋ/",
    (2026, "de143", "well-connected site"):
        "/ˌwel kəˈnektɪd saɪt/",
    (2026, "de53", "waste resources"): "/weɪst rɪˈzɔːsɪz/",
    (2026, "de100", "price-sensitive drivers"):
        "/ˌpraɪs ˈsensətɪv ˈdraɪvəz/",
    (2025, "de107", "young people in large cities"):
        "/jʌŋ ˈpiːpəl ɪn lɑːdʒ ˈsɪtiz/",
    (2025, "de109", "elderly people"): "/ˈeldəli ˈpiːpəl/",
    (2026, "de18", "young people"): "/jʌŋ ˈpiːpəl/",
    (2026, "de40", "retired people"): "/rɪˈtaɪəd ˈpiːpəl/",
    (2026, "de48", "elderly people"): "/ˈeldəli ˈpiːpəl/",
    (2026, "de72", "contact with other people"):
        "/ˈkɒntækt wɪð ˈʌðə ˈpiːpəl/",
}

# Topic-pair correction IPA must stay consistent with Tab2 for the
# same term (check.js round16 guard counts both).
PAIR_IPA_EDITS = {
    (2025, "de43", "high-rise buildings"): "/ˈhaɪ raɪz ˈbɪldɪŋz/",
    (2026, "de118", "high-rise buildings"): "/ˈhaɪ raɪz ˈbɪldɪŋz/",
}

# --------------------------------------------------------------- POS
POS_EDITS = {}
for _k in [(2025, "de83", "purchasing criteria"),
           (2025, "de104", "scoring criteria"),
           (2026, "de53", "selection criteria"),
           (2026, "de89", "judging criteria"),
           (2026, "de130", "physical phenomena"),
           (2025, "de109", "elderly people"),
           (2026, "de18", "young people"),
           (2026, "de40", "retired people"),
           (2026, "de48", "elderly people"),
           (2026, "de104", "ordinary people"),
           (2026, "de116", "affluent people")]:
    POS_EDITS[_k] = "noun phrase [pl.]"
for _k in [(2025, "de2", "building confidence"),
           (2025, "de82", "sorting waste"),
           (2025, "de87", "working from home"),
           (2026, "de1", "writing by hand"),
           (2026, "de2", "painting and drawing"),
           (2026, "de12", "exploring outer space"),
           (2026, "de12", "developing technology"),
           (2026, "de15", "limiting car use"),
           (2026, "de19", "sharing cultural traditions"),
           (2026, "de31", "lowering standards"),
           (2026, "de52", "raising children"),
           (2026, "de66", "studying the past"),
           (2026, "de73", "sorting recyclable materials"),
           (2026, "de90", "resolving disagreements"),
           (2026, "de108", "deterring crime"),
           (2026, "de111", "combining journeys"),
           (2026, "de116", "being rich"),
           (2026, "de146", "searching for life on other planets"),
           (2026, "de151", "deterring crime"),
           (2026, "de155", "commissioning a large sculpture")]:
    POS_EDITS[_k] = "gerund phrase"

# ------------------------------------------- gloss/example minors
# Round23 sampled minors (gloss/example fields only; re-asserted).
ROUND23_MINORS = {
    (2025, "de111", "caring duties"): {
        "example_vi": "Trách nhiệm chăm sóc khó sắp xếp cùng giờ "
                      "làm việc dài."},
    (2025, "de110", "urban populations"): {
        "vi": "dân cư các đô thị"},
    (2025, "de110", "environmental footprints"): {
        "vi": "các dấu chân môi trường"},
    (2025, "de110", "shared courtyards"): {
        "vi": "các sân chung"},
    (2026, "de110", "social media algorithms"): {
        "vi": "các thuật toán mạng xã hội"},
    (2026, "de110", "original sources"): {
        "vi": "các nguồn gốc ban đầu"},
    (2026, "de110", "corrections"): {
        "vi": "các bản đính chính"},
    (2026, "de110", "timely updates"): {
        "vi": "các cập nhật kịp thời"},
    (2026, "de68", "recyclable materials"): {
        "example_vi": "Vật liệu có thể tái chế vẫn bị bỏ vào "
                      "thùng rác thường."},
    (2026, "de63", "approach speed"): {
        "vi": "tốc độ khi tiến đến một điểm (ví dụ giao lộ)",
        "example_vi": "Tốc độ khi tiến đến giao lộ thấp hơn cho "
                      "người lái thêm thời gian phản ứng."},
    (2025, "de8", "classroom concentration"): {
        "vi": "sự tập trung trong lớp học",
        "example_vi": "Vận động có thể hỗ trợ sự tập trung trong "
                      "lớp học."},
    (2025, "de103", "financial cost"): {
        "example_en": "Travel involves a financial cost.",
        "example_vi": "Du lịch kéo theo một khoản chi phí tài "
                      "chính."},
    (2026, "de59", "displace workers"): {
        "example_en": "Rapid adoption of robots can displace "
                      "workers.",
        "example_vi": "Việc áp dụng robot nhanh chóng có thể làm "
                      "người lao động mất vị trí việc làm."},
    (2026, "de155", "commissioning a large sculpture"): {
        "vi": "đặt làm một tác phẩm điêu khắc lớn"},
    (2026, "de105", "strain a budget"): {
        "example_en": "Repeated purchases can strain a budget "
                      "that is already tight.",
        "example_vi": "Mua sắm lặp lại có thể gây áp lực lên một "
                      "ngân sách vốn đã eo hẹp."},
    (2026, "de106", "ceremonial object"): {
        "example_en": "A ceremonial object may not be suitable "
                      "for exhibition.",
        "example_vi": "Hiện vật nghi lễ có thể không phù hợp để "
                      "trưng bày."},
    (2026, "de3", "abstract nutrition advice"): {
        "example_vi": "Doanh nghiệp có thể bảo đảm giờ nghỉ ăn và "
                      "hạn chế làm thêm quá mức, trong khi trường "
                      "học và chiến dịch y tế công cộng có thể dạy "
                      "cách lên kế hoạch bữa ăn thực tế thay vì đưa "
                      "ra lời khuyên dinh dưỡng trừu tượng."},
    (2026, "de50", "defensible level"): {
        "example_en": "Bans suit risks that cannot be reduced to "
                      "a defensible level."},
    (2026, "de29", "intelligent life"): {
        "vi": "sự sống có trí tuệ",
        "example_vi": "Thông điệp tới sự sống có trí tuệ có thể "
                      "rủi ro."},
    (2026, "de148", "call-out fee"): {
        "vi": "phí gọi thợ đến tận nơi (chưa gồm chi phí sửa chữa)",
        "example_vi": "Quảng cáo nêu phí gọi thợ đến tận nơi."},
}

NAMED_MINORS = {
    (2026, "de21", "offset"): {
        "vi": "bù trừ, bù đắp"},
    (2025, "de27", "sensational stories"): {
        "vi": "câu chuyện/tin giật gân"},
    (2026, "de88", "sensational stories"): {
        "vi": "câu chuyện/tin giật gân"},
    (2025, "de85", "access to education"): {
        "vi": "khả năng tiếp cận giáo dục",
        "example_vi": "Khả năng tiếp cận giáo dục đã tốt hơn "
                      "nhưng chưa đến được với mọi người."},
    (2026, "de136", "well-sourced reporting"): {
        "vi": "bài đưa tin có nguồn đáng tin cậy",
        "example_vi": "Bài đưa tin có nguồn đáng tin cậy giúp độc "
                      "giả tự đánh giá bằng chứng."},
    (2026, "de100", "price-sensitive drivers"): {
        "vi": "người lái nhạy với giá (dễ đổi lựa chọn khi giá "
              "thay đổi)",
        "example_vi": "Người lái nhạy với giá có thể chuyển sang "
                      "phương tiện khác khi không còn phải trả vé."},
    (2025, "de104", "scoring criteria"): {
        "near_synonym_conditions":
            "Marking criteria dùng trong giáo dục Anh-Anh; scoring "
            "criteria dùng tuyển dụng/kiểm tra. Criteria là số "
            "nhiều của criterion."},
    (2026, "de53", "selection criteria"): {
        "near_synonym_conditions":
            "Rules là quy định; criteria là chuẩn dùng để chọn dự "
            "án. Criteria là số nhiều của criterion."},
    (2026, "de89", "judging criteria"): {
        "near_synonym_conditions":
            "Marking scheme là thang điểm chi tiết; judging "
            "criteria là tiêu chí đánh giá nói chung. Criteria là "
            "số nhiều của criterion."},
    (2026, "de130", "physical phenomena"): {
        "near_synonym_conditions":
            "Natural phenomena gồm cả sinh học/thời tiết. "
            "Phenomena là số nhiều của phenomenon."},
}

# ------------------------------------------------- source attestation
# Recorded slug attesting neither term nor near-synonym -> known
# component headword (not an invented phrase URL).
SOURCE_SLUG_FIX = {
    (2025, "de107", "youth employment programmes"): "employment",
}
IRREGULAR_LEMMA = {
    "criteria": "criterion", "phenomena": "phenomenon",
    "crises": "crisis", "people": "person", "children": "child",
    "men": "man", "women": "woman", "spent": "spend",
    "harder": "hard", "weaker": "weak",
}
DERIVATIONAL = {
    "capped": "cap", "credentialism": "credential",
    "overexploitation": "exploitation",
    "overharvesting": "harvest", "unrecorded": "record",
    "modelled": "model", "reoffending": "offend",
}


def lemmas(word):
    out = {word}
    if word in IRREGULAR_LEMMA:
        out.add(IRREGULAR_LEMMA[word])
    if word in DERIVATIONAL:
        out.add(DERIVATIONAL[word])
    if word.endswith("ies") and len(word) > 3:
        out.add(word[:-3] + "y")
    if word.endswith("es"):
        out.add(word[:-2])
    if word.endswith("s"):
        out.add(word[:-1])
    if word.endswith("ing"):
        out |= {word[:-3], word[:-3] + "e"}
        if len(word) > 4 and word[-4] == word[-5]:
            out.add(word[:-4])
    if word.endswith("ed"):
        out |= {word[:-2], word[:-1]}
        if len(word) > 3 and word[-3] == word[-4]:
            out.add(word[:-3])
    if word.endswith("isation"):
        out.add(word[:-7] + "ization")
    if word.endswith("ised"):
        out.add(word[:-4] + "ize")
    if word.endswith("ising"):
        out.add(word[:-5] + "ize")
    if word.endswith("ise"):
        out.add(word[:-3] + "ize")
    if word.endswith("iser"):
        out.add(word[:-4] + "izer")
    return out


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def slug_relation(slug, phrase):
    """'exact', 'component' or None for slug vs phrase."""
    phrase_slug = slugify(phrase)
    if slug == phrase_slug:
        return "exact"
    parts = phrase_slug.split("-")
    slug_parts = slug.split("-")
    for i in range(len(parts) - len(slug_parts) + 1):
        if all(slug_parts[k] in lemmas(parts[i + k])
               or parts[i + k] in lemmas(slug_parts[k])
               for k in range(len(slug_parts))):
            return "component"
    if len(slug_parts) == 1 and any(slug in lemmas(p)
                                    for p in parts):
        return "component"
    return None


def source_label(term, near_synonym, slug):
    term_rel = slug_relation(slug, term)
    near_rel = slug_relation(slug, near_synonym)
    if term_rel == "exact":
        label = "Cambridge Dictionary (UK) — exact headword"
        kind = "exact"
    elif term_rel == "component":
        label = ("Cambridge Dictionary (UK) — component/lemma "
                 f"headword: {slug}")
        kind = "component"
    elif near_rel:
        label = ("Cambridge Dictionary (UK) — near-synonym "
                 f"headword: {slug} (not the term)")
        kind = "near_synonym"
    else:
        label = ("Cambridge Dictionary (UK) — recorded slug does "
                 f"not attest term: {slug}")
        kind = "unattested"
    if re.search(r"iz(e|ed|ing|ation|er)$", slug) and \
            re.search(r"is(e|ed|ing|ation|er)\b", term):
        label += " [US-spelling slug]"
        kind += "+us_slug"
    return label, kind


# ---------------------------------------------------------- assembly
# exact example_en -> list of parts; part = [(text, role), ...]
RECHUNK = {
    "Supporters of a cycling test argue that a test can check "
    "basic knowledge of traffic rules and safe riding practices.":
    [[("Supporters of a cycling test", "subject_np"),
      ("argue", "verb_phrase"),
      ("that a test can check basic knowledge of traffic rules "
       "and safe riding practices.", "that_clause")]],
    "Digital and printed texts therefore serve different "
    "strengths: digital formats suit rapid access and search, "
    "while print still plays an important role in sustained "
    "reading, preservation and some readers' needs.":
    [[("Digital and printed texts", "subject_np"),
      ("therefore serve", "verb_phrase"),
      ("different strengths:", "complement"),
      ("digital formats suit rapid access and search,",
       "main_clause"),
      ("while print still plays an important role in sustained "
       "reading, preservation and some readers' needs.",
       "concession_clause")]],
    "For example, discouraging a short leisure break reached by "
    "long-haul flight, while leaving a nurse's drive to a night "
    "shift alone, cuts emissions where choice genuinely exists.":
    [[("For example,", "linker"),
      ("discouraging a short leisure break reached by long-haul "
       "flight,", "subject_np"),
      ("while leaving a nurse's drive to a night shift alone,",
       "adverbial"),
      ("cuts", "verb_phrase"),
      ("emissions", "complement"),
      ("where choice genuinely exists.", "subordinate_clause")]],
    "Regulating cars therefore tackles emissions where most "
    "journeys actually occur, which a flight-only policy cannot "
    "do.":
    [[("Regulating cars", "subject_np"),
      ("therefore tackles", "verb_phrase"),
      ("emissions", "complement"),
      ("where most journeys actually occur,",
       "subordinate_clause"),
      ("which a flight-only policy cannot do.",
       "relative_clause")]],
    "Punk fashion, hip-hop culture, and modern sustainable "
    "fashion movements each express distinct values rather than "
    "simply imitating the mainstream.":
    [[("Punk fashion, hip-hop culture, and modern sustainable "
       "fashion movements", "subject_np"),
      ("each express", "verb_phrase"),
      ("distinct values", "complement"),
      ("rather than simply imitating the mainstream.",
       "adverbial")]],
    "What matters most is how much learners practise, and much "
    "of that practice can happen outside the classroom.":
    [[("What matters most", "subject_np"),
      ("is", "verb_phrase"),
      ("how much learners practise,", "complement"),
      ("and much of that practice can happen outside the "
       "classroom.", "main_clause")]],
    "Households and farmers know their own needs better than a "
    "central authority, which cannot easily judge how much water "
    "a large family or a particular crop requires.":
    [[("Households and farmers", "subject_np"),
      ("know", "verb_phrase"),
      ("their own needs better than a central authority,",
       "complement"),
      ("which cannot easily judge how much water a large family "
       "or a particular crop requires.", "relative_clause")]],
    "Children naturally imitate their parents, so daily routines "
    "such as sorting waste and reusing containers build lasting "
    "habits at home.":
    [[("Children naturally imitate their parents,", "main_clause"),
      ("so", "linker"),
      ("daily routines such as sorting waste and reusing "
       "containers", "subject_np"),
      ("build", "verb_phrase"),
      ("lasting habits at home.", "complement")]],
    "For example, a factory worker who missed school as a child "
    "could attend evening classes at a nearby community centre "
    "and learn to read work notices and medical forms.":
    [[("For example,", "linker"),
      ("a factory worker who missed school as a child",
       "subject_np"),
      ("could attend", "verb_phrase"),
      ("evening classes at a nearby community centre",
       "complement"),
      ("and learn to read work notices and medical forms.",
       "verb_phrase")]],
    "City centres should be made largely free of cars so that "
    "pollution falls and quality of life improves.":
    [[("City centres", "subject_np"),
      ("should be made", "verb_phrase"),
      ("largely free of cars", "complement"),
      ("so that pollution falls and quality of life improves.",
       "subordinate_clause")]],
    "Investment in energy efficiency can also cut running costs "
    "year after year, since better-insulated buildings need less "
    "heating and cooling for as long as they stand.":
    [[("Investment in energy efficiency", "subject_np"),
      ("can also cut", "verb_phrase"),
      ("running costs year after year,", "complement"),
      ("since better-insulated buildings need less heating and "
       "cooling for as long as they stand.",
       "subordinate_clause")]],
    "By managing their own schedules and finances, young people "
    "develop maturity and independence before entering "
    "university.":
    [[("By managing their own schedules and finances,",
       "adverbial"),
      ("young people", "subject_np"),
      ("develop", "verb_phrase"),
      ("maturity and independence", "complement"),
      ("before entering university.", "adverbial")]],
    "Researchers and the public can still examine visible "
    "details without subjecting the original to constant "
    "display.":
    [[("Researchers and the public", "subject_np"),
      ("can still examine", "verb_phrase"),
      ("visible details", "complement"),
      ("without subjecting the original to constant display.",
       "adverbial")]],
    "Major cities around the world are growing rapidly, and the "
    "problems they face are growing too.":
    [[("Major cities around the world", "subject_np"),
      ("are growing rapidly,", "verb_phrase"),
      ("and the problems they face are growing too.",
       "main_clause")]],
    "The claim 'more important than ever' therefore exaggerates "
    "a real but limited change.":
    [[("The claim 'more important than ever'", "subject_np"),
      ("therefore exaggerates", "verb_phrase"),
      ("a real but limited change.", "complement")]],
    "Calling health promotion more important does not mean it "
    "must receive more money than hospitals.":
    [[("Calling health promotion more important", "subject_np"),
      ("does not mean", "verb_phrase"),
      ("it must receive more money than hospitals.",
       "complement")]],
    "A cancer patient awaiting surgery, for example, needs "
    "treatment this month, not advice about exercise.":
    [[("A cancer patient awaiting surgery, for example,",
       "subject_np"),
      ("needs", "verb_phrase"),
      ("treatment this month, not advice about exercise.",
       "complement")]],
    "I largely disagree that age group is the strongest "
    "influence on shopping habits. Judged by what people buy, "
    "how often they shop and where they shop, household "
    "obligations and purchasing power predict recurring habits "
    "more reliably than age group does.":
    [[("I", "subject_np"),
      ("largely disagree", "verb_phrase"),
      ("that age group is the strongest influence on shopping "
       "habits.", "that_clause")],
     [("Judged by what people buy, how often they shop and where "
       "they shop,", "adverbial"),
      ("household obligations and purchasing power",
       "subject_np"),
      ("predict", "verb_phrase"),
      ("recurring habits", "complement"),
      ("more reliably than age group does.", "adverbial")]],
    "Where residents already have reliable digital access, some "
    "of that spending could instead fund material they cannot "
    "yet obtain.":
    [[("Where residents already have reliable digital access,",
       "subordinate_clause"),
      ("some of that spending", "subject_np"),
      ("could instead fund", "verb_phrase"),
      ("material they cannot yet obtain.", "complement")]],
    "In units where carrying heavy equipment or rescuing "
    "colleagues is essential, lowering standards to increase "
    "representation could create safety risks.":
    [[("In units where carrying heavy equipment or rescuing "
       "colleagues is essential,", "adverbial"),
      ("lowering standards to increase representation",
       "subject_np"),
      ("could create", "verb_phrase"),
      ("safety risks.", "complement")]],
    "It is true that alternative energy can reduce emissions "
    "and diversify national energy supplies. However, I consider "
    "the shift mainly negative at its current pace because "
    "variable solar and wind output requires costly grids, "
    "storage and backup that many systems have not yet built.":
    [[("It", "subject_np"),
      ("is", "verb_phrase"),
      ("true", "complement"),
      ("that alternative energy can reduce emissions and "
       "diversify national energy supplies.", "that_clause")],
     [("However,", "linker"),
      ("I", "subject_np"),
      ("consider", "verb_phrase"),
      ("the shift mainly negative at its current pace",
       "complement"),
      ("because variable solar and wind output requires costly "
       "grids, storage and backup that many systems have not yet "
       "built.", "subordinate_clause")]],
    "A person who finds a relative's name on a passenger list "
    "may be able to search for another record from the place "
    "where that relative settled.":
    [[("A person who finds a relative's name on a passenger "
       "list", "subject_np"),
      ("may be", "verb_phrase"),
      ("able to search for another record from the place",
       "complement"),
      ("where that relative settled.", "relative_clause")]],
    "A person who later earns a comfortable income partly "
    "because of that access is better placed to contribute than "
    "when they first enrolled.":
    [[("A person who later earns a comfortable income partly "
       "because of that access", "subject_np"),
      ("is", "verb_phrase"),
      ("better placed to contribute", "complement"),
      ("than when they first enrolled.", "subordinate_clause")]],
    "It is true that easy access to credit can encourage "
    "persistent debt and high interest charges. However, I "
    "believe the advantages outweigh the disadvantages because "
    "credit cards provide flexible short-term finance and make "
    "payments convenient, especially for emergencies and online "
    "purchases.":
    [[("It", "subject_np"),
      ("is", "verb_phrase"),
      ("true", "complement"),
      ("that easy access to credit can encourage persistent debt "
       "and high interest charges.", "that_clause")],
     [("However,", "linker"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("the advantages outweigh the disadvantages", "complement"),
      ("because credit cards provide flexible short-term finance "
       "and make payments convenient,", "subordinate_clause"),
      ("especially for emergencies and online purchases.",
       "adverbial")]],
    "Reasonable limits encourage firms to plan staffing and "
    "productivity instead of routinely solving shortages through "
    "unpaid or excessive overtime.":
    [[("Reasonable limits", "subject_np"),
      ("encourage", "verb_phrase"),
      ("firms to plan staffing and productivity", "complement"),
      ("instead of routinely solving shortages through unpaid or "
       "excessive overtime.", "adverbial")]],
    "If a plant depends on one locally abundant insect for "
    "pollination, a decline in that insect can reduce the number "
    "of seeds the plant produces.":
    [[("If a plant depends on one locally abundant insect for "
       "pollination,", "condition_clause"),
      ("a decline in that insect", "subject_np"),
      ("can reduce", "verb_phrase"),
      ("the number of seeds the plant produces.", "complement")]],
    "If a person repeatedly attacks others in the community, "
    "taking that person into custody can immediately stop the "
    "same encounters from recurring.":
    [[("If a person repeatedly attacks others in the community,",
       "condition_clause"),
      ("taking that person into custody", "subject_np"),
      ("can immediately stop", "verb_phrase"),
      ("the same encounters", "complement"),
      ("from recurring.", "adverbial")]],
    "I largely disagree with mass relocation as a general "
    "solution. Selected moves can create viable regional "
    "employment, but without housing and transport at the "
    "destination they can transfer congestion and shortages "
    "rather than reduce them.":
    [[("I", "subject_np"),
      ("largely disagree with", "verb_phrase"),
      ("mass relocation as a general solution.", "complement")],
     [("Selected moves", "subject_np"),
      ("can create", "verb_phrase"),
      ("viable regional employment,", "complement"),
      ("but without housing and transport at the destination "
       "they can transfer congestion and shortages rather than "
       "reduce them.", "main_clause")]],
    "Science can measure and report on emotion, but measurement "
    "alone does not by itself let audiences inhabit love, grief "
    "or joy from inside a particular life.":
    [[("Science", "subject_np"),
      ("can measure and report on emotion,", "verb_phrase"),
      ("but measurement alone does not by itself let audiences "
       "inhabit love, grief or joy from inside a particular "
       "life.", "main_clause")]],
    "This gives the person a place to seek help if an interview "
    "falls through or a housing arrangement changes.":
    [[("This", "subject_np"),
      ("gives", "verb_phrase"),
      ("the person a place to seek help", "complement"),
      ("if an interview falls through or a housing arrangement "
       "changes.", "condition_clause")]],
    "Long distances, limited household transport and school bus "
    "routes that do not reach remote homes can make daily "
    "journeys unreliable even when families try to organise "
    "them carefully.":
    [[("Long distances, limited household transport and school "
       "bus routes that do not reach remote homes", "subject_np"),
      ("can make", "verb_phrase"),
      ("daily journeys", "complement"),
      ("unreliable even when families try to organise them "
       "carefully.", "complement")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"] for i in group.get("ids", [])
                     if i in old_by_id]
        if len(old_texts) != 1:
            continue
        if old_texts[0] not in [t for t, _ in chunks]:
            continue
        idx = [t for t, _ in chunks].index(old_texts[0])
        if idx not in (0, len(chunks) - 1):
            continue
        new_id = ids[idx]
        movable_ids.add(new_id)
        variants = {}
        for old_id, var in group.get("variants", {}).items():
            variants[new_id] = var
        movable.append({"ids": [new_id], "variants": variants})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    by_text = defaultdict(list)
    for i, (text, _role) in enumerate(chunks):
        by_text[text.lower().rstrip(".,")].append(ids[i])
    equivalent = [g for g in by_text.values() if len(g) > 1]
    return {
        "chunks": [{"id": ids[i], "role": role, "text": text}
                   for i, (text, role) in enumerate(chunks)],
        "precedence": precedence,
        "movable": movable,
        "equivalent": equivalent,
    }


def exact_in(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])",
                     text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    def vocab(year, pid, term):
        hits = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
                if v["term"] == term]
        assert len(hits) == 1, (year, pid, term, len(hits))
        return hits[0]

    # --- example rewrites + corpus meta/fragment scan
    changed = 0
    for (year, pid, term), (en, vi) in EXAMPLE_REWRITES.items():
        v = vocab(year, pid, term)
        if (v["example_en"], v["example_vi"]) != (en, vi):
            changed += 1
        v["example_en"], v["example_vi"] = en, vi
    report["example_rewrite_targets"] = len(EXAMPLE_REWRITES)
    report["example_rewrites_changed"] = changed

    total = meta = fragment = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            total += 1
            if META_RE.search(v["example_en"] + " | "
                              + v["example_vi"]):
                meta += 1
            if FRAGMENT_RE.match(v["example_en"].strip()):
                fragment += 1
            assert exact_in(v["term"], v["example_en"]), \
                (p["year"], p["id"], v["term"])
    report["vocab_scanned"] = total
    report["example_meta_remaining"] = meta
    report["example_fragment_remaining"] = fragment
    assert total == 3240 and meta == 0 and fragment == 0

    # --- IPA edits + same-term consistency
    changed = 0
    for (year, pid, term), ipa in IPA_EDITS.items():
        v = vocab(year, pid, term)
        if v["ipa_br"] != ipa:
            changed += 1
        v["ipa_br"] = ipa
    pair_changed = 0
    for (year, pid, term), ipa in PAIR_IPA_EDITS.items():
        pair = prompts[(year, pid)]["topic_pair_correction"]
        assert pair["term"] == term, (year, pid, pair)
        if pair["ipa_br"] != ipa:
            pair_changed += 1
        pair["ipa_br"] = ipa
    report["ipa_targets"] = len(IPA_EDITS)
    report["ipa_changed"] = changed
    report["pair_ipa_targets"] = len(PAIR_IPA_EDITS)
    report["pair_ipa_changed"] = pair_changed
    ipa_by_term = defaultdict(set)
    pos_by_term = defaultdict(set)
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            ipa_by_term[v["term"].lower()].add(v["ipa_br"])
            pos_by_term[v["term"].lower()].add(v["pos"])
        pair = p.get("topic_pair_correction")
        if pair:
            ipa_by_term[pair["term"].lower()].add(pair["ipa_br"])
    report["same_term_ipa_variants"] = sum(
        1 for s in ipa_by_term.values() if len(s) > 1)
    assert report["same_term_ipa_variants"] == 0
    # named component variants gone
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            if v["term"] == "offset":
                assert v["ipa_br"] == "/ˌɒfˈset/", v
            if "sensational" in v["term"]:
                assert "senˈseɪʃənəl" in v["ipa_br"], v
            if "resources" in v["term"]:
                assert "rɪˈzɔːsiz" not in v["ipa_br"], v
            if v["term"].endswith("people") or \
                    " people " in v["term"]:
                assert "ˈpiːpl" not in v["ipa_br"], v

    # --- POS edits
    changed = 0
    for (year, pid, term), pos in POS_EDITS.items():
        v = vocab(year, pid, term)
        if v["pos"] != pos:
            changed += 1
        v["pos"] = pos
    report["pos_targets"] = len(POS_EDITS)
    report["pos_changed"] = changed
    assert vocab(2026, "de72", "contact with other people")["pos"] \
        == "noun phrase"

    # --- gloss/example minors
    changed = already = 0
    for table in (ROUND23_MINORS, NAMED_MINORS):
        for (year, pid, term), fields in table.items():
            v = vocab(year, pid, term)
            for field, value in fields.items():
                if v[field] != value:
                    changed += 1
                    v[field] = value
                else:
                    already += 1
    report["minor_targets"] = len(ROUND23_MINORS) + len(NAMED_MINORS)
    report["minor_fields_changed"] = changed
    report["minor_fields_already_present"] = already

    # --- source attestation labels (+ one slug correction)
    kinds = Counter()
    labels_changed = slug_fixed = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            key = (p["year"], p["id"], v["term"])
            if key in SOURCE_SLUG_FIX:
                url = ("https://dictionary.cambridge.org/"
                       "dictionary/english/"
                       + SOURCE_SLUG_FIX[key])
                if v["source_url"] != url:
                    slug_fixed += 1
                v["source_url"] = url
            slug = v["source_url"].rstrip("/").split("/")[-1]
            label, kind = source_label(v["term"],
                                       v["near_synonym"], slug)
            kinds[kind] += 1
            if v["source_name"] != label:
                labels_changed += 1
            v["source_name"] = label
    report["source_kinds"] = dict(sorted(kinds.items()))
    report["source_labels_changed"] = labels_changed
    report["source_slug_fixed"] = slug_fixed
    assert kinds.get("unattested", 0) == 0, kinds

    # --- assembly rechunk (exact EN keyed, join byte-exact)
    records = parts = rechunked_records = rechunked_parts = 0
    matched = set()
    for p in d["prompts"]:
        for stance in p["stances"].values():
            for t in stance["tab3_sentence_structure"]:
                assembly = t.get("assembly")
                old_parts = assembly if isinstance(assembly, list) \
                    else [assembly] if assembly else []
                if not old_parts:
                    continue
                records += 1
                parts += len(old_parts)
                if t["example_en"] not in RECHUNK:
                    continue
                matched.add(t["example_en"])
                new_spec = RECHUNK[t["example_en"]]
                assert len(new_spec) == len(old_parts), \
                    (p["year"], p["id"], t["slot"])
                new_parts = [rebuild_part(old, spec)
                             for old, spec in zip(old_parts,
                                                  new_spec)]
                joined = " ".join(c["text"] for part in new_parts
                                  for c in part["chunks"])
                assert joined == t["example_en"], \
                    (p["year"], p["id"], t["slot"], joined)
                for part in new_parts:
                    assert 3 <= len(part["chunks"]) <= 6
                    assert all(c["role"] != "part"
                               for c in part["chunks"])
                if new_parts != old_parts:
                    rechunked_records += 1
                    rechunked_parts += sum(
                        1 for a, b in zip(new_parts, old_parts)
                        if a != b)
                t["assembly"] = new_parts if isinstance(
                    assembly, list) else new_parts[0]
    report["assembly_records"] = records
    report["assembly_parts"] = parts
    report["rechunk_unique_sentences"] = len(RECHUNK)
    report["rechunk_matched_sentences"] = len(matched)
    report["rechunked_records_changed"] = rechunked_records
    report["rechunked_parts_changed"] = rechunked_parts
    assert matched == set(RECHUNK), set(RECHUNK) - matched
    assert records == 8294 and parts == 8643

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
