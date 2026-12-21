# TAB-LOGIC-SPEC — Viết lại logic 4 tab Language Lab (pilot)

> Trạng thái: **design spec, chưa sửa code.** Phạm vi pilot: logic hiển thị 4 tab
> (Diễn đạt lại / Từ vựng / Cấu trúc câu + ghép câu / Liên kết lập luận),
> schema overlay `academic-v2`, classifier chức năng câu, cloze, assembly, UI
> 390/1440, và bộ test nghiệm thu. Ngoài phạm vi: sửa nội dung từng đề
> (P0 lập trường, IPA 540 chuỗi, VI≠EN) — các việc đó cấp dữ liệu cho overlay,
> spec này chỉ định dạng và cách render dữ liệu đó.
>
> Nguồn bằng chứng: `language-lab.js` (192 dòng), `index.html` (37),
> `check.js` (27), `README.md`, `AUDIT.md` trong repo này; findings tab-logic
> trong `~/workspace/audit-language-lab/out/findings.csv` (1.618 dòng, trong đó
> **147 dòng logic tab**: 61 P1 + 86 P2, `file_path` thuộc
> `language-lab.js`/`index.html`/`check.js`) và `REPORT.md` cùng thư mục.
> Owner đã xác nhận 2026-12-21 xử lý repo này và giao sửa toàn bộ.

---

## 1. Hiện trạng: vì sao phải viết lại, không vá regex

### 1.1. Ba nguồn "nội dung tự chế lúc render"

`language-lab.js` hiện không render dữ liệu học thuật của câu đang chọn; nó
**suy diễn nội dung dạy học lúc render** từ ba bảng cứng:

| Bảng | Vị trí | Kích thước | Dùng ở |
|---|---|---|---|
| `equivalents` | dòng 2–4 | 11 cặp | Từ vựng (gần nghĩa của pattern word) |
| `phrases` | dòng 6–37 | 30 cụm (8 cụm đầu là của mẫu handwriting de1) | Diễn đạt lại (swaps), Từ vựng |
| `patterns` | dòng 39–51 | 11 regex trên `title` tiếng Việt | Từ vựng fallback, Cấu trúc, Liên kết |

Hệ quả đo được trên toàn corpus (15.994 record = 8.085 của 2025 + 7.909 của 2026):

- **Fallback nuốt 3.629/15.994 câu (22,7%)**: `patterns` không có rule cho
  Luận điểm chính (2.775), Khép lập luận (619), Giới hạn/điều kiện (70),
  Cân trọng lượng (69), Khía cạnh bổ sung (42), Ý nghĩa rộng hơn (30),
  Nối về đề bài (14), Bằng chứng (6), Làm rõ ý (3), evaluation (1) → tất cả
  rơi xuống `One key point is that [luận điểm của đoạn].` Câu kết luận bị dạy
  thành câu mở luận điểm; nhượng bộ (title Luận điểm chính, câu bắt đầu
  *Admittedly…*) không bao giờ tới rule nhượng bộ vì không title nào chứa
  "nhượng bộ" trong bank chính.
- **Tab Từ vựng dạy từ không có trong câu**: phần lớn câu không chứa cụm nào
  trong `phrases` (các batch audit ghi 795/997, 1.655/1.780, 219/1.475 lượt
  khớp tùy batch), nên thẻ hiện pattern word (`one key point`, `in practice`,
  `this means that`…) dưới tiêu đề `mark · title` của câu gốc, chỉ kèm dòng
  nhỏ "Gợi ý dùng khi viết lại" — học viên đọc thành cụm trong câu. Cụm thật
  bị `seen` loại ở lần xuất hiện thứ hai trong cùng đoạn, câu đó lại nhận thẻ
  pattern chung. `words` cue cũng không đỡ được: 2025 có 3.157/8.085 record
  `words` rỗng; cue không verbatim trong `en`: 548/7.174 lượt (2025) +
  484/10.851 lượt (2026), bị tab lặng lẽ bỏ qua.
- **Gần nghĩa không thay thế được, không ghi điều kiện**: `secondary schools →
  secondary education`, `young people → the younger generation`,
  `quality of life → how well people live` (NP → mệnh đề),
  `public transport → public transit` (AmE trong lab BrE),
  `admittedly → it is true that` (đổi cấu trúc), `one reason → one explanation`,
  `this means that → this implies that` (yếu hoá nhân quả),
  `overall ↔ on balance` (tổng kết ≠ cân trọng lượng). Không cặp nào được thử
  thay vào câu cụ thể.
- **Tab Diễn đạt lại gần như trống**: swaps chỉ kích hoạt khi `intro1` chứa
  một cụm trong `phrases` (thiểu số đề mỗi batch; một số swap phá ngữ pháp/
  đổi phạm vi). `topic.intro.paraphrase.alternatives` không tồn tại trong
  dữ liệu xuất (topic chỉ có `title/question/stances`) nên "Cách viết khác"
  không bao giờ hiện; "Cách chuyển cấu trúc" hiện nhãn biên tập nội bộ
  (`structure` của intro1, vd "Hướng 1 — Direct restatement…") như nội dung dạy.
  Bộ chọn đoạn biến mất ở tab này nhưng `rows` vẫn lọc theo `select.value` ẩn.
- **Tab Cấu trúc không dạy cấu trúc câu đang chọn**: cloze che cue đầu tiên
  trong `words` dài >3 ký tự khớp substring — thường là NP chủ đề, nhiều cue
  cắt giữa cụm (`roles impose extreme physical`); không cue khớp (3.278/15.994
  record) thì hiện frame pattern chung. Slot trong frame không ghi loại
  (`[nguyên nhân]` sau `that` cần mệnh đề đầy đủ → học viên điền NP thành câu
  cụt). Câu minh họa hiện ngay trên/dưới bài tập nên bài tập đo khả năng chép.
- **Ghép câu cắt theo số từ, chấm theo chuỗi gốc**: `exercise()` chia câu
  thành 4 chunk bằng nhau theo số từ (cắt giữa NP/PP, cắt qua ranh giới câu ở
  282 record hai câu), xáo bằng rotation cố định `[1,2,3,0]` (đoán được không
  cần đọc), và chỉ nhận đúng thứ tự gốc — trật tự đúng khác gốc (đưa trạng từ
  nối xuống cuối, đảo mệnh đề nhượng bộ) bị chấm sai, trái yêu cầu AUDIT.md.
