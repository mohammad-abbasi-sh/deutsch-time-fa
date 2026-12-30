"""Tests for deutsch_time_fa — stdlib unittest, no pytest needed.

Run: python3 -m unittest discover -s tests -v
"""
import importlib.util
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENGINE = ROOT / "skills/deutsch-time-fa/scripts/deutsch_time_fa.py"
spec = importlib.util.spec_from_file_location("deutsch_time_fa", ENGINE)
dt = importlib.util.module_from_spec(spec)
sys.modules["deutsch_time_fa"] = dt
spec.loader.exec_module(dt)


class TestSay(unittest.TestCase):
    def test_halb_trap(self):
        self.assertEqual(dt.informal(2, 30), "halb drei")
        self.assertEqual(dt.informal(14, 30), "halb drei")
        self.assertEqual(dt.informal(3, 30), "halb vier")
        self.assertEqual(dt.informal(12, 30), "halb eins")
        self.assertEqual(dt.informal(0, 30), "halb eins")

    def test_quarters(self):
        self.assertEqual(dt.informal(3, 15), "Viertel nach drei")
        self.assertEqual(dt.informal(3, 45), "Viertel vor vier")
        self.assertEqual(dt.regional_variant(3, 45), "dreiviertel vier")
        self.assertIsNone(dt.regional_variant(3, 15))

    def test_around_half(self):
        self.assertEqual(dt.informal(3, 25), "fünf vor halb vier")
        self.assertEqual(dt.informal(3, 35), "fünf nach halb vier")
        self.assertEqual(dt.informal(3, 20), "zwanzig nach drei")
        self.assertEqual(dt.informal(3, 40), "zwanzig vor vier")
        self.assertEqual(dt.informal(3, 5), "fünf nach drei")
        self.assertEqual(dt.informal(3, 55), "fünf vor vier")

    def test_on_the_hour(self):
        self.assertEqual(dt.informal(1, 0), "ein Uhr")
        self.assertEqual(dt.informal(13, 0), "ein Uhr")
        self.assertEqual(dt.informal(0, 0), "zwölf Uhr")
        self.assertEqual(dt.formal(1, 0), "ein Uhr")
        self.assertEqual(dt.formal(14, 20), "vierzehn Uhr zwanzig")
        self.assertEqual(dt.formal(0, 5), "null Uhr fünf")
        self.assertEqual(dt.formal(23, 59), "dreiundzwanzig Uhr neunundfünfzig")

    def test_number_words(self):
        self.assertEqual(dt.number_word(16), "sechzehn")
        self.assertEqual(dt.number_word(17), "siebzehn")
        self.assertEqual(dt.number_word(21), "einundzwanzig")
        self.assertEqual(dt.number_word(30), "dreißig")
        self.assertEqual(dt.number_word(47), "siebenundvierzig")
        with self.assertRaises(ValueError):
            dt.number_word(60)

    def test_persian_gloss(self):
        self.assertIn("دو و نیم", dt.fa_gloss(14, 30))
        self.assertIn("بعدازظهر", dt.fa_gloss(14, 30))
        self.assertIn("نیمه‌شب", dt.fa_gloss(0, 0))


class TestRoundTrip(unittest.TestCase):
    def test_formal_all_day(self):
        for h in range(24):
            for m in range(60):
                parsed = dt.parse_phrase(dt.formal(h, m))
                self.assertIn(f"{h:02d}:{m:02d}", parsed.candidates,
                              dt.formal(h, m))
                if h == 0 or h > 12:
                    self.assertEqual(len(parsed.candidates), 1)

    def test_informal_all_day(self):
        for h in range(24):
            for m in range(60):
                parsed = dt.parse_phrase(dt.informal(h, m))
                self.assertIn(f"{h:02d}:{m:02d}", parsed.candidates,
                              dt.informal(h, m))
                self.assertEqual(len(parsed.candidates), 2)


class TestParse(unittest.TestCase):
    def test_halb(self):
        p = dt.parse_phrase("halb drei")
        self.assertEqual(p.candidates, ["02:30", "14:30"])

    def test_prefixes_stripped(self):
        self.assertEqual(dt.parse_phrase("Es ist halb drei").candidates,
                         ["02:30", "14:30"])
        self.assertEqual(dt.parse_phrase("um Viertel vor vier").candidates,
                         ["03:45", "15:45"])

    def test_regional(self):
        p = dt.parse_phrase("dreiviertel vier")
        self.assertEqual(p.candidates, ["03:45", "15:45"])
        self.assertEqual(p.style, "regional")
        p = dt.parse_phrase("Viertel vier")
        self.assertEqual(p.candidates, ["03:15", "15:15"])

    def test_rejects_garbage(self):
        for bad in ["halb", "drei Katzen", "halb dreizehn", "fünf nach halb"]:
            with self.assertRaises(ValueError, msg=bad):
                dt.parse_phrase(bad)

    def test_parse_clock(self):
        self.assertEqual(dt.parse_clock("24:00"), (0, 0))
        self.assertEqual(dt.parse_clock("9.05"), (9, 5))
        for bad in ["25:00", "9:60", "neun"]:
            with self.assertRaises(ValueError, msg=bad):
                dt.parse_clock(bad)


