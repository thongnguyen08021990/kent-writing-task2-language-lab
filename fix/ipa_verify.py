#!/usr/bin/env python3
"""Page-by-page IPA verification for the 217 formerly `url-recorded`
topic-pair entries in ipa-sources.csv (259 IPA findings).

For every target entry this fetches each recorded Cambridge Dictionary
(UK) source page, parses the UK IPA of the relevant headword/POS, and
checks every IPA token of lab-topics.js (phrase + near-synonym), of
academic-v2.json topic_pair_correction, and of tab2_vocabulary[0] where
it duplicates the topic phrase.  Tokens whose lab form follows Oxford
Learner's Dictionaries (BrE) rather than Cambridge (e.g. surveillance
/sɜːˈveɪləns/, attitude /ˈætɪtjuːd/) are checked against the Oxford
page instead; the Oxford URL is then recorded in ipa-sources.csv.

Inflected forms are composed from the dictionary base form with the
regular BrE rules (plural/possessive -s/-z/-ɪz, -ing, -ed, comparative
-ə including ŋɡə, superlative, -ly); weak forms of function words and
optional-schwa / syllabic-consonant variants are accepted as dictionary
variants.  Anything matching neither dictionary is reported.

Usage:
    python3 fix/ipa_verify.py [--cache DIR] [--apply]

Without --apply it only verifies and prints mismatches.  With --apply
it additionally: fixes the token corrections below (each one matches
neither Cambridge nor Oxford), fills empty / copy-pasted
near_synonym_ipa_br values in topic_pair_correction, converts
topic_pair_pending to topic_pair_correction with the verified IPA,
flips ipa-sources.csv verified/verification_status, and writes
ipa-verification-evidence.csv (one row per checked token).
resolution.csv is never touched.
"""
import argparse
import csv
import html as html_lib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

WEAK = {"a": ["ə"], "an": ["ən"], "the": ["ðə", "ði"], "of": ["əv"],
        "to": ["tə"], "for": ["fə"], "from": ["frəm"], "in": ["ɪn"],
        "on": ["ɒn"], "with": ["wɪð", "wɪθ"], "by": ["baɪ"],
        "at": ["ət", "æt"], "and": ["ənd", "ən"], "as": ["əz"]}
EXTRA = {"goods": "good", "younger": "young", "deterring": "deter",
         "having": "have", "using": "use", "overseas": "oversea",
         "children": "child", "children's": "child", "country's": "country",
         "people": "person", "lowest": "low"}
