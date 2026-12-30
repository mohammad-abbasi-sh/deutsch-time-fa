# Examples

## Saying a time

```console
$ python3 scripts/deutsch_time_fa.py say 14:30
14:30  formal: vierzehn Uhr dreißig  informal: halb drei
ساعت دو و نیم (بعدازظهر)

$ python3 scripts/deutsch_time_fa.py say 3:45
03:45  formal: drei Uhr fünfundvierzig  informal: Viertel vor vier
یک ربع مانده به ساعت چهار (صبح)
regional: dreiviertel vier (regional: south/east)
```

## Parsing a phrase (note the ambiguity)

```console
$ python3 scripts/deutsch_time_fa.py parse halb drei
02:30 / 14:30 (informal) — halb N = half an hour BEFORE N

$ python3 scripts/deutsch_time_fa.py parse vierzehn Uhr dreißig
14:30 (formal)
```

## Checking learner text

```console
$ echo 'Es ist eins Uhr. Wir treffen uns am drei Uhr. halb drei = 3:30.' \
    | python3 scripts/deutsch_time_fa.py check
DTM-01 [error] 'eins uhr': ساعت یک «ein Uhr» است، نه eins Uhr؛ eins فقط عددِ تنهاست. → ein Uhr
DTM-04 [error] 'am drei uhr': برای ساعتِ قرار um می‌آید (um drei Uhr)؛ am برای روز (am Montag) و in برای مدت (in einer Stunde) است. → um drei Uhr
DTM-08 [error] 'halb drei = 3:30': «halb drei» یعنی 02:30 یا 14:30، نه 03:30. تلهٔ halb: نیم‌ساعت مانده به ساعتِ گفته‌شده است. → halb drei = 02:30
```

`fix` repairs the mechanical errors (DTM-01/02/03/04/05/07) and leaves
meaning mismatches (DTM-08) for the learner to decide.

## Drilling

```console
$ python3 scripts/deutsch_time_fa.py quiz --seed 7 --count 4 --level A1
$ python3 scripts/deutsch_time_fa.py anki > deutsch-time.tsv   # 144 cards
```
