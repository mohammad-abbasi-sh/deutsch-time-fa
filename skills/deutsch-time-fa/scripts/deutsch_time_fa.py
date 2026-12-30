#!/usr/bin/env python3
"""deutsch-time-fa — German clock time for Persian speakers, deterministically.

Persian says «دو و نیم» (two-and-a-half: half an hour *past* two).
German says the opposite: **halb drei** — half an hour *before* three,
i.e. 2:30, not 3:30. That single reversal, plus Viertel vor/nach,
fünf vor halb, ein Uhr (not *eins Uhr*) and um drei Uhr (not *am/in*),
is where Persian-speaking learners — and agents answering from memory —
reliably slip.

This zero-dependency (Python stdlib only) engine:
  say     14:25            -> formal + informal German + Persian gloss
  parse   "halb drei"      -> 02:30 / 14:30 (12-hour phrases are ambiguous)
  check   learner text     -> DTM-01..DTM-10 findings, exit 1 on errors
  fix     learner text     -> safe mechanical fixes only
  explain 14:25            -> Persian breakdown of *why* it is said that way
  quiz    --seed 7         -> seeded drill with answer key
  anki                     -> TSV deck (every 5 minutes, informal + formal)

No network, no API key, no downloads.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from dataclasses import dataclass, field

# ---------------------------------------------------------------- numbers
UNITS = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs",
         "sieben", "acht", "neun", "zehn", "elf", "zwölf"]
TEENS = {13: "dreizehn", 14: "vierzehn", 15: "fünfzehn", 16: "sechzehn",
         17: "siebzehn", 18: "achtzehn", 19: "neunzehn"}
TENS = {20: "zwanzig", 30: "dreißig", 40: "vierzig", 50: "fünfzig"}


def number_word(n: int) -> str:
    """German cardinal 0..59 (all a clock ever needs)."""
    if not 0 <= n <= 59:
        raise ValueError(f"number out of clock range: {n}")
    if n < 13:
        return UNITS[n]
    if n in TEENS:
        return TEENS[n]
    ten, unit = divmod(n, 10)
    if unit == 0:
        return TENS[n]
    stem = "ein" if unit == 1 else UNITS[unit]
    return f"{stem}und{TENS[ten * 10]}"


WORD_TO_NUM = {number_word(n): n for n in range(60)}
WORD_TO_NUM["ein"] = 1
# common learner misspellings we still want to *recognise* while checking
MISSPELLED = {"sechszehn": 16, "siebenzehn": 17, "dreizig": 30,
              "fünfzehn": 15, "zwansig": 20}


def parse_number(word: str) -> int | None:
    w = word.strip().lower()
    if w in WORD_TO_NUM:
        return WORD_TO_NUM[w]
    return MISSPELLED.get(w)


FA_HOUR = {0: "دوازده", 1: "یک", 2: "دو", 3: "سه", 4: "چهار", 5: "پنج",
           6: "شش", 7: "هفت", 8: "هشت", 9: "نه", 10: "ده", 11: "یازده",
           12: "دوازده"}


def fa_gloss(h: int, m: int) -> str:
    """Persian reading of a 24h time, e.g. 14:30 -> ساعت دو و نیم بعدازظهر."""
    h12 = h % 12
    base = FA_HOUR[h12]
    if m == 0:
        core = f"ساعت {base}"
    elif m == 15:
        core = f"ساعت {base} و ربع"
    elif m == 30:
        core = f"ساعت {base} و نیم"
    elif m == 45:
        nxt = FA_HOUR[(h12 + 1) % 12]
        core = f"یک ربع مانده به ساعت {nxt}"
    else:
        core = f"ساعت {base} و {m} دقیقه"
    if h == 0:
        suffix = "نیمه‌شب"
    elif h < 12:
        suffix = "صبح"
    elif h == 12:
        suffix = "ظهر"
    elif h < 18:
        suffix = "بعدازظهر"
    else:
        suffix = "شب"
    return f"{core} ({suffix})"


# ---------------------------------------------------------------- saying
def _hour_word(h12: int) -> str:
    """Hour word inside informal phrases: halb eins, Viertel vor eins,
    fünf nach eins — eins everywhere except the bare 'ein Uhr'."""
    return UNITS[h12]


def formal(h: int, m: int) -> str:
    """Official 24h style: vierzehn Uhr zwanzig. Minutes omitted at :00,
    and a leading zero minute is read as 'null fünf' only in timetables —
    here plain 'fünf' is used, the form taught at A1/A2."""
    hour = "ein" if h == 1 else number_word(h)
    if m == 0:
        return f"{hour} Uhr"
    return f"{hour} Uhr {number_word(m)}"


def informal(h: int, m: int) -> str:
    """Everyday 12h style anchored on nach / halb / vor.

    1-20   X nach H        (15 = Viertel nach H)
    21-29  X vor halb N    (25 = fünf vor halb N)
    30     halb N          (N = next hour — the Persian trap)
    31-39  X nach halb N   (35 = fünf nach halb N)
    40-59  X vor N         (45 = Viertel vor N)
    """
    h12 = h % 12 or 12
    nxt = h12 % 12 + 1
    cur_w, nxt_w = _hour_word(h12), _hour_word(nxt)
    if m == 0:
        return "ein Uhr" if h12 == 1 else f"{cur_w} Uhr"
    if m == 15:
        return f"Viertel nach {cur_w}"
    if m == 30:
        return f"halb {nxt_w}"
    if m == 45:
        return f"Viertel vor {nxt_w}"
    if m <= 20:
        return f"{number_word(m)} nach {cur_w}"
    if m < 30:
        return f"{number_word(30 - m)} vor halb {nxt_w}"
    if m < 40:
        return f"{number_word(m - 30)} nach halb {nxt_w}"
    return f"{number_word(60 - m)} vor {nxt_w}"


def regional_variant(h: int, m: int) -> str | None:
    """dreiviertel N (= :45) is widespread in the south/east; returned as a
    labelled variant, never as the default answer."""
    if m == 45:
        nxt = (h % 12 or 12) % 12 + 1
        return f"dreiviertel {_hour_word(nxt)}"
    return None


def parse_clock(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d{1,2})[:.](\d{2})\s*", text)
    if not m:
        raise ValueError(f"expected HH:MM, got {text!r}")
    h, minute = int(m.group(1)), int(m.group(2))
    if h == 24 and minute == 0:
        return 0, 0
    if h > 23 or minute > 59:
        raise ValueError(f"not a real clock time: {text!r}")
    return h, minute


def say(h: int, m: int) -> dict:
    out = {
        "time": f"{h:02d}:{m:02d}",
        "formal": formal(h, m),
        "informal": informal(h, m),
        "persian": fa_gloss(h, m),
    }
    reg = regional_variant(h, m)
    if reg:
        out["regional"] = reg + " (regional: south/east)"
    return out


def explain(h: int, m: int) -> str:
    """Persian breakdown of why the informal form looks the way it does."""
    h12 = h % 12 or 12
    nxt = h12 % 12 + 1
    lines = [f"{h:02d}:{m:02d} — رسمی: {formal(h, m)} | محاوره‌ای: {informal(h, m)}",
             f"فارسی: {fa_gloss(h, m)}"]
    if m == 30:
        lines.append(
            f"تلهٔ halb: آلمانی نیم‌ساعتِ مانده به ساعت بعد را می‌گوید، نه گذشته از ساعت فعلی. "
            f"پس halb { _hour_word(nxt)} یعنی نیم‌ساعت مانده به {FA_HOUR[nxt % 12]} = "
            f"{FA_HOUR[h12 % 12]} و نیم، نه {FA_HOUR[nxt % 12]} و نیم.")
    elif m == 15:
        lines.append("Viertel nach یعنی یک ربع گذشته از ساعت فعلی — مثل فارسی «و ربع».")
    elif m == 45:
        lines.append(
            f"Viertel vor یعنی یک ربع مانده به ساعت بعد ({FA_HOUR[nxt % 12]}). "
            f"در جنوب/شرق آلمان dreiviertel {_hour_word(nxt)} هم می‌گویند؛ همان معنی را دارد.")
    elif 21 <= m <= 29:
        lines.append(
            f"دقیقه‌های نزدیک نیم‌ساعت را با halb می‌سنجند: {30 - m} دقیقه مانده به "
            f"نیم‌ساعتِ {FA_HOUR[h12 % 12]} و نیم (halb {_hour_word(nxt)}).")
    elif 31 <= m <= 39:
        lines.append(
            f"دقیقه‌های بعد از نیم‌ساعت را از halb می‌سنجند: {m - 30} دقیقه گذشته از "
            f"{FA_HOUR[h12 % 12]} و نیم (halb {_hour_word(nxt)}).")
    elif 1 <= m <= 20:
        lines.append("nach یعنی گذشته از ساعت فعلی — مثل فارسی «... دقیقه از ساعت ... گذشته».")
    elif m >= 40:
        lines.append(f"vor یعنی مانده به ساعت بعد ({FA_HOUR[nxt % 12]}) — مثل فارسی «... دقیقه مانده به ...».")
    if h12 == 1 and m == 0:
        lines.append("ساعت یک: ein Uhr گفته می‌شود، نه eins Uhr (eins فقط عددِ تنهاست).")
    lines.append("برای قرار: um + ساعت (um drei Uhr)؛ am برای روزهاست (am Montag)، in برای مدت (in einer Stunde = یک ساعت دیگر).")
    return "\n".join(lines)


# ---------------------------------------------------------------- parsing
@dataclass
class Parsed:
    phrase: str
    candidates: list[str]          # "HH:MM" list; 12h phrases give two
    style: str                     # formal | informal | regional
    note: str = ""


def _both(h12: int, m: int) -> list[str]:
    return [f"{h12 % 12:02d}:{m:02d}", f"{h12 % 12 + 12:02d}:{m:02d}"]


def parse_phrase(text: str) -> Parsed:
    """Parse a German clock phrase. Raises ValueError if unrecognised."""
    t = " ".join(text.strip().lower().rstrip(".").split())
    t = re.sub(r"^(es ist|um)\s+", "", t)

    # formal: <hour> Uhr [<minute>]
    m = re.fullmatch(r"(\S+) uhr(?: (\S+))?", t)
    if m:
        h = parse_number(m.group(1))
        minute = parse_number(m.group(2)) if m.group(2) else 0
        if h is None or minute is None or h > 24 or minute > 59:
            raise ValueError(f"not a clock phrase: {text!r}")
        if h == 24:
            h = 0
        if 1 <= h <= 12:
            return Parsed(text, _both(h, minute), "formal",
                          "12-hour form: morning/afternoon from context")
        return Parsed(text, [f"{h:02d}:{minute:02d}"], "formal")

    # halb N / dreiviertel N / viertel N (regional)
    m = re.fullmatch(r"(halb|dreiviertel|viertel) (\S+)", t)
    if m:
        n = parse_number(m.group(2))
        if n is None or not 1 <= n <= 12:
            raise ValueError(f"not a clock phrase: {text!r}")
        if m.group(1) == "halb":
            return Parsed(text, _both(n - 1, 30), "informal",
                          "halb N = half an hour BEFORE N")
        if m.group(1) == "dreiviertel":
            return Parsed(text, _both(n - 1, 45), "regional",
                          "dreiviertel N is regional (south/east) for Viertel vor N")
        return Parsed(text, _both(n - 1, 15), "regional",
                      "Viertel N (no nach) is regional for Viertel nach the previous hour")

    # X vor/nach halb N
    m = re.fullmatch(r"(\S+) (vor|nach) halb (\S+)", t)
    if m:
        x, n = parse_number(m.group(1)), parse_number(m.group(3))
        if x is None or n is None or not 1 <= n <= 12 or x >= 30:
            raise ValueError(f"not a clock phrase: {text!r}")
        minute = 30 - x if m.group(2) == "vor" else 30 + x
        return Parsed(text, _both(n - 1, minute), "informal")

    # Viertel / X vor|nach H
    m = re.fullmatch(r"(viertel|\S+) (vor|nach) (\S+)", t)
    if m:
        x = 15 if m.group(1) == "viertel" else parse_number(m.group(1))
        h = parse_number(m.group(3))
        if x is None or h is None or not 1 <= h <= 12 or x >= 60:
            raise ValueError(f"not a clock phrase: {text!r}")
        if m.group(2) == "nach":
            return Parsed(text, _both(h, x), "informal")
        return Parsed(text, _both(h - 1, 60 - x), "informal")

    raise ValueError(f"not a clock phrase: {text!r}")


# ---------------------------------------------------------------- checking
@dataclass
class Finding:
    rule: str
    severity: str                  # error | warning
    found: str
    message_fa: str
    suggestion: str = ""

    def as_dict(self) -> dict:
        return {"rule": self.rule, "severity": self.severity,
                "found": self.found, "message_fa": self.message_fa,
                "suggestion": self.suggestion}


HOUR_WORD = r"(?:ein|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)"
NUM_WORD = r"[a-zäöüß]+"


def check_text(text: str) -> list[Finding]:
    """Conservative learner-text audit. Only flags what is certainly wrong;
    unknown constructions are left alone."""
    findings: list[Finding] = []
    low = text.lower()

    # DTM-01 eins Uhr
    for m in re.finditer(r"\beins uhr\b", low):
        findings.append(Finding("DTM-01", "error", m.group(0),
                                "ساعت یک «ein Uhr» است، نه eins Uhr؛ eins فقط عددِ تنهاست.",
                                "ein Uhr"))
    # DTM-02 halb N Uhr / Viertel ... Uhr
    for m in re.finditer(rf"\b(halb {HOUR_WORD}|viertel (?:vor|nach) {HOUR_WORD}) uhr\b", low):
        findings.append(Finding("DTM-02", "error", m.group(0),
                                "بعد از halb/Viertel کلمهٔ Uhr نمی‌آید.",
                                m.group(1)))
    # DTM-03 halb nach/vor N
    for m in re.finditer(rf"\bhalb (nach|vor) ({HOUR_WORD})\b", low):
        n = parse_number(m.group(2))
        sugg = f"halb {_hour_word(n % 12 + 1)}" if n else ""
        findings.append(Finding("DTM-03", "error", m.group(0),
                                "halb به‌تنهایی یعنی نیم‌ساعت مانده به ساعت بعد؛ nach/vor نمی‌گیرد. "
                                "اگر منظورت نیم‌ساعت بعد از همین ساعت است، عدد ساعت بعدی را بگو.",
                                sugg))
    # DTM-04 am/in + clock time (appointment preposition is um)
    for m in re.finditer(rf"\b(am|in) ({HOUR_WORD} uhr|halb {HOUR_WORD}|viertel (?:vor|nach) {HOUR_WORD})\b", low):
        findings.append(Finding("DTM-04", "error", m.group(0),
                                "برای ساعتِ قرار um می‌آید (um drei Uhr)؛ am برای روز (am Montag) و in برای مدت (in einer Stunde) است.",
                                "um " + m.group(2).replace(" uhr", " Uhr")))
    # DTM-05 Es ist drei Stunde(n) — duration vs clock
    for m in re.finditer(rf"\bes ist ({HOUR_WORD}) stunde[n]?\b", low):
        findings.append(Finding("DTM-05", "error", m.group(0),
                                "برای ساعتِ روی دیوار Uhr است؛ Stunde یعنی مدتِ یک ساعت.",
                                f"Es ist {m.group(1)} Uhr"))
    # DTM-06 impossible digital times
    for m in re.finditer(r"\b(\d{1,2})[:.](\d{2})\b", text):
        h, minute = int(m.group(1)), int(m.group(2))
        if minute > 59 or h > 24 or (h == 24 and minute != 0):
            findings.append(Finding("DTM-06", "error", m.group(0),
                                    "چنین ساعتی وجود ندارد؛ دقیقه حداکثر ۵۹ و ساعت حداکثر ۲۴:۰۰ است.", ""))
    # DTM-07 misspelled number words inside clock phrases
    for bad, good_n in MISSPELLED.items():
        if bad == "fünfzehn":
            continue
        for m in re.finditer(rf"\b{bad}\b", low):
            findings.append(Finding("DTM-07", "error", m.group(0),
                                    "املای این عدد در ساعت اشتباه است.",
                                    number_word(good_n)))
    # DTM-08 phrase = HH:MM claims that disagree (the halb trap, caught)
    claim = re.compile(
        rf"(halb {HOUR_WORD}|dreiviertel {HOUR_WORD}|viertel (?:vor|nach) {HOUR_WORD}"
        rf"|{NUM_WORD} (?:vor|nach) (?:halb )?{HOUR_WORD}|{NUM_WORD} uhr(?: {NUM_WORD})?)"
        rf"\s*(?:=|\(|ist)\s*(\d{{1,2}})[:.](\d{{2}})\)?")
    for m in claim.finditer(low):
        phrase, hh, mm = m.group(1), int(m.group(2)), int(m.group(3))
        try:
            parsed = parse_phrase(phrase)
        except ValueError:
            continue
        claimed = f"{hh:02d}:{mm:02d}"
        if claimed not in parsed.candidates:
            findings.append(Finding(
                "DTM-08", "error", m.group(0),
                f"«{phrase}» یعنی {' یا '.join(parsed.candidates)}، نه {claimed}. "
                + ("تلهٔ halb: نیم‌ساعت مانده به ساعتِ گفته‌شده است." if phrase.startswith("halb") else ""),
                f"{phrase} = {parsed.candidates[0]}"))
    # DTM-09 dreiviertel / bare Viertel — correct but regional (warning)
    for m in re.finditer(rf"\bdreiviertel {HOUR_WORD}\b", low):
        findings.append(Finding("DTM-09", "warning", m.group(0),
                                "dreiviertel منطقه‌ای است (جنوب/شرق)؛ در امتحان و مکالمهٔ رسمی Viertel vor امن‌تر است.", ""))
    # DTM-10 Viertel vor/nach halb — double anchor, not idiomatic
    for m in re.finditer(rf"\bviertel (?:vor|nach) halb {HOUR_WORD}\b", low):
        findings.append(Finding("DTM-10", "error", m.group(0),
                                "Viertel با halb ترکیب نمی‌شود؛ یا Viertel vor/nach ساعت، یا fünf vor/nach halb.", ""))
    return findings


def fix_text(text: str) -> str:
    """Safe mechanical fixes only: DTM-01/02/03/04/05/07 shapes.
    Meaning-changing mismatches (DTM-08) are never auto-fixed."""
    out = text
    out = re.sub(r"\beins Uhr\b", "ein Uhr", out, flags=re.I)
    out = re.sub(rf"\b(halb {HOUR_WORD}|Viertel (?:vor|nach) {HOUR_WORD}) Uhr\b",
                 r"\1", out, flags=re.I)

    def _halb(m: re.Match) -> str:
        n = parse_number(m.group(1).lower())
        return f"halb {_hour_word(n % 12 + 1)}" if n else m.group(0)
    out = re.sub(rf"\bhalb (?:nach|vor) ({HOUR_WORD})\b", _halb, out, flags=re.I)
    out = re.sub(rf"\b(?:am|in) ({HOUR_WORD} Uhr|halb {HOUR_WORD}|Viertel (?:vor|nach) {HOUR_WORD})\b",
                 r"um \1", out, flags=re.I)
    out = re.sub(rf"\b(Es ist {HOUR_WORD}) Stunde[n]?\b", r"\1 Uhr", out, flags=re.I)
    for bad, good_n in MISSPELLED.items():
        if bad != "fünfzehn":
            out = re.sub(rf"\b{bad}\b", number_word(good_n), out, flags=re.I)
    return out


# ---------------------------------------------------------------- drill
def quiz(seed: int, count: int, level: str) -> tuple[list[str], list[str]]:
    rng = random.Random(seed)
    questions, answers = [], []
    for i in range(count):
        if level == "A1":
            h, m = rng.randrange(12), rng.choice([0, 15, 30, 45])
        else:
            h, m = rng.randrange(24), rng.choice(range(0, 60, 5))
        if i % 2 == 0:
            questions.append(f"{i + 1}. ساعت {h:02d}:{m:02d} به آلمانی محاوره‌ای چطور گفته می‌شود؟")
            answers.append(f"{i + 1}. {informal(h, m)}  ({fa_gloss(h, m)})")
        else:
            phrase = informal(h, m)
            questions.append(f"{i + 1}. «{phrase}» یعنی ساعت چند؟")
            cands = parse_phrase(phrase).candidates
            answers.append(f"{i + 1}. {' یا '.join(cands)}")
    return questions, answers


def anki_cards() -> list[str]:
    cards = []
    for h in range(12):
        for m in range(0, 60, 5):
            front = f"{h:02d}:{m:02d} — محاوره‌ای به آلمانی؟"
            back = f"{informal(h, m)} | رسمی: {formal(h, m)} | {fa_gloss(h, m)}"
            cards.append(f"{front}\t{back}\tdeutsch-time-fa")
    return cards


RULES_FA = """قواعد ساعت آلمانی برای فارسی‌زبان‌ها
۱) رسمی (۲۴ساعته، قطار/اداره): ساعت + Uhr + دقیقه — vierzehn Uhr zwanzig.
۲) محاوره‌ای (۱۲ساعته): nach = گذشته از ساعت فعلی، vor = مانده به ساعت بعد.
۳) تلهٔ halb: halb drei = ۲:۳۰ (نیم‌ساعت مانده به سه)، نه ۳:۳۰.
۴) نزدیک نیم‌ساعت: fünf vor halb vier = ۳:۲۵؛ fünf nach halb vier = ۳:۳۵.
۵) Viertel nach drei = ۳:۱۵؛ Viertel vor vier = ۳:۴۵ (dreiviertel vier منطقه‌ای است).
۶) ساعت یک: ein Uhr، نه eins Uhr. بعد از halb/Viertel کلمهٔ Uhr نمی‌آید.
۷) قرار: um drei Uhr. am = روز (am Montag)، in = مدت (in einer Stunde).
۸) Uhr = ساعت روی دیوار؛ Stunde = مدت یک ساعت (drei Stunden = سه ساعت طول کشید)."""


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="deutsch_time_fa",
                                description="German clock time for Persian speakers")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("say"); s.add_argument("time"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("parse"); s.add_argument("phrase", nargs="+"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("explain"); s.add_argument("time")
    s = sub.add_parser("check"); s.add_argument("file", nargs="?"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("fix"); s.add_argument("file", nargs="?")
    s = sub.add_parser("quiz"); s.add_argument("--seed", type=int, default=1)
    s.add_argument("--count", type=int, default=10); s.add_argument("--level", choices=["A1", "A2"], default="A1")
    sub.add_parser("anki")
    sub.add_parser("rules")
    args = p.parse_args(argv)

    try:
        if args.cmd == "say":
            h, m = parse_clock(args.time)
            out = say(h, m)
            if args.json:
                print(json.dumps(out, ensure_ascii=False, indent=2))
            else:
                print(f"{out['time']}  formal: {out['formal']}  informal: {out['informal']}")
                print(out["persian"])
                if "regional" in out:
                    print("regional:", out["regional"])
        elif args.cmd == "parse":
            parsed = parse_phrase(" ".join(args.phrase))
            if args.json:
                print(json.dumps({"phrase": parsed.phrase, "candidates": parsed.candidates,
                                  "style": parsed.style, "note": parsed.note},
                                 ensure_ascii=False, indent=2))
            else:
                print(" / ".join(parsed.candidates), f"({parsed.style})",
                      ("— " + parsed.note) if parsed.note else "")
        elif args.cmd == "explain":
            h, m = parse_clock(args.time)
            print(explain(h, m))
        elif args.cmd in ("check", "fix"):
            text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
            if args.cmd == "fix":
                sys.stdout.write(fix_text(text))
                return 0
            findings = check_text(text)
            if args.json:
                print(json.dumps([f.as_dict() for f in findings], ensure_ascii=False, indent=2))
            else:
                for f in findings:
                    print(f"{f.rule} [{f.severity}] {f.found!r}: {f.message_fa}"
                          + (f" → {f.suggestion}" if f.suggestion else ""))
                if not findings:
                    print("OK — no clock-time errors found.")
            return 1 if any(f.severity == "error" for f in findings) else 0
        elif args.cmd == "quiz":
            q, a = quiz(args.seed, args.count, args.level)
            print("\n".join(q)); print("\n--- پاسخ‌ها ---"); print("\n".join(a))
        elif args.cmd == "anki":
            print("\n".join(anki_cards()))
        elif args.cmd == "rules":
            print(RULES_FA)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