# Words whose lab IPA is the Oxford Learner's BrE form where Cambridge
# differs; value is the Oxford headword slug to fetch.
OX_BASE = {
    "subject": "subject", "deterring": "deter", "museum": "museum",
    "object": "object", "objects": "object", "surveillance": "surveillance",
    "electronic": "electronic", "nutritionally": "nutritionally",
    "varied": "varied", "aptitude": "aptitude", "reduce": "reduce",
    "environmental": "environmental", "environment": "environment",
    "responsibility": "responsibility", "subsidies": "subsidy",
    "recycling": "recycle", "recycled": "recycle", "tuition": "tuition",
    "attitude": "attitude", "resources": "resource", "beyond": "beyond",
    "opportunities": "opportunity", "competitive": "competitive",
    "aspirations": "aspiration", "adaptation": "adaptation",
    "business": "business", "excessive": "excessive", "density": "density",
    "artefacts": "artefact", "vehicle": "vehicle", "vehicles": "vehicle",
    "emissions": "emission", "ideal": "ideal", "produced": "produce",
    "interaction": "interaction", "cooperation": "cooperation",
    "uplifting": "uplifting", "handwriting": "handwriting",
    "positive": "positive", "charitable": "charitable", "video": "video",
    "foreign": "foreign", "parenthood": "parenthood",
}
# Token corrections: form matching neither Cambridge UK nor Oxford BrE
# -> dictionary form.  Applied to lab-topics.js, ipa-sources.csv
# (new/new_alt) and every occurrence in academic-v2.json IPA fields.
TOKEN_CORRECTIONS = {
    "dɪˈterɪŋ": "dɪˈtɜːrɪŋ",          # deterring: deter /dɪˈtɜː(r)/
    "rɪˈsaɪklɪŋ": "ˌriːˈsaɪklɪŋ",      # recycling
    "rɪˈsaɪkəld": "ˌriːˈsaɪkəld",      # recycled
    "aɪˈdɪəl": "aɪˈdiːəl",             # ideal
    "aɪˈdɪəlz": "aɪˈdiːəlz",           # ideals
    "aɪˈdɪəlaɪzd": "aɪˈdiːəlaɪzd",     # idealized
    "ˈpɒzɪtɪv": "ˈpɒzətɪv",            # positive
    "ˈtʃærɪtəbəl": "ˈtʃærətəbəl",      # charitable
    "ˈvɪdɪəʊ": "ˈvɪdiəʊ",              # video
    "ˈfɒrɪn": "ˈfɒrən",                # foreign
    "ˈpeərənhʊd": "ˈpeərənthʊd",      # parenthood (missing /t/)
    "ˈpeərənt": "ˈpeərənthʊd",         # tab2 split "ˈpeərənt hʊd" handled below
    "ˈɪmpɔːtɪd": "ɪmˈpɔːtɪd",          # imported (verb stress)
    "riːˈsaɪklɪŋ": "ˌriːˈsaɪklɪŋ",     # tab2 recycling, secondary stress
}
# topic_pair_correction near_synonym_ipa_br values that were empty or
# copy-pasted from the lab alt phrase; composed from dictionary forms.
NEAR_IPA_FIXES = {
    "2025-de61": "/ˈdʒɒbləsnəs/",                       # joblessness
    "2025-de62": "/ɪksˈtʃeɪndʒ əv ˌɪnfəˈmeɪʃən/",       # exchange of information
    "2025-de63": "/ˈtaɪm ˈspent ˈwɒtʃɪŋ ˈtelɪvɪʒən/",   # time spent watching television
    "2025-de64": "/ˈeɪd frəm ˈtʃærətiz/",               # aid from charities
    "2025-de66": "/ən ˌækəˈdemɪk ˌkwɒlɪfɪˈkeɪʃən/",     # an academic qualification
    "2025-de67": "/prəˈtekʃən əv ˈwaɪld ˈænɪməlz/",     # protection of wild animals
    "2025-de68": "/rɪˈtɜːnɪŋ tə ˈkraɪm/",               # returning to crime
    "2025-de69": "/ðə ˈdjuːtiz əv ˈpeərənts/",          # the duties of parents
    "2025-de72": "/ˈfeɪməs ˈpɜːsən/",                   # famous person
    "2025-de73": "/ˈkɒpi ˈʌðə ˈpiːpəl/",                # copy other people
    "2025-de74": "/ˈdraɪv tə səkˈsiːd/",                # drive to succeed
    "2025-de75": "/ˈsmɔːl ˈtiːtʃɪŋ ˈɡruːps/",           # small teaching groups
    "2025-de80": "/ˈfreʃˌwɔːtə/",                       # freshwater (was water use IPA)
    "2025-de87": "/ˈwɜːkɪŋ frəm ˈhəʊm/",                # working from home (was working away...)
    "2025-de89": "/ˈmæs ˈtrænzɪt/",                     # mass transit (was building new roads IPA)
}
EXTRA_CAMBRIDGE_SLUGS = [
    "deter", "have", "use", "good", "young", "a", "an", "the", "of", "to",
    "in", "for", "from", "on", "with", "by", "at", "and", "as", "after",
    "among", "another", "apart", "away", "between", "beyond", "everyone",
    "few", "others", "out", "those", "towards", "very", "within", "fresh",
    "freshwater", "low", "mass", "person", "television", "transit", "view",
    "watch", "charity", "home", "exchange", "aid", "wild", "famous",
    "drive", "succeed", "joblessness",
]