- **Tab Liên kết đứt đúng chỗ quan trọng nhất**: `prev` chỉ là câu trước trong
  cùng đoạn; câu đầu Body 1 không nối với Introduction, câu đầu Body 2 không
  nối với Body 1 (tương phản/nhượng bộ giữa hai thân bài không bao giờ được
  dạy), Conclusion chỉ nối với câu cuối Body 2. Gợi ý liên kết = pattern word
  suy từ title, không kiểm tra từ nối/đại từ quy chiếu thật trong câu;
  `structure` (mẫu cấu trúc câu) bị hiển thị như mũi tên quan hệ lập luận.
  `vi` và `idea` trùng nhau gần như toàn bộ nên dòng "ý" chỉ là bản dịch lặp.
- **UI/trạng thái**: đổi Năm/Đề/Lập trường/Body trong `index.html` luôn nhảy về
  tab Diễn đạt lại + đoạn Body 1/2 mặc định, mất vị trí đang học; hash không
  chứa tab/đoạn nên link chia sẻ không tái hiện màn hình; tab là nút toggle
  (`aria-pressed`), không phải `tablist`; mỗi lần vẽ cuộn dialog về đầu;
  nhãn select là snake_case tiếng Anh (`view_a_stronger`, `guided-positive`);
  hash/fetch sai → trắng trang không thông báo (`topics[year+'-'+topic.id]`
  destructure không guard); thẻ EN/IPA thiếu `lang="en"`; nút ghép câu không
  `max-width`, touch target 40px < 44px.
- **`check.js` chỉ đếm**: 270 topic, số stance/branch, `en` tồn tại,
  `section` khớp — không kiểm cue verbatim, chức năng, span, IPA, hay bất kỳ
  điều kiện nào mà 4 tab dựa vào.

### 1.2. Nguyên tắc thiết kế (bất biến của bản viết lại)

