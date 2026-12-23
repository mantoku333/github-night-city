import unittest
from datetime import date, timedelta
from xml.etree import ElementTree

from night_city import render, stats


def days(values):
    start = date(2024, 12, 30)
    return [((start + timedelta(days=i)).isoformat(), v) for i, v in enumerate(values)]


class CalendarTests(unittest.TestCase):
    def test_across_new_year(self):
        total, current, best = stats(days([2, 1, 3, 0]))
        self.assertEqual(total, (6, "TOTAL CONTRIBUTIONS", "SINCE 2024/12/30"))
        self.assertEqual(current[0], 3)
        self.assertEqual(best[2], "12/30 - 01/01")

    def test_break_and_tie(self):
        self.assertEqual(stats(days([1, 0, 0]))[1][0], 0)
        self.assertEqual(stats(days([1, 0, 1]))[2][2], "12/30")

    def test_empty_calendar_and_peak(self):
        for counts in ([0], [1] * 40, [0] * 29 + [234]):
            svg = render(days(counts))
            ElementTree.fromstring(svg)
            self.assertEqual(svg, render(days(counts)))
            self.assertEqual('id="tail"' in svg, any(counts))
            self.assertEqual(svg.count('class="bar"'), 30)

    def test_missing_day(self):
        with self.assertRaises(ValueError):
            render(days([1, 2, 3])[::2])