# ---------------------------------------------------------------- fetch
class Fetcher:
    def __init__(self, cache_dir):
        self.cache_dir = cache_dir
        os.makedirs(os.path.join(cache_dir, "cambridge"), exist_ok=True)
        os.makedirs(os.path.join(cache_dir, "oxford"), exist_ok=True)

    def _path(self, source, slug):
        return os.path.join(self.cache_dir, source, slug + ".html")

    def fetch(self, source, slug):
        path = self._path(source, slug)
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            return path
        if source == "cambridge":
            url = f"https://dictionary.cambridge.org/dictionary/english/{slug}"
        else:
            url = f"https://www.oxfordlearnersdictionaries.com/definition/english/{slug}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    url, headers={"User-Agent": UA, "Accept-Language": "en-GB"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data, final, status = resp.read(), resp.geturl(), resp.status
                with open(path, "wb") as fh:
                    fh.write(data)
                with open(path + ".json", "w") as fh:
                    json.dump({"url": url, "final": final, "status": status}, fh)
                time.sleep(0.3)
                return path
            except urllib.error.HTTPError as err:
                if err.code in (403, 429) and attempt < 2:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        return path

    def fetch_many(self, source, slugs):
        slugs = sorted(set(slugs))
        missing = [s for s in slugs
                   if not (os.path.exists(self._path(source, s))
                           and os.path.getsize(self._path(source, s)) > 1000)]
        if missing:
            print(f"fetching {len(missing)} {source} pages "
                  f"({len(slugs) - len(missing)} cached)")
            with ThreadPoolExecutor(max_workers=4) as pool:
                futures = {pool.submit(self.fetch, source, s): s for s in missing}
                for fut in as_completed(futures):
                    fut.result()  # raise on failure: no silent gaps
        return slugs

    def final_url(self, source, slug):
        meta = self._path(source, slug) + ".json"
        if os.path.exists(meta):
            return json.load(open(meta)).get("final", "")
        if source == "cambridge":
            return f"https://dictionary.cambridge.org/dictionary/english/{slug}"
        return f"https://www.oxfordlearnersdictionaries.com/definition/english/{slug}"

# ---------------------------------------------------------------- parse
def parse_cambridge(path):
    """UK IPA events from the main English entry (before American/Business)."""
    if not os.path.exists(path):
        return {"events": [], "xref": None}
    text = open(path, encoding="utf-8", errors="ignore").read()
    cut = len(text)
    for marker in ("| American Dictionary", "| Business English", "Examples of "):
        idx = text.find(marker)
        if idx > 0:
            cut = min(cut, idx)
    main = text[:cut]
    events, hw, pos, infl = [], None, None, None
    pat = re.compile(
        r'<span class="hw dhw">([^<]+)</span>'
        r'|<span class="pos dpos"[^>]*>([^<]+)</span>'
        r'|<(?:span|b) class="inf dinf"[^>]*>([^<]+)</(?:span|b)>'
        r'|<span class="(uk|us) dpron-i[^"]*">.*?<span class="ipa[^"]*">(.*?)</span>/',
        re.S)
    for m in pat.finditer(main):
        if m.group(1):
            hw, pos, infl = html_lib.unescape(m.group(1)).strip(), None, None
        elif m.group(2):
            pos = m.group(2).strip()
        elif m.group(3):
            infl = html_lib.unescape(m.group(3)).strip()
        elif m.group(4) == "uk":
            raw = re.sub(r'<span class="sp dsp">(.*?)</span>', r"(\1)",
                         m.group(5), flags=re.S)
            raw = re.sub(r"<[^>]+>", "", raw)
            events.append({"headword": hw, "pos": pos, "inflection": infl,
                           "uk_ipa": html_lib.unescape(raw).strip()})
            infl = None
    xref = None
    m = re.search(r'class="usage dusage">([^<]+)</span></span>\s*'
                  r'<span class="x dx">\s*<a[^>]*href="/dictionary/english/([^"]+)"',
                  main)
    if m:
        xref = {"relation": m.group(1).strip(), "target": m.group(2)}
    return {"events": events, "xref": xref}

def parse_oxford(path):
    """BrE IPA forms (headword + verb forms) from phons_br blocks."""
    if not os.path.exists(path):
        return []
    text = open(path, encoding="utf-8", errors="ignore").read()
    out = []
    for m in re.finditer(r'<div class="phons_br"[^>]*wd="([^"]*)"[^>]*>(.*?)</div>\s*'
                         r'<div class="phons_n_am"', text, re.S):
        for phon in re.findall(r'<span class="phon">/([^/]+)/</span>', m.group(2)):
            out.append({"wd": m.group(1), "ipa": html_lib.unescape(phon).strip()})
    seen, res = set(), []
    for item in out:
        key = (item["wd"], item["ipa"])
        if key not in seen:
            seen.add(key)
            res.append(item)
    return res

