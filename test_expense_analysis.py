import unittest
import pandas as pd
from expense_analysis import clean_expenses

class ExpenseCleaningTests(unittest.TestCase):
    def test_normal_cleaning(self):
        raw = pd.DataFrame([
            ["2026-01-01", " Food ", "Lunch", 100],
            ["2026-01-01", " Food ", "Lunch", 100],
            ["2026-01-02", None, "Snack", 50],
            ["2026-01-03", "Travel", "Bus", None],
        ], columns=["date", "category", "description", "amount"])
        result = clean_expenses(raw)
        self.assertEqual(len(result), 2)
        self.assertIn("Uncategorized", result["category"].tolist())
        self.assertEqual(result["amount"].sum(), 150)

    def test_zero_amount_boundary_is_valid(self):
        raw = pd.DataFrame([["2026-01-01", "Bills", "Free trial", 0]],
                           columns=["date", "category", "description", "amount"])
        result = clean_expenses(raw)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["amount"], 0.0)

    def test_negative_and_invalid_amount_are_removed(self):
        raw = pd.DataFrame([
            ["2026-01-01", "Food", "Valid", 20],
            ["2026-01-02", "Food", "Negative", -5],
            ["2026-01-03", "Food", "Text amount", "abc"],
        ], columns=["date", "category", "description", "amount"])
        result = clean_expenses(raw)
        self.assertEqual(len(result), 1)

    def test_invalid_date_is_removed(self):
        raw = pd.DataFrame([["not-a-date", "Food", "Lunch", 30]],
                           columns=["date", "category", "description", "amount"])
        self.assertTrue(clean_expenses(raw).empty)

    def test_empty_input(self):
        raw = pd.DataFrame(columns=["date", "category", "description", "amount"])
        self.assertTrue(clean_expenses(raw).empty)

    def test_missing_required_column_raises_error(self):
        raw = pd.DataFrame([["2026-01-01", "Food", 10]],
                           columns=["date", "category", "amount"])
        with self.assertRaises(ValueError):
            clean_expenses(raw)

if __name__ == "__main__":
    unittest.main(verbosity=2)
