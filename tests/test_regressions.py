"""Regression tests for preference interpretation and score boundaries."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


class RegressionTests(unittest.TestCase):
    def test_weight_is_not_a_budget(self):
        for text in ('under 1.5 kg', 'no more than 1.5 kg', 'around 1,5 kg'):
            with self.subTest(text=text):
                values = main.interpret_request(text)['values']
                self.assertEqual(values['budget'], 1500)
                self.assertEqual(values['weight'], 1.5)
                self.assertFalse(values['strict_budget'])

    def test_non_currency_units(self):
        for text in ('under 16 GB', 'around 80 Wh', 'under 75%'):
            with self.subTest(text=text):
                self.assertEqual(main.interpret_request(text)['values']['budget'], 1500)

    def test_currency_formats(self):
        for text, expected in (('CHF 950', 950), ('950 CHF', 950),
                               ('budget of 1,200', 1200), ('around 1.2k CHF', 1200),
                               ("budget 1'200 CHF", 1200), ('around 1 200 CHF', 1200),
                               ('CHF 950.50', 950.5)):
            with self.subTest(text=text):
                self.assertEqual(main.interpret_request(text)['values']['budget'], expected)

    def test_budget_phrasing(self):
        for text, expected in (('under 950 CHF', False), ('around 950 CHF', False),
                               ('at most 950', True), ('no more than CHF 950', True),
                               ('no more than 1.5 kg, around 950 CHF', False)):
            with self.subTest(text=text):
                values = main.interpret_request(text)['values']
                self.assertEqual(values['budget'], 950)
                self.assertEqual(values['strict_budget'], expected)

    def test_negative_gaming(self):
        for text in ('no gaming, just office work', 'not for gaming',
                     'I do not want a gaming laptop'):
            with self.subTest(text=text):
                values = main.interpret_request(text, {'workload': 'gaming'})['values']
                self.assertEqual(values['workload'], 'general')
        self.assertEqual(main.interpret_request('not for gaming but CAD')['values']['workload'], 'gaming')

    def test_negative_os(self):
        result = main.interpret_request('I do not want Windows', {'os': 'Windows'})
        self.assertEqual(result['values']['os'], 'Any')
        self.assertTrue(any('not a supported filter' in msg for msg in result['mapped']))
        self.assertEqual(main.interpret_request('not Windows, macOS')['values']['os'], 'macOS')

    def test_high_performance_targets(self):
        values = [main.performance_membership(95, target) for target in range(95, 101)]
        self.assertTrue(all(a > b for a, b in zip(values, values[1:])))
        for target in range(20, 101):
            curve = [main.performance_membership(value, target) for value in range(101)]
            self.assertTrue(all(0 <= x <= 1 for x in curve))
            self.assertTrue(all(a <= b + 1e-12 for a, b in zip(curve, curve[1:])))
            self.assertAlmostEqual(curve[-1], 1)

    def test_original_performance_curve(self):
        for target in range(20, 96):
            low = target * .6
            for value in range(101):
                if value <= low:
                    original = .15 * value / low
                elif value <= target:
                    original = .15 + .67 * (value - low) / (target - low)
                else:
                    original = .82 + .18 * (value - target) / (100 - target)
                self.assertAlmostEqual(main.performance_membership(value, target), original)

    def test_flexible_budget_keeps_better_alternative(self):
        prefs = main.Preferences(900, 85, 2.5, {'Price': 1, 'Performance': 5})
        affordable = main.Laptop('A', 900, 55, 2, 'Windows', '')
        better = main.Laptop('B', 1000, 95, 2, 'Windows', '')
        self.assertEqual(main.rank_laptops([affordable, better], prefs)[0]['laptop'], better)
        strict = replace(prefs, strict_budget=True)
        self.assertEqual([r['laptop'] for r in main.rank_laptops([affordable, better], strict)], [affordable])

    def test_unknown_criterion(self):
        prefs = main.Preferences(900, 80, 2, {'Unknown': 5})
        with self.assertRaises(ValueError):
            main.rank_laptops([], prefs)

    def test_invalid_csv_rows(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'laptops.csv'
            with path.open('w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['name', 'price_chf', 'weight_kg', 'operating_system', 'performance'])
                writer.writerows([['Valid', 900, 2, 'Windows', 70],
                                  ['Bad price', -1, 2, 'Windows', 70],
                                  ['Bad weight', 900, 'nan', 'Windows', 70],
                                  ['Bad index', 900, 2, 'Windows', 101]])
            self.assertEqual(len(main.load_laptops(path)), 1)
            self.assertEqual(len(main.LOAD_WARNINGS), 3)
        main.load_laptops()


if __name__ == '__main__':
    unittest.main()