# ------------------------------------------------------------ IPA rules
def expand_optional(ipa):
    parts = re.split(r"\(([^)]*)\)", ipa)
    variants = [""]
    for i, part in enumerate(parts):
        if i % 2 == 0:
            variants = [v + part for v in variants]
        else:
            variants = [v + part for v in variants] + variants
    return variants

def base_clean(ipa):
    return ipa.replace(".", "").replace("·", "")

def _core(ipa):
    return ipa.replace("ˈ", "").replace("ˌ", "")

def add_plural(ipa):
    out = []
    for v in expand_optional(base_clean(ipa)):
        core = _core(v)
        if core.endswith(("s", "z", "ʃ", "ʒ", "tʃ", "dʒ")):
            out.append(v + "ɪz")
        elif core.endswith(("p", "t", "k", "f", "θ")):
            out.append(v + "s")
        else:
            out.append(v + "z")
        if v.endswith("r"):
            out.append(v[:-1] + "z")
    return out

def add_ing(ipa):
    out = []
    for v in expand_optional(base_clean(ipa)):
        out.append(v + "ɪŋ")
        if v.endswith("ə"):
            out.append(v[:-1] + "ɪŋ")
    return out

def add_ed(ipa):
    out = []
    for v in expand_optional(base_clean(ipa)):
        core = _core(v)
        if core.endswith(("t", "d")):
            out.append(v + "ɪd")
        elif core.endswith(("p", "k", "f", "θ", "s", "ʃ", "tʃ")):
            out.append(v + "t")
        else:
            out.append(v + "d")
    return out

def add_er(ipa):
    out = []
    for v in expand_optional(base_clean(ipa)):
        if v.endswith("i"):
            out += [v[:-1] + "ɪə", v + "ə"]
        elif v.endswith("ŋ"):
            out += [v + "ɡə", v + "ə"]
        else:
            out.append(v + "ə")
            if v.endswith("r"):
                out.append(v[:-1] + "ə")
    return out

def add_est(ipa):
    return [v[:-1] + "ɪɪst" if v.endswith("i") else v + "ɪst"
            for v in expand_optional(base_clean(ipa))]

def stem_match(token, slug):
    t, s = token.lower().strip(".,"), slug.lower()
    if t == s:
        return True
    if t.endswith("'s") and stem_match(t[:-2], s):
        return True
    if t in (s + "s", s + "es"):
        return True
    if s.endswith("y") and t == s[:-1] + "ies":
        return True
    if s.endswith("fe") and t == s[:-2] + "ves":
        return True
    if s.endswith("f") and t == s[:-1] + "ves":
        return True
    if s == t + "s":
        return True
    return s.replace("-", " ") == t

def _strip_suffix(word):
    res = []
    if word.endswith("ing"):
        res += [word[:-3], word[:-3] + "e", word[:-4]]
    if word.endswith("ed"):
        res += [word[:-2], word[:-1], word[:-3]]
    if word.endswith("er"):
        res += [word[:-2], word[:-1], word[:-3]]
    if word.endswith("est"):
        res += [word[:-3], word[:-2]]
    if word.endswith("ly"):
        res += [word[:-2]]
    if word.endswith("ies"):
        res += [word[:-3] + "y"]
    if word.endswith("s"):
        res += [word[:-1], word[:-2]]
    return res

