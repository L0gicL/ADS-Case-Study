import unittest
from datetime import date

from maintenance_service import MaintenanceService
from reservation_service import ReservationService


class BusinessRuleTests(unittest.TestCase):
    def test_reservation_overlap_examples(self):
        existing_start = date(2027, 1, 11)
        existing_end = date(2027, 1, 13)

        examples = [
            ("davor", date(2027, 1, 8), date(2027, 1, 9), False),
            ("Überschneidung am Anfang", date(2027, 1, 10), date(2027, 1, 12), True),
            ("liegt innerhalb", date(2027, 1, 11), date(2027, 1, 12), True),
            ("umschließt den bestehenden Termin", date(2027, 1, 10), date(2027, 1, 14), True),
            ("direkt danach", date(2027, 1, 13), date(2027, 1, 15), False),
        ]

        for name, start, end, expected in examples:
            with self.subTest(fall=name):
                actual = ReservationService.overlaps(
                    start,
                    end,
                    existing_start,
                    existing_end,
                )
                self.assertEqual(actual, expected)

    def test_calculates_next_maintenance_date(self):
        actual = MaintenanceService.calculate_next(
            date(2026, 1, 15),
            90,
            date(2026, 12, 7),
        )

        self.assertEqual(actual, date(2027, 1, 10))


if __name__ == "__main__":
    unittest.main()