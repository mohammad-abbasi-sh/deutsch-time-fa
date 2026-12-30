---
name: deutsch-time-fa
description: German clock time for Persian speakers — say and parse halb drei / Viertel vor / fünf vor halb deterministically, check learner text for clock mistakes (eins Uhr, am drei Uhr, halb nach drei), explain the halb reversal in Persian, drill with quizzes and export Anki cards. Use whenever German clock time, appointments or schedules come up for a Persian-speaking learner.
license: MIT
---

# German clock time for Persian speakers — the halb reversal, handled

Persian says «دو و نیم» — half an hour *past* two. German says the
opposite: **halb drei** is half an hour *before* three, i.e. **2:30,
not 3:30**. That reversal, plus *Viertel vor/nach*, *fünf vor halb*,
*ein Uhr* (not *eins Uhr*) and *um drei Uhr* (not *am/in drei Uhr*),
is exactly where Persian-speaking learners — and agents answering from
memory — slip, and a missed appointment is the price.

This skill makes clock time **deterministic**: a zero-dependency Python
engine generates, parses and checks it, with every explanation in Persian.

## Rules for the agent

1. **Never convert a German clock phrase from memory.** Run the tool
   (pure stdlib, no downloads, no API):
   ```bash
   python3 scripts/deutsch_time_fa.py say 14:30        # formal + informal + Persian
   python3 scripts/deutsch_time_fa.py parse halb drei  # 02:30 / 14:30
   python3 scripts/deutsch_time_fa.py explain 14:25    # Persian breakdown
   python3 scripts/deutsch_time_fa.py check lesson.txt # DTM-01..DTM-10 audit
   python3 scripts/deutsch_time_fa.py fix lesson.txt   # safe fixes only
   python3 scripts/deutsch_time_fa.py quiz --seed 7 --level A1
   python3 scripts/deutsch_time_fa.py anki > deck.tsv
   ```
2. **halb N = half an hour before N.** If the learner writes
   `halb drei = 3:30`, that is the classic trap — correct it with the
   Persian explanation from `explain`, do not just give the answer.
3. **12-hour phrases are ambiguous.** `halb drei` is 02:30 *or* 14:30;
   ask for context (morning/afternoon) instead of silently picking one.
   Formal 24-hour forms (`vierzehn Uhr dreißig`) are unambiguous.
4. **Appointments take `um`** (um drei Uhr). `am` is for days
   (am Montag), `in` for durations (in einer Stunde = in one hour).
5. **Uhr vs Stunde:** Uhr is the clock (Es ist drei Uhr), Stunde is a
   duration (drei Stunden = three hours long).
6. **Regional forms are labelled, not taught as default:**
   `dreiviertel vier` (= Viertel vor vier) is south/east regional;
   in exams and formal speech prefer `Viertel vor vier`.
7. When checking learner text, report rule IDs (DTM-01…) with the
   Persian message; never auto-fix a meaning mismatch (DTM-08) —
   the learner must decide which side they meant.

## The system in one table

| Digital | Informal | Persian |
|---|---|---|
| 3:00 | drei Uhr | ساعت سه |
| 3:05 | fünf nach drei | سه و پنج دقیقه |
| 3:15 | Viertel nach drei | سه و ربع |
| 3:25 | fünf vor halb vier | پنج دقیقه مانده به سه و نیم |
| 3:30 | **halb vier** | سه و نیم |
| 3:35 | fünf nach halb vier | پنج دقیقه گذشته از سه و نیم |
| 3:45 | Viertel vor vier | یک ربع مانده به چهار |
| 3:55 | fünf vor vier | پنج دقیقه مانده به چهار |

Formal (timetables, offices): 14:20 = *vierzehn Uhr zwanzig* —
hour + Uhr + minute, no halb/Viertel ever.

Full rules: `references/rules.md`. Worked examples: `references/examples.md`.