def cambridge_candidates(word, slug, page):
    """(ipa, evidence) candidates for word from one Cambridge page."""
    t = word.lower().strip(".,")
    cands = []
    if t in WEAK:
        cands += [(w, f"weak form of {t}") for w in WEAK[t]]
    for event in page.get("events", []):
        hw = (event["headword"] or "").lower()
        ipa, pos = event["uk_ipa"], event["pos"]
        desc = f"Cambridge {slug}: {event['headword']} ({pos}) /{ipa}/"
        infl = (event.get("inflection") or "").lower()
        if infl and infl == t:
            cands += [(v, desc + " [inflection]")
                      for v in expand_optional(base_clean(ipa))]
            continue
        if infl and t.endswith("'s") and infl == t[:-2]:
            cands += [(v, desc + " [inflection possessive]") for v in add_plural(ipa)]
            continue
        if infl:
            continue
        if t == hw:
            cands += [(v, desc) for v in expand_optional(base_clean(ipa))]
            continue
        bases = _strip_suffix(t)
        bases += [b[:-2] + "ize" if b.endswith("is") else b for b in bases]
        if hw in bases:
            # derived form: only from a plausible POS (imported <- verb,
            # not noun; longer <- adjective/adverb; penalties <- noun)
            if t.endswith("ing") and pos in ("verb", "adjective", "noun"):
                cands += [(v, desc + " +-ing") for v in add_ing(ipa)]
            elif t.endswith("ed") and pos == "verb":
                cands += [(v, desc + " +-ed") for v in add_ed(ipa)]
            elif t.endswith("est") and pos in ("adjective", "adverb"):
                cands += [(v, desc + " +-est") for v in add_est(ipa)]
            elif t.endswith("er") and pos in ("adjective", "adverb"):
                cands += [(v, desc + " +-er") for v in add_er(ipa)]
            elif t.endswith("ly") and pos in ("adjective", "adverb"):
                cands += [(v + "li", desc + " +-ly")
                          for v in expand_optional(base_clean(ipa))]
            elif t.endswith("s"):
                # plural/3sg -s sound rule is POS-independent (fumes, others)
                cands += [(v, desc + " +plural") for v in add_plural(ipa)]
            continue
        if t.endswith("'s") and (stem_match(t[:-2], slug) or t[:-2] == hw):
            cands += [(v, desc + " +possessive") for v in add_plural(ipa)]
            continue
        if stem_match(t, slug) or stem_match(t, hw.replace(" ", "-")):
            if t not in (slug, hw):
                cands += [(v, desc + " +plural") for v in add_plural(ipa)]
            else:
                cands += [(v, desc) for v in expand_optional(base_clean(ipa))]
            continue
        if t == slug:  # spelling variant headword (organisation/organization)
            cands += [(v, desc) for v in expand_optional(base_clean(ipa))]
    seen, out = set(), []
    for v, d in cands:
        if v not in seen:
            seen.add(v)
            out.append((v, d))
    return out

def oxford_candidates(word, fetcher):
    base = OX_BASE.get(word.lower())
    if not base:
        return []
    out = []
    for item in parse_oxford(fetcher._path("oxford", base)):
        wd, ipa = item["wd"].lower(), item["ipa"]
        desc = f"Oxford {base}: {wd} /{ipa}/"
        if wd == word.lower():
            out += [(v, desc) for v in expand_optional(base_clean(ipa))]
        elif wd == base and word.lower().endswith("s"):
            out += [(v, desc + " +plural") for v in add_plural(ipa)]
    return out

def _norm(ipa, keep_secondary=True):
    x = base_clean(ipa).strip().strip("/")
    x = x.replace("rˈ", "ˈr").replace("rˌ", "ˌr")  # stress-mark placement
    if not keep_secondary:
        x = x.replace("ˌ", "")
    return x

def match_rank(lab, cand):
    """0 exact, 1 stress-convention, 2 variant, None no match."""
    lab_n, cand_n = _norm(lab), _norm(cand)
    if lab_n == cand_n:
        return 0
    if "ˈ" not in cand_n and lab_n.replace("ˈ", "", 1) == cand_n:
        return 1  # lab marks primary stress on monosyllables
    if "ˈ" not in lab_n and cand_n.replace("ˈ", "", 1) == lab_n:
        return 1  # phrase-style stress omission (tab2/correction)
    if _norm(cand, False) == _norm(lab, False):
        return 2  # secondary-stress difference only
    if cand_n.rstrip("r") == lab_n.rstrip("r") and (cand_n.endswith("r") or lab_n.endswith("r")):
        return 2  # final /r/ notation
    def syll(x):
        return _norm(x, False).replace("ən", "n").replace("əl", "l").replace("əm", "m")
    if syll(cand) == syll(lab):
        return 2  # syllabic consonant vs schwa notation
    return None

