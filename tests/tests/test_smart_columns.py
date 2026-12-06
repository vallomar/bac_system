import unittest

from utils.smart_columns import clean_col_name, detect_columns


class CleanColNameTests(unittest.TestCase):
    def test_lowercases_trims_and_replaces_underscores(self):
        self.assertEqual(clean_col_name("  Nom_FR "), "nom fr")

    def test_collapses_repeated_whitespace(self):
        self.assertEqual(clean_col_name("Moy   Bac"), "moy bac")

    def test_accepts_non_string_values(self):
        self.assertEqual(clean_col_name(2024), "2024")


class DetectColumnsTests(unittest.TestCase):
    def test_detects_score_and_decision_columns(self):
        found = detect_columns(["Nom_FR", "Moy Bac", "Decision"])
        self.assertEqual(found["name_fr"], "Nom_FR")
        self.assertEqual(found["score"], "Moy Bac")
        self.assertEqual(found["decision"], "Decision")

    def test_detects_arabic_name_column(self):
        found = detect_columns(["الاسم الكامل"])
        self.assertEqual(found["name_ar"], "الاسم الكامل")

    def test_unrelated_columns_are_ignored(self):
        self.assertEqual(detect_columns(["foo", "bar"]), {})

    def test_empty_input(self):
        self.assertEqual(detect_columns([]), {})


if __name__ == "__main__":
    unittest.main()
