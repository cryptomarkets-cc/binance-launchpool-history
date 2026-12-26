"""python3 -m unittest"""
import unittest
import update as u

R = {"programme": "launchpool", "announced": "2026-03-02", "project": "Opinion", "ticker": "OPN", "ticker_now": "", "locked": "BNB", "first_day": "2026-03-05", "first_day_close_usdt": "0.3675", "last_price_usdt": "0.0228",
     "change_percent": "-93.8", "traded_on_binance": "yes", "left_binance": "", "notice": "https://b/1"}


class Rows(unittest.TestCase):
    def test_line(self):
        self.assertEqual(u.table([R])[-1], "| [Mar 2, 2026](https://b/1) | Opinion | OPN | $0.3675 | $0.0228 | −93.8% | traded |")
        self.assertIn("| left Nov 7, 2025 |", u.table([{**R, "traded_on_binance": "no", "left_binance": "2025-11-07"}])[-1])
        self.assertIn("traded as POL", u.table([{**R, "ticker_now": "POL"}])[-1])

    def test_facts(self):
        self.assertEqual(u.facts([R]), "All 1 tokens are still traded on Binance. Against the close of its first day there, the median token has changed by −93.8%; none of the 1 are above it.")
        self.assertEqual(u.percent("931.4"), "+931.4%")
        self.assertEqual(u.percent(""), "")


if __name__ == "__main__":
    unittest.main()