# ---------------------------------------------------------------- verify
class Verifier:
    def __init__(self, fetcher):
        self.fetcher = fetcher
        self.page_cache = {}

    def page(self, slug):
        if slug not in self.page_cache:
            self.page_cache[slug] = parse_cambridge(
                self.fetcher._path("cambridge", slug))
        return self.page_cache[slug]

    def slug_guesses(self, word, row_slugs):
        w = word.lower().strip(".,")
        guesses = [s for s in row_slugs if stem_match(w, s)]
        cands = [w]
        if w.endswith("'s"):
            cands.append(w[:-2])
        if w.endswith("ies"):
            cands.append(w[:-3] + "y")
        if w.endswith("ves"):
            cands += [w[:-3] + "f", w[:-3] + "fe"]
        if w.endswith("es"):
            cands.append(w[:-2])
        if w.endswith("s"):
            cands.append(w[:-1])
        if w.endswith("ing"):
            cands += [w[:-3], w[:-3] + "e", w[:-4]]
        if w.endswith("ed"):
            cands += [w[:-2], w[:-1], w[:-3]]
        if w.endswith("est"):
            cands += [w[:-3], w[:-2]]
        if w.endswith("er"):
            cands += [w[:-2], w[:-1], w[:-3]]
        if w.endswith("ly"):
            cands.append(w[:-2])
        if w in EXTRA:
            cands.append(EXTRA[w])
        for cand in cands:
            if cand not in guesses and os.path.exists(
                    self.fetcher._path("cambridge", cand)):
                guesses.append(cand)
        return guesses

    def verify_token(self, word, lab, row_slugs):
        cand_sets = []
        for slug in self.slug_guesses(word, row_slugs):
            page = self.page(slug)
            if not page.get("events") and word.lower() in EXTRA:
                target = EXTRA[word.lower()]
                cand_sets.append(("cambridge", target,
                                  cambridge_candidates(word, target, self.page(target))))
            elif not page.get("events") and page.get("xref"):
                target = page["xref"]["target"]
                cand_sets.append(("cambridge", target,
                                  cambridge_candidates(word, target, self.page(target))))
            else:
                cand_sets.append(("cambridge", slug,
                                  cambridge_candidates(word, slug, page)))
        if word.lower() in OX_BASE:
            cand_sets.append(("oxford", OX_BASE[word.lower()],
                              oxford_candidates(word, self.fetcher)))
        best = None
        all_cands = []
        for source, slug, cands in cand_sets:
            for ipa, desc in cands:
                all_cands.append(ipa)
                rank = match_rank(lab, ipa)
                if rank is not None and (best is None or rank < best[0]):
                    best = (rank, source, slug, ipa, desc)
        if best is None:
            return {"status": "NO", "cands": sorted(set(all_cands))}
        rank, source, slug, ipa, desc = best
        label = {0: "exact", 1: "stress-convention", 2: "variant"}[rank]
        return {"status": f"{source}-{label}", "source": source, "slug": slug,
                "matched": ipa, "evidence": desc,
                "url": self.fetcher.final_url(source, slug)}

    def verify_phrase(self, key, field, term, ipa_str, row_slugs, results):
        words, ipas = term.split(), ipa_str.strip().strip("/").split()
        if not ipa_str.strip():
            results.append({"key": key, "field": field, "term": term,
                            "word": "", "ipa": "", "status": "EMPTY-IPA"})
            return
        if len(words) != len(ipas):
            results.append({"key": key, "field": field, "term": term,
                            "word": "", "ipa": ipa_str, "status": "TOKEN-COUNT"})
            return
        for word, lab in zip(words, ipas):
            res = self.verify_token(word, lab, row_slugs)
            res.update({"key": key, "field": field, "term": term,
                        "word": word, "ipa": lab})
            results.append(res)

def slug_of(url):
    return url.strip().rstrip("/").rsplit("/", 1)[-1]