class TestCheck(unittest.TestCase):
    def rules(self, text):
        return [f.rule for f in dt.check_text(text)]

    def test_each_rule(self):
        self.assertIn("DTM-01", self.rules("Es ist eins Uhr."))
        self.assertIn("DTM-02", self.rules("Es ist halb drei Uhr."))
        self.assertIn("DTM-03", self.rules("Es ist halb nach drei."))
        self.assertIn("DTM-04", self.rules("Wir treffen uns am drei Uhr."))
        self.assertIn("DTM-04", self.rules("Der Kurs ist in halb drei."))
        self.assertIn("DTM-05", self.rules("Es ist drei Stunde."))
        self.assertIn("DTM-06", self.rules("Der Zug kommt um 25:70."))
        self.assertIn("DTM-07", self.rules("Es ist sechszehn Uhr."))
        self.assertIn("DTM-08", self.rules("halb drei = 3:30"))
        self.assertIn("DTM-08", self.rules("Viertel vor vier (4:45)"))
        self.assertIn("DTM-10", self.rules("Es ist Viertel vor halb vier."))

    def test_correct_claims_pass(self):
        self.assertEqual(self.rules("halb drei = 2:30"), [])
        self.assertEqual(self.rules("halb drei = 14:30"), [])
        self.assertEqual(self.rules("Viertel vor vier = 15:45"), [])

    def test_regional_is_warning_only(self):
        findings = dt.check_text("Es ist dreiviertel vier.")
        self.assertEqual([f.rule for f in findings], ["DTM-09"])
        self.assertEqual(findings[0].severity, "warning")

    def test_clean_text(self):
        clean = (ROOT / "tests/fixtures/sample-clean-de.txt").read_text(encoding="utf-8")
        errors = [f for f in dt.check_text(clean) if f.severity == "error"]
        self.assertEqual(errors, [])

    def test_broken_fixture(self):
        broken = (ROOT / "tests/fixtures/sample-de.txt").read_text(encoding="utf-8")
        found = set(self.rules(broken))
        self.assertTrue({"DTM-01", "DTM-02", "DTM-03", "DTM-04", "DTM-08"} <= found)


class TestFix(unittest.TestCase):
    def test_fixes(self):
        self.assertEqual(dt.fix_text("Es ist eins Uhr."), "Es ist ein Uhr.")
        self.assertEqual(dt.fix_text("Es ist halb drei Uhr."), "Es ist halb drei.")
        self.assertEqual(dt.fix_text("Es ist halb nach drei."), "Es ist halb vier.")
        self.assertEqual(dt.fix_text("Wir treffen uns am drei Uhr."),
                         "Wir treffen uns um drei Uhr.")
        self.assertEqual(dt.fix_text("Es ist drei Stunde."), "Es ist drei Uhr.")

    def test_fix_never_touches_mismatch(self):
        # DTM-08 is a meaning error: the learner must decide which side is right.
        self.assertEqual(dt.fix_text("halb drei = 3:30"), "halb drei = 3:30")

    def test_fixed_text_is_clean(self):
        broken = "Es ist eins Uhr. Wir treffen uns am halb drei Uhr."
        errors = [f for f in dt.check_text(dt.fix_text(broken))
                  if f.severity == "error"]
        self.assertEqual(errors, [])


class TestDrill(unittest.TestCase):
    def test_quiz_deterministic(self):
        q1, a1 = dt.quiz(7, 10, "A1")
        q2, a2 = dt.quiz(7, 10, "A1")
        self.assertEqual((q1, a1), (q2, a2))
        self.assertEqual(len(q1), 10)

    def test_anki_deck(self):
        cards = dt.anki_cards()
        self.assertEqual(len(cards), 144)  # 12 hours x every 5 minutes
        self.assertTrue(all(c.count("\t") == 2 for c in cards))
        self.assertTrue(any("halb drei" in c for c in cards))


class TestCli(unittest.TestCase):
    def run_cli(self, *args, stdin=""):
        return subprocess.run([sys.executable, str(ENGINE), *args],
                              input=stdin, capture_output=True, text=True)

    def test_say_parse(self):
        r = self.run_cli("say", "14:30")
        self.assertEqual(r.returncode, 0)
        self.assertIn("halb drei", r.stdout)
        r = self.run_cli("parse", "halb", "drei")
        self.assertIn("02:30 / 14:30", r.stdout)

    def test_check_exit_codes(self):
        r = self.run_cli("check", stdin="Es ist eins Uhr.")
        self.assertEqual(r.returncode, 1)
        r = self.run_cli("check", stdin="Es ist ein Uhr.")
        self.assertEqual(r.returncode, 0)

    def test_bad_input_exit_2(self):
        self.assertEqual(self.run_cli("say", "25:99").returncode, 2)


if __name__ == "__main__":
    unittest.main()
