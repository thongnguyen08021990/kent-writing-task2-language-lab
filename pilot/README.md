# IPA pilot — first 20 entries of lab-topics.js (2025-de1 … 2025-de20)

Output: `ipa-pilot.csv` (20 rows; columns key, phrase, old, new, alt, old_alt,
new_alt, relation, condition, source_urls, verified). No shared files edited.

## Convention used

- British (Cambridge UK first, Oxford BrE as cross-check/fallback), matching the
  existing display format: no syllable dots, no slashes.
- Lexical stress kept on each content word; weak forms for unstressed function
  words in the phrase (a /ə/, for /fə/, of /əv/, to /tə/).
- Where Cambridge has a phrase entry, its phrase stress wins
  (home schooling /ˌhəʊm ˈskuːlɪŋ/).
- `verified`: `yes` = every content word checked against a Cambridge/Oxford UK
  entry; `yes-phrase-entry` = the phrase itself is a dictionary entry;
  `yes-composed` = no headword for the compound/phrase, IPA composed from
  verified parts (see gaps).

## What the pilot found (40 IPA strings)

- 32/40 strings change, but most changes are symbol-set normalisation of the
  eSpeak output to the Cambridge/Oxford set: ɐ→ə, ɛ→e, a→æ
  (e.g. traditional, domestic, financial, effective).
- Substantive errors (wrong vowel/stress, would teach a wrong pronunciation):
  increase sales verb stress (ˈɪŋkriːs → ɪnˈkriːs; old form is the noun),
  curriculum (kʌrˈɪkjʊləm → kəˈrɪkjələm), activity (aktˈɪvɪti → ækˈtɪvəti),
  education (ɛdʒuːkˈeɪʃən → edʒʊˈkeɪʃən), experience (ɛkspˈiərɪəns →
  ɪkˈspɪəriəns), senior (ˈsiːnjə → ˈsiːniə), bodily (ˈbɒdili → ˈbɒdəli),
  internet-based (ˈɪntənˌɛtbˈeɪst → ˈɪntənet ˌbeɪst), home schooling stress,
  spurious secondary stress (sponsorship, leadership, exercise, neighbourhood),
  strong forms where weak forms belong (for, of, to).
- 8/40 strings were already correct as written (e.g. household goods/waste,
  keep all earnings, boost sales, public art, online learning).
- Relation: none of the 20 alt phrases is a free substitute. Every pair needs
  its `condition` (narrower/broader/register/countability/evaluative shift);
  the riskiest are domestic products (home vs in-country ambiguity),
  bodily exercise (narrower + less idiomatic), places to exercise (vague gloss,
  loses facilities), traits of effective leaders (presupposes effectiveness).

## Scaling method for the full 540 strings (270 entries × 2)

IPA lookup cost scales with unique word types, not with 540 strings:

1. Parse lab-topics.js as text (do not execute it); extract all 540 strings and
   tokenise. Dedupe by (word, part of speech, sense): entries repeat across
   years (e.g. free housing, online learning, public libraries) and words
   repeat across phrases (household, domestic, education, leaders in this
   pilot alone), so unique lookups are far fewer than token count.
2. Build a cached lexicon table: type → Cambridge UK IPA + source URL
   (Oxford BrE fallback), one row per unique type. Generate each phrase IPA
   from the lexicon so all 540 strings are reproducible and auditable.
3. Apply written composition rules, not per-phrase improvisation: plural /
   possessive -s allomorphs (/s/, /z/, /ɪz/), -ing/-ed endings, weak forms
   (a, of, to, for, and), compound stress, phrase-entry stress where a
   dictionary phrase entry exists.
4. Human-review queue only for: heteronyms whose IPA depends on POS/sense
   (increase noun/verb in this pilot; expect subject, record, present,
   content, produce, etc. in the full set), compounds with no headword,
   accepted-variant choices, and every relation/condition judgement
   (270 judgements — this, not IPA lookup, is the main cost).
5. Diff old vs new and classify each change as symbol normalisation vs
   substantive; only substantive changes and relation conditions need
   sign-off. Then stratified semantic sample of the finished set before
   merge, per house audit practice.

## Dictionary coverage gaps (pilot evidence)

- No direct headword/phrase entry used for the compounds long-established,
  job-specific, internet-based: composed from verified parts, compound stress
  by analogy with similar -based/-specific compounds — flag `yes-composed`,
  do not present as dictionary-verified phrase stress.
- Collocations such as sports facilities, leadership qualities, household
  goods are not phrase entries: word-by-word composition, phrase-level stress
  is editorial, not sourced.
- top decision makers: only singular decision-maker is the entry; plural
  composed. home schooling is a genuine phrase entry (the exception).
- Headword entries give citation/strong forms; weak forms and connected-speech
  linking are not in the entries and must come from the composition rules.
  Linking/intrusion is out of scope unless the UI explicitly teaches it.
- Accepted variants exist and must not be marked wrong: e.g. subject
  /ˈsʌbdʒɪkt/ ~ /ˈsʌbdʒekt/, activity final /-əti/ (Oxford) ~ /-ɪti/,
  education /ˌedʒʊˈkeɪʃən/ ~ /ˌedʒəˈkeɪʃən/. Record the chosen variant in
  the lexicon so the full set stays consistent.