1. **Render không được bịa nội dung học thuật.** Mọi thứ tab khẳng định —
   chức năng câu, cụm từ vựng, gần nghĩa, frame, quan hệ liên kết, đáp án
   cloze/assembly — phải đến từ dữ liệu đã biên tập (overlay `academic-v2`,
   §3) hoặc suy ra cơ học có kiểm chứng từ chính câu (span verbatim). Thiếu
   dữ liệu → hiện trạng thái thiếu trung thực ("Chưa có phân tích cho câu
   này"), không lấp bằng pattern chung.
2. **Phân biệt rạch ròi ba lớp**, không trộn trên cùng một thẻ mà không nhãn:
   (a) *trong câu* — attested, có span; (b) *gợi ý viết lại* — rewrite
   suggestion kèm điều kiện dùng; (c) *chưa có dữ liệu*.
3. **Chức năng câu là dữ liệu, không phải regex trên title** (§4). Regex chỉ
   còn dùng để *phát hiện* từ nối thật trong `en` từ một lexicon đóng, có biên
   từ, và để validate — không bao giờ để gán frame/linker.
4. **Không chấm sai trật tự đúng.** Assembly chấm theo ràng buộc thứ tự từng
   phần (partial order), cloze nhận mọi đáp án đã liệt kê (§6, §7).
5. **ID hiện hữu là hợp đồng.** Overlay bám đúng ID đang có; không đổi tên
   topic/stance/route/slot/mark (§2). Dữ liệu gốc 2025/2026.json,
   lab-topics.js, handwriting.json không bị overlay ghi đè.
6. **Suy giảm trung thực theo từng câu**, không theo từng đề: một câu thiếu
   overlay không làm hỏng các câu còn lại trong đoạn, và coverage được đếm,
   báo cáo (§10), không giấu.

---

## 2. ID tương thích (không đổi)

Định danh hiện hữu, giữ nguyên tuyệt đối:

- Topic: `de1`… theo năm; khoá lab-topics: `"2025-de1"` (270 khoá).
- Stance: khoá trong `stances` (`default`, `largely_agree`, `view_a_stronger`,
  `integrated`, `advantages_outweigh`, …; 619 stance = 283 + 336).
- Route: khoá trong `body1`/`body2` (`primary`, `alternative`,
  `editorial_2026_alternative`, …; 2.775 nhánh). Intro/conclusion không có
  route.
- Slot: khoá record (`intro1`, `intro2`, `b1s1`…`b1s5`, `b1_six_p_branch`,
  `b2_synthesis_c`, `conclusion`, và slot guided `benefit/concede/compare/
  overall` trong handwriting). Slot là ID, **không** suy chức năng từ tên slot.
- Record fields hiện hữu: `section` (`intro|body1|body2|conclusion`), `mark`
  (`S1`…`S7`, riêng guided negative conclusion là `Câu kết`), `title` (20 giá
  trị quan sát được, §4.2), `en`, `vi`, `idea`, `words[]`, `structure`.
- Mẫu guided: `index.html` tiêm vào `2026.de1.stances['guided-positive'|
  'guided-negative']` — overlay dùng đúng hai stance ID này.

**Khoá record chuẩn (canonical record key)** dùng trong overlay và test:

```
{year}/{topicId}/{stanceId}/{section}/{routeId|-}/{slotId}
vd: 2025/de1/integrated/body1/primary/b1s1
    2025/de1/integrated/intro/-/intro1
    2026/de1/guided-positive/body2/sample/concede   (route guided = "sample" như index.html tiêm)
```

Quy ước route cho intro/conclusion là `-` trong khoá overlay (không sửa dữ
liệu gốc). Mọi tham chiếu chéo (prev/next, occurrence) dùng khoá chuẩn này.

---

## 3. Schema overlay `academic-v2`

### 3.1. Hình thức

- Một file overlay cho pilot, đặt cạnh dữ liệu: `academic-v2.json` (pilot có
  thể chỉ phủ tập đề pilot, §9). Không sửa 2025/2026.json, lab-topics.js,
  handwriting.json trong pilot; khi rollout toàn corpus, overlay vẫn là lớp
  riêng để diff/review độc lập với dữ liệu gốc.
- Overlay là **sparse**: chỉ chứa record/topic đã biên tập. Record vắng mặt =
  chưa có phân tích (render theo §5.5), không phải lỗi.
- Mọi span là offset ký tự `[start, end)` trên chuỗi `en` (hoặc `question`
  với paraphrase) **của dữ liệu gốc tại thời điểm biên tập**, kèm `text` để
  validate: `en.slice(start,end) === text`. Lệch offset sau khi sửa `en` →
  check.js fail (§10), không render sai lặng lẽ.
- `version: "academic-v2"`, `generatedFrom` ghi commit/hash dữ liệu gốc để
  phát hiện overlay cũ hơn dữ liệu.

### 3.2. Cấu trúc

```jsonc
{
  "version": "academic-v2",
  "generatedFrom": { "commit": "<hash>", "files": ["2025.json","2026.json","lab-topics.js","handwriting.json"] },

  "topics": {
    "2025/de1": {
      "taskType": "discuss_both_views",          // enum §3.3
      "topicVocab": {                             // thay vai trò lab-topics pair, có điều kiện thay thế
        "term": "international news", "ipa": "ˌɪntəˈnæʃnəl njuːz", "pos": "noun phrase",
        "vi": "tin tức quốc tế",
        "nearSynonym": {
          "term": "global current affairs", "ipa": "ˈɡləʊbl ˈkʌrənt əˈfeəz",
          "relation": "related_not_substitutable", // enum §3.3
          "constraintVi": "Chỉ dùng khi nói về chủ đề thời sự toàn cầu; không thay vào vị trí môn học (subject slot).",
          "substitutionTest": null                 // bắt buộc có câu thử thay nếu relation = substitutable_in_context
        }
      }
    }
  },

  "stances": {
    "2025/de1/integrated": {
      "paraphrase": {                              // tab 1, gắn với stance vì intro1/intro2 theo stance
        "promptSpans": [ /* span trên question */ ],
        "transforms": [
          { "type": "clause_restructure",          // enum §3.3
            "from": { "start": 0, "end": 42, "text": "Some people believe that…" },
            "to":   { "start": 0, "end": 38, "text": "People have different views about whether…" },
            "noteVi": "Đổi mệnh đề khẳng định thành whether-clause; giữ cả hai phía." }
        ],
        "preserved": {                             // checklist bắt buộc, từng mục true/false + ghi chú
          "subject": true, "quantifier": true, "certainty": true,
          "scope": true, "bothSides": true, "taskDemand": true,
          "notesVi": "…"
        },
        "alternatives": [                          // tối đa 2, chỉ khi đã biên tập; vắng = không hiện mục
          { "en": "…", "vi": "…", "noteVi": "Khác ở cấu trúc …" }
        ]
      }
    }
  },

  "records": {
    "2025/de1/integrated/body1/primary/b1s1": {
      "function": "topic_sentence",                // enum §3.3 — nguồn sự thật cho tab 3/4
      "modifiers": ["concession"],                 // tuỳ chọn: concession|comparison|condition|…
      "relationToPrev": "contrast",                // enum §3.3; null chỉ cho intro1
      "linker": {                                  // từ nối/tham chiếu THẬT trong câu, hoặc null
        "span": { "start": 0, "end": 10, "text": "Admittedly" },
        "kind": "concession_adverbial", "vi": "phải thừa nhận rằng"
      },
      "reference": [                               // đại từ/lặp từ khoá nối với câu trước, nếu có
        { "span": { "start": 11, "end": 15, "text": "this" }, "refersToVi": "…" }
      ],
      "vocab": [                                   // chỉ mục attested trong chính câu này
        { "span": { "start": 18, "end": 34, "text": "opposing view" },
          "lemma": "opposing view", "ipa": "əˈpəʊzɪŋ vjuː", "pos": "noun phrase",
          "vi": "quan điểm đối lập",
          "collocationVi": "supporters of the opposing view",
          "nearSynonym": { "term": "contrary position", "ipa": "…",
                           "relation": "related_not_substitutable",
                           "constraintVi": "…", "substitutionTest": null } }
      ],
      "frame": {                                   // tab 3: khung cấu trúc của CHÍNH câu này
        "pattern": "Supporters of [NP: phía đối lập] argue that [clause: S+V].",
        "slots": [ { "type": "noun_phrase", "labelVi": "phía đối lập" },
                   { "type": "clause", "labelVi": "mệnh đề đầy đủ S+V" } ],
        "noteVi": "argue that + mệnh đề; không điền NP sau that."
      },
      "cloze": {                                   // §6; null nếu không có span an toàn
        "span": { "start": 35, "end": 41, "text": "argue" },
        "target": "verb_pattern",                  // linker|verb_pattern|collocation_head|preposition
        "answers": ["argue", "contend"],           // mọi đáp án chấp nhận, đã thử trong câu
        "hintVi": "Động từ đi với that-clause…"
      },
      "assembly": {                                // §7
        "chunks": [
          { "id": "c1", "role": "subject_np", "text": "Supporters of the opposing view" },
          { "id": "c2", "role": "verb_phrase", "text": "argue" },
          { "id": "c3", "role": "that_clause", "text": "that teaching international news…" }
        ],
        "precedence": [["c1","c2"],["c2","c3"]],   // cặp [trước, sau] bắt buộc
        "movable": [],                             // nhóm chunk đổi vị trí được, kèm biến thể dấu câu/hoa thường
        "equivalent": []                           // nhóm chunk giống hệt nhau, hoán đổi không tính sai
      },
      "rewriteSuggestion": null                    // hoặc {text, frame, constraintVi} — LUÔN nhãn "gợi ý viết lại"
    }
  }
}
```

Quy tắc schema:

- `function`, `relationToPrev` bắt buộc nếu record có mặt trong overlay;
  `linker: null` là khẳng định biên tập "câu này không có từ nối" (khác với
  vắng field = chưa biên tập). Phân biệt `null` tường minh với vắng mặt ở mọi
  field tuỳ chọn (`cloze`, `rewriteSuggestion`, `nearSynonym`).
- `vocab[].span` bắt buộc; không có span = không phải vocab của câu (muốn gợi
  ý từ ngoài câu thì đặt ở `rewriteSuggestion`).
- `nearSynonym.relation = "substitutable_in_context"` bắt buộc kèm
  `substitutionTest`: câu hoàn chỉnh sau khi thay, đã đọc kiểm ngữ pháp/nghĩa.
  Không có câu thử thay → relation tối đa là `related_not_substitutable`.
- IPA trong overlay theo **một hệ ký hiệu BrE từ điển** (ə/æ/e, dấu trọng âm
  trước âm tiết, dạng yếu của từ chức năng), mỗi chuỗi có nguồn từ điển ghi
  trong PR biên tập (theo AUDIT.md), không tự sinh eSpeak. Overlay không kế
  thừa IPA từ lab-topics.js; khi chưa có overlay cho topic, thẻ chủ đề hiện
  term/VI và ghi "IPA chưa kiểm chứng" thay vì hiện IPA eSpeak như sự thật.
- `frame.pattern` suy từ câu thật; slot luôn có `type` + `labelVi` nói rõ cần
  NP/mệnh đề/V-ing/bare infinitive. Cấm frame chứa khẳng định không có trong
  câu/đề (vd "has attracted attention" cho mọi paraphrase).
- Không field nào trong overlay chứa nhãn biên tập nội bộ để render nguyên
  văn (bài học `structure`/`title` hiện tại). Mọi chuỗi `*Vi` là nội dung dạy.

### 3.3. Enum

- `taskType`: `agree_disagree | discuss_both_views | advantages_disadvantages |
  causes_solutions | causes_effects | positive_negative | two_part_question |
  other` (kèm `taskNoteVi` khi `other`).
- `function` (chức năng chính của câu trong đoạn):
  `paraphrase | stance | topic_sentence | reason | additional_reason |
  mechanism | specification | example | evidence | consequence | comparison |
  concession | weighing | limitation | additional_aspect |
  wider_significance | clarification | link_back | synthesis | conclusion`.
- `modifiers[]`: `concession | comparison | condition | contrast | addition`
  (chức năng phụ thật của câu, vd topic_sentence + concession).
- `relationToPrev`: `restatement | stance_forecast | reason | mechanism |
  specification | example | evidence | consequence | addition | contrast |
  concession | comparison | weighing | limitation | synthesis | conclusion |
  sequence`.
- `transforms[].type`: `lexical_substitution | voice_change |
  nominalisation | clause_restructure | word_class_change |
  quantifier_preserved | attribution_change | scope_preserved`.
- `nearSynonym.relation`: `substitutable_in_context | narrower | broader |
  related_not_substitutable | register_variant` (kèm `constraintVi` bắt buộc
  trừ trường hợp đầu đã có substitutionTest đạt).

---

## 4. Classifier chức năng: từ mark/section/title, không regex-only

### 4.1. Thứ tự ưu tiên (deterministic, kiểm chứng được)

```
1. overlay.records[key].function            → dùng, nguồn = "overlay"
2. bảng tra chính xác (section, title)      → dùng, nguồn = "table"  (§4.2)
3. không khớp                               → function = "unknown", needsReview = true
```

- `mark` **không** quyết định chức năng: mark là vị trí trong đoạn. Cùng S3 là
  Cơ chế (1.738 record), Minh họa (457), Lý do bổ sung (369); S4 là Cụ thể hóa
  (1.368), Hệ quả (707), Minh họa (573); S1 là paraphrase (intro), topic
  sentence (body), conclusion (conclusion) — chỉ phân biệt được nhờ `section`.
  Mark dùng để: sắp thứ tự câu trong đoạn, kiểm tra tính liên tục
  (S1..Sn không đứt quãng), và phát hiện bất thường (vd mark `Câu kết` của
  guided) đưa vào hàng đợi review.
- `title` tra **chính xác toàn chuỗi** (sau trim), không substring/regex:
  "Khép lập luận" không còn phụ thuộc việc regex có chứa "kết" hay không;
  title lạ/mới → `unknown` + cảnh báo check.js, không đoán.
- `structure` không tham gia phân loại (nó là mẫu mô tả, trùng lặp theo title,
  và từng bị render sai vai ở tab Liên kết).
- Phát hiện từ nối trong `en` (lexicon đóng §4.3, biên từ) chỉ để:
  (a) điền ứng viên `linker` cho biên tập viên xác nhận vào overlay;
  (b) **phát hiện xung đột**: vd function=topic_sentence nhưng câu mở đầu
  *Admittedly/However* → gắn modifier ứng viên + `needsReview`, UI hiện nhãn
  trung tính của function chính và **không** tự đổi frame/linker. Classifier
  không bao giờ ghi đè overlay.
- `unknown` render thế nào: tab 3 hiện câu + ý Việt, ghi "Chưa phân loại chức
  năng câu này", không frame, không cloze/assembly suy diễn; tab 4 hiện quan
  hệ "chưa xác định". Thà trống trung thực hơn dạy sai chức năng cho 22,7%
  corpus như hiện tại.

### 4.2. Bảng tra (section, title) → function

Phủ toàn bộ 20 title quan sát được trong 2025+2026+handwriting:

| section | title | function |
|---|---|---|
| intro | Diễn đạt lại đề | `paraphrase` |
| intro | Lập trường của bài | `stance` |
| body1/body2 | Luận điểm chính | `topic_sentence` |
| body1/body2 | Lý do trực tiếp | `reason` |
| body1/body2 | Lý do bổ sung | `additional_reason` |
| body1/body2 | Cơ chế | `mechanism` |
| body1/body2 | Cụ thể hóa | `specification` |
| body1/body2 | Minh họa | `example` |
| body1/body2 | Bằng chứng | `evidence` |
| body1/body2 | Hệ quả | `consequence` |
| body1/body2 | So sánh | `comparison` |
| body1/body2 | Nhượng bộ (guided) | `concession` |
| body1/body2 | Cân trọng lượng | `weighing` |
| body1/body2 | Giới hạn/điều kiện | `limitation` |
| body1/body2 | Khía cạnh bổ sung | `additional_aspect` |
| body1/body2 | Ý nghĩa rộng hơn | `wider_significance` |
| body1/body2 | Làm rõ ý | `clarification` |
| body1/body2 | Nối về đề bài | `link_back` |
| body1/body2 | Tổng hợp Position C | `synthesis` |
| body1/body2 | evaluation | `weighing` + `needsReview` (title lạ, 1 record) |
| conclusion | Khép lập luận / Kết luận (guided) | `conclusion` |

Cặp (section,title) ngoài bảng (vd Luận điểm chính ở intro) → `unknown` +
review, không suy diễn chéo section. Bảng này là dữ liệu khai báo trong code
mới (một object tra cứu), sửa bảng = sửa một chỗ, có test phủ từng dòng (§10).

Lưu ý giới hạn của tầng "table": title là nhãn biên tập của route, có thể sai
so với câu thật (findings: S4 chứa ví dụ/điều kiện/hệ quả nhưng title cố định
theo slot; topic sentence nhượng bộ mang title Luận điểm chính). Vì vậy
function từ bảng chỉ đủ để **gắn nhãn và chọn loại bài tập**, không đủ để sinh
frame/linker/gần nghĩa — những thứ đó bắt buộc từ overlay. Đây là ranh giới
chính so với logic cũ: regex title từng sinh cả frame + linker + vocab.

### 4.3. Lexicon từ nối (chỉ phát hiện, không gán chức năng)

Danh sách đóng, khớp biên từ, ưu tiên cụm dài nhất, chỉ xét vị trí đầu câu
hoặc sau dấu `;`/`.` trong record hai câu: *admittedly, however, nevertheless,
in contrast, on the other hand, more importantly, furthermore, moreover, in
addition, for example, for instance, as a result, consequently, therefore,
thus, in practice, overall, on balance, in conclusion, this means that, one
reason is that*… Kết quả phát hiện không tự render thành "gợi ý liên kết";
nó chỉ đối chiếu với `overlay.linker`: khớp → highlight span; overlay vắng →
tab 4 ghi "Câu có từ nối *X* (chưa có phân tích quan hệ)" thay vì bịa quan hệ.

---

## 5. Bốn tab viết lại

Khung chung: bộ chọn đoạn (Introduction/Body 1/Body 2/Conclusion) **luôn hiện
ở cả 4 tab**; tab Diễn đạt lại cố định ở Introduction và nói rõ điều đó trên
thẻ (chọn đoạn khác không đổi nội dung tab 1 nhưng cũng không biến mất UI).
Mọi thẻ ghi rõ lớp nội dung: `TRONG CÂU` / `GỢI Ý VIẾT LẠI` / `CHƯA CÓ PHÂN TÍCH`.

### 5.1. Tab 1 — Diễn đạt lại (paraphrase)

Nội dung, theo thứ tự:

1. **Đề gốc** (`topic.question`) và **câu diễn đạt lại** (`intro1.en/vi`)
   cạnh nhau (390px: xếp dọc), highlight các span trong `transforms[]` hai
   phía cùng màu theo từng transform.
2. **Từng phép biến đổi**: `from → to` + `noteVi` (loại biến đổi, cái gì được
   giữ). Đây là nội dung dạy chính; thay cho swaps từ `phrases` và nhãn
   `structure` nội bộ hiện tại.
3. **Checklist giữ nguyên**: chủ thể / lượng từ / mức chắc chắn / phạm vi /
   cả hai vế / yêu cầu đề — từ `preserved{}`, mục `false` hiện cảnh báo đỏ
   kèm ghi chú (paraphrase làm đổi nhiệm vụ phải bị đánh dấu, theo AUDIT.md),
   không giấu.
4. **Lập trường đã chọn** (`intro2`) thẻ riêng, phân biệt ý kiến tác giả với
   phát biểu đề bài; không trộn vào paraphrase.
5. **Cách viết khác**: chỉ từ `alternatives[]` (tối đa 2, ghi rõ nếu còn nữa
   bị cắt — không cắt lặng lẽ như `.slice(0,2)` hiện tại). Vắng overlay →
   không hiện mục này.
6. Thẻ cụm chủ đề (`topicVocab`) với relation/constraint của near-synonym;
   **không** còn danh sách "Cụm gần nghĩa" suy từ `phrases` substring.

Thiếu overlay paraphrase: hiện đề gốc + intro1 + intro2 nguyên văn và dòng
"Chưa có phân tích biến đổi cho đề này" — không swaps, không frame
"The issue of… has attracted attention".

### 5.2. Tab 2 — Từ vựng (vocab)

- Nguồn duy nhất: `overlay.records[].vocab[]` của các câu thuộc đoạn đang
  chọn + thẻ `topicVocab` (nhãn riêng "Cụm theo chủ đề", không giả vờ là
  trong câu nếu không attested ở đoạn này).
- Mỗi thẻ: term (highlight trong câu ví dụ theo span), IPA BrE, từ loại,
  nghĩa Việt, collocation, câu chứa nó (`en` + `vi`), near-synonym kèm
  `relation` + `constraintVi` + câu thử thay nếu có. Gần nghĩa
  `related_not_substitutable` phải hiện cảnh báo "không thay trực tiếp".
- **Không dedupe mất thẻ**: cùng term xuất hiện ở nhiều câu → một thẻ, liệt
  kê mọi occurrence (mark + câu) trong đoạn; câu thứ hai không bị đẩy xuống
  fallback như logic `seen` hiện tại.
- Discourse marker (`for example`, `as a result`…) không phải thẻ từ vựng;
  chúng thuộc tab 4. (Hiện tại 233/333 lượt khớp phrases là "for example"
  dạy như vocab.)
- Câu chưa có overlay vocab: hiện `words` cue **đã validate verbatim + biên
  từ** (§6.1) dưới nhãn "Cụm trong câu — chưa có IPA/nghĩa đã kiểm chứng";
  cue không verbatim bị loại và đếm vào báo cáo coverage, không hiện.
  Tuyệt đối không hiện pattern word (`one key point`…) ở tab này.
- `rewriteSuggestion` nếu có: khối riêng cuối tab, nhãn GỢI Ý VIẾT LẠI, kèm
  điều kiện dùng; không trộn vào danh sách vocab trong câu.

### 5.3. Tab 3 — Cấu trúc câu + ghép câu (structure + assembly)

Mỗi câu trong đoạn một thẻ:

1. Nhãn chức năng (function + modifiers, tiếng Việt) + `mark · title` gốc.
2. Ý Việt (`idea` nếu khác `vi`, ngược lại chỉ `vi` — không in trùng hai dòng).
3. **Frame của chính câu** (`overlay.frame`) với slot có type; thiếu overlay
   → không frame, ghi chưa có phân tích. Không frame pattern chung theo title.
4. **Cloze** (§6) nếu `overlay.cloze` có span an toàn; câu minh họa đầy đủ
   **ẩn sau nút "Xem câu minh họa"** và mặc định đóng khi đang làm cloze/
   assembly (chống chép đáp án như hiện tại).
5. **Ghép câu** (§7) từ `overlay.assembly`; thiếu overlay → không bài ghép
   suy diễn từ chia đều số từ.

Thứ tự học trong thẻ: frame → cloze → assembly → xem câu minh họa. Hoàn thành
một bài không tự mở đáp án của bài còn lại.

### 5.4. Tab 4 — Liên kết lập luận (linking)

- Chuỗi đầy đủ theo thứ tự bài viết: `intro1 → intro2 → body1(S1..Sn) →
  body2(S1..Sn) → conclusion`, bất kể đoạn đang chọn; đoạn đang chọn được
  highlight, các đoạn khác thu gọn nhưng vẫn thấy nút nối qua đoạn. `prev`
  của câu đầu Body 1 là `intro2`, của Body 2 là câu cuối Body 1, của
  Conclusion là câu cuối Body 2 **cộng** thẻ tổng hợp tham chiếu cả hai body
  (conclusion không chỉ nối một thân bài).
- Mỗi nút nối hiển thị: quan hệ (`relationToPrev`, tiếng Việt) + bằng chứng
  trong câu: `linker` span highlight, `reference[]` (đại từ/lặp từ khoá),
  hoặc khẳng định tường minh "Không có từ nối — liên kết bằng …" khi
  `linker: null`. Thiếu overlay: hiện hai câu kề nhau + từ nối phát hiện
  được theo §4.3 (nhãn chưa phân tích), không gợi ý linker suy từ title.
- `structure` không còn hiển thị như quan hệ lập luận. `idea` chỉ hiện khi
  khác `vi`.
- Gợi ý viết lại liên kết (vd thêm *However* khi quan hệ tương phản chưa có
  từ nối) chỉ từ `rewriteSuggestion`, nhãn riêng + điều kiện; không bao giờ
  trình bày như từ nối đang có trong câu.

### 5.5. Suy giảm khi thiếu overlay (ma trận bắt buộc)

| Tab | Có overlay | Thiếu overlay |
|---|---|---|
| 1 | transforms + checklist + alternatives | đề + intro1/intro2 nguyên văn + thông báo chưa phân tích |
| 2 | thẻ vocab đầy đủ IPA/nghĩa/relation | cue `words` verbatim đã validate, nhãn chưa kiểm chứng |
| 3 | frame + cloze + assembly | nhãn chức năng từ bảng §4.2 + câu/ý; không frame/bài tập |
| 4 | quan hệ + linker/reference highlight | chuỗi câu kề nhau + từ nối phát hiện (§4.3), quan hệ "chưa xác định" |

Không ô nào trong cột phải được phép chứa nội dung từ `phrases`/`patterns`/
`equivalents` cũ. Ba bảng đó bị xoá khỏi logic render trong bản viết lại
(chỉ còn lexicon §4.3 cho phát hiện).

---

## 6. Cloze an toàn

### 6.1. Điều kiện span an toàn (validate lúc check, không lúc render)

Span cloze (và mọi span vocab/linker/cue) hợp lệ khi đồng thời:

1. `en.slice(start,end) === text` (offset đúng tuyệt đối).
2. **Biên từ hai phía**: ký tự ngay trước `start` và ngay sau `end` không
   phải chữ/số/dấu gạch nối nội từ. Cấm các ca audit đã bắt:
   `affordable housing` trong `unaffordable housing` → `un[…]` (đổi nghĩa phủ
   định); `pedestrian zone` trong `zones` → `[…]s`; `routinely speed` trong
   `speeds`; `environmental footprint` trong `footprints`.
3. Span không chứa dấu câu cuối câu, không cắt giữa cụm cố định đã khai báo
   trong vocab của cùng record (không chồng lấn span vocab trừ khi cloze
   target chính là vocab đó và khai báo rõ).
4. `text` không phải mảnh cụt kiểu cue cũ (`handwriting still supports fine`,
   `other regulated professionals cannot`) — cloze target thuộc một trong
   `linker | verb_pattern | collocation_head | preposition`, tức che **yếu tố
   cấu trúc** đang dạy, không che NP chủ đề đầu tiên tìm thấy.

Cue `words` dùng cho suy giảm tab 2 cũng phải qua điều kiện 1–2 (tìm mọi vị
trí khớp biên từ, không `indexOf` substring đầu tiên); cue khớp nhiều vị trí
→ hiện tất cả occurrence hoặc bỏ cue kèm đếm coverage, không chọn bừa vị trí
đầu.

### 6.2. Chấm cloze

- Đáp án chấp nhận = `cloze.answers[]` (biên tập viên đã thử từng đáp án trong
  câu). Chuẩn hoá khi so: trim, gộp khoảng trắng, không phân biệt hoa/thường
  đầu câu, bỏ dấu chấm cuối nếu học viên gõ thừa. Không fuzzy-match, không
  chấp nhận đáp án ngoài danh sách rồi báo đúng.
- Sai → gợi ý theo `hintVi`, cho thử lại; nút "Xem đáp án" hiện `text` gốc +
  vì sao các đáp án khác trong danh sách cũng đúng. Không hiện câu minh họa
  đầy đủ trước khi học viên thử hoặc bấm xem đáp án.
- Độ dài ô trống cố định (không lộ độ dài đáp án), `aria-label` mô tả vị trí
  trống theo chức năng ("chỗ trống: động từ đi với that-clause").

---

## 7. Assembly: chunk ngữ nghĩa + nhận trật tự thay thế

### 7.1. Chunking

- Chunk do overlay khai báo theo **thành phần ngữ nghĩa/cú pháp**: mệnh đề
  chính, mệnh đề phụ (nhượng bộ/điều kiện/quan hệ), NP chủ ngữ, VP, PP,
  trạng từ nối, cụm ví dụ… Cấm cắt giữa NP/PP, cấm cắt qua ranh giới câu:
  record hai câu (282 record) hoặc tách thành hai bài assembly riêng theo
  từng câu, hoặc `assembly: null` kèm lý do — không ghép hai câu thành một
  bài như hiện tại.
- 3–6 chunk/bài; câu dài (tối đa 57 từ) chunk dài là bình thường, UI phải
  chứa được (§8) thay vì cắt nhỏ máy móc cho đủ 4 mảnh.
- Mỗi chunk: `id` ổn định trong record, `role`, `text` nguyên văn (validate:
  nối các chunk theo một thứ tự hợp lệ phải tái tạo `en` sau chuẩn hoá dấu
  câu/hoa thường khai báo ở `movable`).

### 7.2. Chấm theo ràng buộc, không theo chuỗi gốc

- `precedence[]`: các cặp thứ tự bắt buộc (vd chủ ngữ trước động từ, động từ
  trước tân ngữ/mệnh đề that). Thứ tự học viên chọn đúng khi thoả **mọi** cặp
  precedence — mọi hoán vị thoả ràng buộc đều được nhận, kể cả khác thứ tự
  gốc.
- `movable[]`: nhóm chunk đổi vị trí được về mặt ngữ pháp (trạng từ nối đầu/
  cuối câu, mệnh đề nhượng bộ trước/sau mệnh đề chính…), mỗi vị trí kèm biến
  thể trình bày: hoa/thường đầu câu, dấu phẩy. Render câu đã ghép theo biến
  thể của vị trí thực tế, không ép học viên nhớ dấu câu của bản gốc.
- `equivalent[]`: chunk giống hệt nhau hoán đổi cho nhau không tính sai
  (chấm theo id có xét tương đương, không theo chuỗi text).
- Phản hồi sai chỉ ra **ràng buộc bị vi phạm** bằng tiếng Việt ("Mệnh đề
  nhượng bộ có thể đứng trước hoặc sau, nhưng chủ ngữ phải đứng trước động
  từ chính"), không chỉ "Thử lại theo câu minh họa". Đúng theo trật tự khác
  gốc → xác nhận "Đúng — trật tự này cũng tự nhiên" và hiện cả hai cách.
- Xáo trộn: ngẫu nhiên có seed theo record (tái hiện được khi test), đảm bảo
  không trùng một thứ tự hợp lệ, không rotation cố định. Nút "Làm lại" xáo
  lại; chọn chunk xong có thể gỡ ra (không khoá cứng như `disabled` hiện tại
  khiến sai một bước phải làm lại từ đầu — cho phép tháo chunk cuối hoặc
  kéo-thả/bấm để trả về khay).
- Câu minh họa ẩn trong lúc làm (§5.3); `aria-live` thông báo kết quả từng
  bước và khi hoàn thành.

---

## 8. UI 390 / 1440 và trạng thái

### 8.1. Layout

- Giữ container query theo chiều rộng lab (không theo viewport) để đúng cả khi
  nhúng dialog production lẫn `index.html` độc lập. Mốc kiểm chứng bắt buộc:
  **390px** (lab ≈358px trong trang audit) và **1440px** (lab tối đa 980px).
- 390px: tab 2×2, thẻ 1 cột, sheet padding 12px; strip tiêu đề + bộ chọn đoạn
  xếp dọc, tiêu đề dài nhất (75 ký tự) không đẩy select tràn; nút chunk
  `max-width:100%`, text chunk dài xuống dòng trong nút; không cuộn ngang ở
  bất kỳ tab nào, kể cả IPA dài và chunk 15 từ.
- 1440px: tab một hàng, lưới thẻ 2 cột (tab 1: đề/paraphrase hai cột; tab 2:
  thẻ vocab hai cột; tab 3/4: một cột đọc dọc theo chuỗi — không chia cột làm
  đứt thứ tự câu).
- Touch target ≥44px mọi nút/select; tương phản giữ palette hiện tại (đã đạt
  WCAG AA theo audit: `.vi` 5,74:1, `.tag` 6,81:1, tab 12,72:1).
- `lang="en"` cho mọi thẻ EN/IPA; trang `lang="vi"`. IPA không bị screen
  reader đọc theo giọng Việt.

### 8.2. Semantics và bàn phím

- Tab đúng chuẩn: `role=tablist/tab/tabpanel`, `aria-selected`, mũi tên
  trái/phải + Home/End, focus-visible rõ. Thay `aria-pressed` toggle hiện tại.
- Đổi tab/đoạn **không** cuộn dialog về đầu một cách vô điều kiện: chỉ đưa
  tiêu đề panel vào tầm nhìn khi panel ngoài viewport; giữ vị trí đọc khi đổi
  route trong cùng tab.
- Feedback cloze/assembly qua `aria-live="polite"`; lỗi tải dữ liệu qua
  `role="alert"`.

### 8.3. Trạng thái và điều hướng (`index.html`)

- Trạng thái đầy đủ: năm, đề, lập trường, route Body 1, route Body 2, **tab,
  đoạn** — tất cả vào hash để link chia sẻ tái hiện đúng màn hình (khắc phục
  ghi chú README hiện tại "ghi riêng tab và đoạn"). Hash cũ 5 thành phần vẫn
  đọc được (tab/đoạn mặc định), hash mới thêm 2 thành phần cuối.
- Đổi Năm/Đề/Lập trường/Body **giữ nguyên tab và đoạn** đang xem; route đang
  chọn còn tồn tại ở lập trường mới thì giữ, mất thì về route đầu **kèm thông
  báo** trên UI, không lặng lẽ reset về tab Diễn đạt lại như hiện tại.
- Nhãn select tiếng Việt + mã: vd "2025 · de1 — International News…",
  lập trường hiển thị nhãn Việt (Đồng ý phần lớn / Quan điểm A mạnh hơn /
  Tích hợp…) kèm mã gốc trong ngoặc cho audit; route "Chính / Thay thế…".
  Bảng nhãn là dữ liệu khai báo; mã lạ → hiện mã gốc, không crash.
- Guard mọi điểm vào: fetch lỗi, năm/đề/stance trong hash không tồn tại,
  topic thiếu trong lab-topics/overlay → thông báo lỗi tiếng Việt + lựa chọn
  mặc định hợp lệ, không trắng trang, không destructure `undefined`.
- Nút Đóng chỉ hiện khi nhúng dialog (giữ hành vi `gw-lab` hiện tại).

---

## 9. Pilot: phạm vi và tiêu chí qua cổng

Pilot triển khai spec này trên tập đề nhỏ nhưng phủ đủ ca khó, trước khi biên
tập overlay toàn corpus:

- **Tập pilot** (chọn theo tiêu chí, chốt danh sách trong PR pilot): tối thiểu
  6 đề gồm (a) 2026 de1 cả hai mẫu guided positive/negative, (b) một đề
  discuss-both-views có topic sentence nhượng bộ, (c) một đề
  advantages/disadvantages có weighing + conclusion hai câu, (d) một đề có
  record hai câu và câu ≥40 từ, (e) một đề 2025 có `words` rỗng hàng loạt,
  (f) một đề integrated/view_a_stronger. Overlay pilot phủ 100% record của
  các stance được chọn trong tập này.
- **Qua cổng pilot** khi: mọi test §10 xanh trên tập pilot; screenshot thật
  390/1440 cả 4 tab (audit trước chưa chụp được — bắt buộc lần này); mẫu
  semantic độc lập trên tập pilot không còn lỗi dạy sai chức năng/gần nghĩa
  không thay thế được; coverage report (§10.4) xuất được cho toàn corpus để
  ước lượng khối lượng biên tập overlay còn lại.
- Rollout toàn corpus là quyết định riêng sau pilot; spec này không tự cho
  phép merge/deploy.

---

## 10. Tests

### 10.1. `check.js` mở rộng (validate dữ liệu + overlay)

Giữ các assert đếm hiện tại (270 topic, 283/336 stance, 1.407/1.368 nhánh),
thêm:

1. Mọi khoá overlay `topics/stances/records` tồn tại trong dữ liệu gốc theo
   đúng ID §2; khoá thừa → fail.
2. Mọi span: offset trong biên, `slice === text`, biên từ hai phía (§6.1).
3. Enum hợp lệ cho `taskType/function/modifiers/relationToPrev/transforms/
   relation/target`; `function` overlay khớp hoặc ghi đè có chủ đích so với
   bảng §4.2 (lệch → cảnh báo review, không fail cứng, nhưng phải đếm).
4. `nearSynonym` substitutable ⇒ có `substitutionTest`; relation khác ⇒ có
   `constraintVi`. IPA overlay không chứa ký tự hệ eSpeak cũ (ɐ, ɛ thay e…)
   theo danh sách cấm khai báo.
5. Cloze: `answers` chứa `span.text` (sau chuẩn hoá), mọi answer khác
   `text`; target thuộc enum.
6. Assembly: chunk id duy nhất; precedence không chu trình; tồn tại ít nhất
   một thứ tự thoả ràng buộc tái tạo được `en`; movable/equivalent tham chiếu
   id tồn tại.
7. Classifier: mọi (section,title) trong corpus hoặc có trong bảng §4.2 hoặc
   bị liệt kê tường minh là `unknown` kèm số lượng — title mới xuất hiện →
   fail để buộc cập nhật bảng, không rơi fallback lặng lẽ.
8. `words` cue: đếm cue rỗng/không verbatim/không biên từ theo năm, in báo
   cáo; ngưỡng fail chỉ áp cho record đã có overlay (record chưa biên tập
   được phép thiếu, nhưng phải thấy số).

### 10.2. Unit test logic

- Classifier: từng dòng bảng §4.2; ca xung đột Admittedly + Luận điểm chính;
  title lạ → unknown; mark không đổi function (S3 Cơ chế vs S3 Minh họa).
- Cloze chấm: đáp án thay thế được nhận; hoa/thường, khoảng trắng, dấu chấm
  thừa; đáp án ngoài danh sách bị từ chối; bốn ca biên từ §6.1 bị validate
  loại từ đầu.
- Assembly chấm: mọi hoán vị thoả precedence được nhận (sinh hoán vị cho bài
  mẫu), hoán vị vi phạm từng cặp bị từ chối kèm đúng thông điệp ràng buộc;
  movable đầu/cuối câu với biến thể dấu câu; chunk equivalent hoán đổi;
  xáo trộn seed cố định không ra thứ tự hợp lệ, không phải rotation.
- Suy giảm: record không overlay render đúng ma trận §5.5; khẳng định âm:
  output không chứa `One key point is that`, `has attracted attention`,
  `public transit` từ logic cũ trong mọi trạng thái thiếu dữ liệu.

### 10.3. UI test

- Screenshot + kiểm tràn ngang ở 390 và 1440, cả 4 tab, tập pilot, gồm tiêu
  đề dài nhất và câu dài nhất; dialog nhúng và trang độc lập.
- Bàn phím: Tab vào tablist, mũi tên/Home/End chuyển tab, Enter/Space chọn
  chunk, gỡ chunk, làm lại; focus không mất khi vẽ lại.
- Trạng thái: đổi route giữ tab/đoạn; hash 7 thành phần tái hiện màn hình;
  hash cũ 5 thành phần vẫn mở; hash sai → thông báo + mặc định, không trắng.
- `lang="en"` trên thẻ EN/IPA; aria-live phát feedback cloze/assembly.

### 10.4. Coverage report + cổng semantic

- Báo cáo coverage theo năm/tab: % record có overlay đầy đủ / suy giảm /
  unknown function; % câu tab 2 có vocab attested; % nút nối tab 4 có quan
  hệ đã phân tích; số cloze/assembly khả dụng. Con số này thay cho khẳng
  định "đủ 4 tab" chung chung.
- Trước merge/deploy: audit semantic độc lập trên mẫu phân tầng (theo bài học
  ba bank trước: validate cấu trúc xanh không chứng minh đúng nghĩa) — kiểm
  function/relation/gần nghĩa/frame đúng với câu thật, không chỉ đúng schema.
- Hồi quy số học so với hiện trạng: fallback frame chung 3.629 → 0; thẻ vocab
  không attested → 0; nút nối qua đoạn bị đứt (đầu Body 1/Body 2) → 0;
  assembly nhận trật tự thay thế đã khai báo 100%.

---

## 11. Truy vết findings → spec

| Cụm findings tab-logic (147 dòng) | Mục spec xử lý |
|---|---|
| Pattern regex title, fallback One key point 3.629 câu, Khép lập luận/nhượng bộ không tới rule | §4 classifier bảng chính xác + overlay; §1.2.3 |
| Vocab dạy pattern word không trong câu, dedupe `seen`, marker dạy như vocab | §5.2 attested-only, occurrence list, marker sang tab 4 |
| Gần nghĩa không thay thế được, không điều kiện (equivalents + phrases) | §3.2 relation + substitutionTest bắt buộc |
| Paraphrase swaps hiếm/sai, alternatives không tồn tại, nhãn nội bộ, select ẩn | §5.1 transforms + preserved checklist + suy giảm |
| Cloze che cue đầu/cắt giữa từ/cụt cụm, đáp án hiện sẵn | §6 span an toàn + target cấu trúc + ẩn minh họa |
| Assembly cắt theo số từ, rotation, chỉ nhận thứ tự gốc | §7 chunk ngữ nghĩa + partial order + movable/equivalent |
| Linking đứt đầu Body 1/2, linker suy từ title, structure giả quan hệ, vi=idea | §5.4 chuỗi đầy đủ + linker/reference thật |
| Cue `words` rỗng/không verbatim bị bỏ lặng lẽ | §5.2 validate + §10.1.8 đếm coverage |
| UI mất trạng thái, hash thiếu tab/đoạn, toggle thay tablist, cuộn về đầu, nhãn snake_case, trắng trang khi hash sai, thiếu lang, target 40px | §8 |
| check.js chỉ đếm cấu trúc | §10.1 validate overlay/span/enum/classifier |

## 12. Câu hỏi mở cho Owner (không chặn pilot)

1. Overlay biên tập theo stance-route đầy đủ (15.994 record) hay theo câu duy
   nhất rồi map sang các route dùng chung câu? Spec hỗ trợ cả hai (khoá theo
   record; dedupe là việc của pipeline biên tập), nhưng khối lượng khác nhau
   lớn — cần chốt trước rollout, pilot làm theo record.
2. `alternatives` paraphrase: tối đa 2 như spec, hay nhiều hơn khi dữ liệu có?
3. Audio phát âm cho vocab topic: ngoài phạm vi spec này; nếu muốn, overlay
   cần thêm field audio riêng, không suy từ IPA.
4. Nhãn tiếng Việt cho stance/route (§8.3) cần Owner duyệt bảng nhãn trước khi
   hiện cho học viên; pilot hiện kèm mã gốc để audit đối chiếu.
