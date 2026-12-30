# deutsch-time-fa — German clock time for Persian speakers

Persian says «دو و نیم» — half an hour **past** two. German says the
opposite: **halb drei** is half an hour **before** three — **2:30, not
3:30**. Every Persian-speaking learner hits this reversal, usually by
showing up an hour late. Agents answering from memory hit it too.

`deutsch-time-fa` makes German clock time deterministic: an Agent Skill
plus a zero-dependency Python engine (stdlib only) that says, parses,
checks and drills clock phrases, with every explanation in Persian.

## Before / after

| Learner / agent from memory | Correct | Why |
|---|---|---|
| halb drei = 3:30 | halb drei = **2:30** | halb counts toward the next hour |
| Es ist eins Uhr | Es ist **ein Uhr** | eins only stands alone (halb eins) |
| Wir treffen uns am drei Uhr | … **um** drei Uhr | am = days, in = durations |
| Es ist halb nach drei | Es ist **halb vier** | halb takes no nach/vor |
| Es ist drei Stunde | Es ist drei **Uhr** | Stunde = duration, Uhr = clock |

## What it does

```bash
python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py say 14:30
# 14:30  formal: vierzehn Uhr dreißig  informal: halb drei
# ساعت دو و نیم (بعدازظهر)

python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py parse halb drei
# 02:30 / 14:30 (informal) — halb N = half an hour BEFORE N

python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py explain 3:25
# Persian breakdown of fünf vor halb vier

echo 'Es ist eins Uhr. halb drei = 3:30.' | \
  python3 skills/deutsch-time-fa/scripts/deutsch_time_fa.py check
# DTM-01 … → ein Uhr
# DTM-08 … «halb drei» یعنی 02:30 یا 14:30، نه 03:30
```

- **say** — formal (24h) + informal (12h) + Persian gloss, regional
  `dreiviertel` labelled where it exists.
- **parse** — phrase → time; 12-hour phrases honestly return both
  candidates instead of guessing AM/PM.
- **check / fix** — audits learner text (DTM-01..DTM-10: eins Uhr,
  halb + Uhr, halb nach, am/in + time, Stunde vs Uhr, impossible
  digital times, misspelled numbers, phrase≠digital mismatches,
  regional forms, Viertel+halb). `fix` repairs only mechanical errors;
  meaning mismatches are never auto-fixed.
- **explain** — why the phrase looks that way, in Persian.
- **quiz** — seeded A1/A2 drill with answer key.
- **anki** — 144-card TSV deck (every 5 minutes).

## Install

**Claude Code** — copy the skill folder:

```bash
git clone https://github.com/mohammad-abbasi-sh/deutsch-time-fa
cp -r deutsch-time-fa/skills/deutsch-time-fa ~/.claude/skills/
```

**Claude.ai** — zip the `skills/deutsch-time-fa` folder (or use a release
zip) and upload it under Settings → Capabilities → Skills.

**Cursor** — copy `cursor/deutsch-time-fa.mdc` to `.muse/rules/`.
Windsurf / Cline / Continue: see `cursor/README.md`.

**Any agent with a shell** — just run the script; it needs Python 3.10+
and nothing else.

## Tests

```bash
python3 -m unittest discover -s tests
# 26 tests, including exhaustive round-trips: every minute of the day
# (1440 formal + 1440 informal phrases) generated and parsed back.
```

## Why this exists

General German-tutor skills and Persian teaching blogs cover clock time
as prose; none ships a deterministic generator/parser/checker with
Persian explanations that an agent can call instead of guessing. This is
the clock pillar next to
[deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa) (nouns),
[deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa),
[deutsch-word-order-fa](https://github.com/mohammad-abbasi-sh/deutsch-word-order-fa),
[deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa)
and [deutsch-numbers-fa](https://github.com/mohammad-abbasi-sh/deutsch-numbers-fa).

## Roadmap

- [ ] `von … bis …` ranges and `in/seit/vor + duration` conversions
- [ ] Dates and weekdays with the same Persian-first treatment
- [ ] Listening drill (TTS prompts) for halb/Viertel recognition

MIT © Mohammad Abbasi. Persian README: [README-fa.md](README-fa.md).