def load_all():
    with open(os.path.join(ROOT, "ipa-sources.csv"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    lab_text = open(os.path.join(ROOT, "lab-topics.js"), encoding="utf-8").read()
    topics = json.loads(lab_text[lab_text.index("{"):])
    with open(os.path.join(ROOT, "academic-v2.json"), encoding="utf-8") as fh:
        academic = json.load(fh)
    return rows, topics, academic

def target_keys(rows):
    pending = [r["key"] for r in rows if r["verified"] == "url-recorded"]
    if pending:
        return pending
    evidence = os.path.join(ROOT, "ipa-verification-evidence.csv")
    if os.path.exists(evidence):
        with open(evidence, encoding="utf-8") as fh:
            return sorted({r["key"] for r in csv.DictReader(fh)})
    return []

def collect(verifier, rows, topics, academic, keys):
    rowmap = {r["key"]: r for r in rows}
    results = []
    for key in keys:
        row = rowmap[key]
        slugs = [slug_of(u) for u in row["source_urls"].split(";") if u.strip()]
        phrase, ipa, _vi, alt, alt_ipa = topics[key]
        verifier.verify_phrase(key, "lab-phrase", phrase, ipa, slugs, results)
        verifier.verify_phrase(key, "lab-alt", alt, alt_ipa, slugs, results)
    for prompt in academic["prompts"]:
        key = f"{prompt['year']}-{prompt['id']}"
        if key not in keys:
            continue
        row = rowmap[key]
        slugs = [slug_of(u) for u in row["source_urls"].split(";") if u.strip()]
        corr = prompt.get("topic_pair_correction")
        if corr:
            verifier.verify_phrase(key, "corr-term", corr["term"],
                                   corr.get("ipa_br", ""), slugs, results)
            verifier.verify_phrase(key, "corr-alt", corr.get("near_synonym", ""),
                                   corr.get("near_synonym_ipa_br", ""), slugs, results)
        tab2 = prompt["tab2_vocabulary"][0]
        if tab2["term"] == topics[key][0]:
            verifier.verify_phrase(key, "tab2-0", tab2["term"],
                                   tab2["ipa_br"], slugs, results)
    return results

def report(results, label):
    from collections import Counter
    print(label, dict(Counter(r["status"] for r in results)))
    bad = [r for r in results if r["status"] in ("NO", "EMPTY-IPA", "TOKEN-COUNT")]
    for r in bad:
        print(" BAD", r["key"], r["field"], r["term"], "|", r["word"], r["ipa"],
              "| cands", r.get("cands"))
    return bad

# ----------------------------------------------------------------- apply
def fix_ipa_string(ipa_str):
    """Apply token corrections inside one IPA string (slash-wrapped or not)."""
    wrapped = ipa_str.startswith("/")
    core = ipa_str.strip("/")
    core = core.replace("ˈpeərənt hʊd", "ˈpeərənthʊd")
    tokens = [TOKEN_CORRECTIONS.get(tok, tok) for tok in core.split(" ")]
    fixed = " ".join(tokens)
    return f"/{fixed}/" if wrapped else fixed

def apply_fixes(rows, topics, academic, keys, results):
    rowmap = {r["key"]: r for r in rows}
    # Oxford evidence per entry, from the pre-fix verification where the
    # lab form matched Oxford (variant forms kept, URL recorded).
    oxford_urls = {}
    for r in results:
        if r["field"] in ("lab-phrase", "lab-alt") and r.get("source") == "oxford":
            oxford_urls.setdefault(r["key"], set()).add(r["url"])
    for key in keys:
        row = rowmap[key]
        entry = topics[key]
        entry[1] = fix_ipa_string(entry[1])
        entry[4] = fix_ipa_string(entry[4])
        row["new"], row["new_alt"] = entry[1], entry[4]
        urls = [u.strip() for u in row["source_urls"].split(";") if u.strip()]
        for url in sorted(oxford_urls.get(key, ())):
            if url not in urls:
                urls.append(url)
        row["source_urls"] = "; ".join(urls)
        row["verified"] = "yes"
        row["verification_status"] = "verified-dictionary"
    for prompt in academic["prompts"]:
        key = f"{prompt['year']}-{prompt['id']}"
        # token corrections in every IPA field of every prompt: the same
        # wrong word form is wrong wherever it was copied.
        for item in prompt.get("tab2_vocabulary", []):
            if item.get("ipa_br"):
                item["ipa_br"] = fix_ipa_string(item["ipa_br"])
        corr = prompt.get("topic_pair_correction")
        if corr:
            for field in ("ipa_br", "near_synonym_ipa_br"):
                if corr.get(field):
                    corr[field] = fix_ipa_string(corr[field])
        if key not in keys:
            continue
        row = rowmap[key]
        phrase, ipa, vi, alt, alt_ipa = topics[key]
        pending = prompt.pop("topic_pair_pending", None)
        if pending is not None:
            corr = {
                "term": phrase,
                "ipa_br": f"/{ipa}/",
                "vi": vi,
                "near_synonym": alt,
                "near_synonym_ipa_br": f"/{alt_ipa}/",
                "relation": pending.get("relation", ""),
                "near_synonym_conditions": pending.get("near_synonym_conditions", ""),
                "source_urls": row["source_urls"],
                "source_name": ("Cambridge Dictionary (UK) / Oxford Learner's "
                                "Dictionaries (BrE)" if key in oxford_urls
                                else "Cambridge Dictionary (UK)"),
                "ipa_verification": "verified-dictionary",
            }
            # keep topic_pair_correction in the pending key's position
            rebuilt = {}
            for name, value in prompt.items():
                rebuilt[name] = value
                if name == "tab2_vocabulary":
                    rebuilt["topic_pair_correction"] = corr
            prompt.clear()
            prompt.update(rebuilt)
        else:
            corr = prompt["topic_pair_correction"]
            if key in NEAR_IPA_FIXES:
                corr["near_synonym_ipa_br"] = NEAR_IPA_FIXES[key]
            corr["source_urls"] = row["source_urls"]
            if key in oxford_urls:
                corr["source_name"] = ("Cambridge Dictionary (UK) / Oxford "
                                       "Learner's Dictionaries (BrE)")
            corr["ipa_verification"] = "verified-dictionary"

def write_all(rows, topics, academic, results):
    lab_out = ("export const topics = {\n" + ",\n".join(
        f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
        for k, v in topics.items()) + "\n}\n")
    with open(os.path.join(ROOT, "lab-topics.js"), "w", encoding="utf-8") as fh:
        fh.write(lab_out)
    with open(os.path.join(ROOT, "ipa-sources.csv"), "w", encoding="utf-8",
              newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()),
                                lineterminator="\r\n")  # preserve file CRLF
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(ROOT, "academic-v2.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(academic, ensure_ascii=False, indent=1) + "\n")
    evidence_path = os.path.join(ROOT, "ipa-verification-evidence.csv")
    with open(evidence_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["key", "field", "term", "word", "ipa", "match",
                         "source", "source_url", "dictionary_evidence"])
        for r in results:
            writer.writerow([r["key"], r["field"], r["term"], r["word"],
                             r["ipa"], r["status"], r.get("source", ""),
                             r.get("url", ""), r.get("evidence", "")])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", default="/tmp/ipa-verify-cache")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    rows, topics, academic = load_all()
    keys = target_keys(rows)
    print(f"target entries: {len(keys)}")
    if not keys:
        print("nothing pending and no evidence file; nothing to do")
        return 0
    rowmap = {r["key"]: r for r in rows}
    cambridge_slugs = set(EXTRA_CAMBRIDGE_SLUGS)
    for key in keys:
        for url in rowmap[key]["source_urls"].split(";"):
            if url.strip() and "cambridge.org" in url:
                cambridge_slugs.add(slug_of(url))
    fetcher = Fetcher(args.cache)
    fetcher.fetch_many("cambridge", cambridge_slugs)
    fetcher.fetch_many("oxford", set(OX_BASE.values()))

    verifier = Verifier(fetcher)
    results = collect(verifier, rows, topics, academic, keys)
    bad = report(results, "before:")
    if not args.apply:
        return 1 if bad else 0

    apply_fixes(rows, topics, academic, keys, results)
    # re-verify the fixed state in memory before writing anything
    results_after = collect(verifier, rows, topics, academic, keys)
    bad_after = report(results_after, "after:")
    if bad_after:
        print("refusing to write: mismatches remain")
        return 1
    write_all(rows, topics, academic, results_after)
    print(f"wrote lab-topics.js, ipa-sources.csv, academic-v2.json, "
          f"ipa-verification-evidence.csv ({len(results_after)} token rows)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
