"""Simulacao deterministica do leitor, cache e regresso sem equipamento."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from control.real_position import RealPosition, parse_sentence
from control.return_point import ReturnPoint, ReturnPointUnavailable
from functools import reduce
from operator import xor


def wire(payload):
    return "$%s*%02X\r\n" % (payload, reduce(xor, payload.encode()))


def gga(t, lat="3841.500", hdop="0.9", axis="N"):
    return wire(f"GPGGA,{t},{lat},{axis},00908.500,W,1,09,{hdop},20,M,,M,,")


def rmc(t):
    return wire(f"GPRMC,{t},A,3841.500,N,00908.500,W,0,0,121226,,,")


class Scenario(unittest.TestCase):
    def setUp(self):
        self.t = 0
        self.queue = []
        self.gps = RealPosition(self, require_gga=True, clock=lambda: self.t)
        self.home = ReturnPoint(clock=lambda: self.t, max_age_s=self.gps.max_stale_s)

    def readline(self):
        return self.queue.pop(0) if self.queue else ""

    def step(self, t, *lines):
        self.t = t
        self.queue.extend(lines)
        pos = self.gps.position_or_none()
        if pos is not None:
            self.gps.feed_home(self.home)
        return pos

    def fill(self):
        for i in range(5):
            self.step(i, gga("12000%d" % i))

    def test_one_fix_silence(self):
        self.step(0, gga("120000"))
        for t in (.5, 1, 1.5, 2, 2.5, 3, 10):
            self.step(t)
            self.assertEqual(len(self.home.samples), 1)
            self.assertFalse(self.home.check()[0])
        self.assertIsNone(self.step(11))

    def test_stuck_and_reverse(self):
        self.step(0, gga("120000"))
        for t in range(1, 12):
            self.step(t, gga("120000.00"), gga("115959"))
        self.assertEqual(self.gps.fix_age(), 11)
        self.assertFalse(self.home.check()[0])

    def test_midnight_and_identical_positions(self):
        for i, utc in enumerate(["235958", "235959", "000000", "000001", "000002"]):
            self.step(i, rmc(utc), gga(utc), gga(utc + ".000"))
            self.assertEqual(len(self.home.samples), i+1)
            self.assertEqual(self.home.check()[0], i == 4)
        self.assertEqual(self.home.record().fixes, 5)

    def test_freshness_before_and_after_ack(self):
        self.fill()
        self.assertTrue(self.home.check()[0])
        self.t = 6.51
        self.assertRaises(ReturnPointUnavailable, self.home.record)
        self.assertFalse(self.home.check()[0])

    def test_saved_anchor_does_not_authorise_stale_rearm(self):
        self.fill()
        point = self.home.record()
        self.step(8)
        self.assertFalse(self.home.check()[0])
        self.assertRaises(ReturnPointUnavailable, self.home.record)
        self.step(9, gga("120009"))
        self.assertEqual(self.home.record(), point)
        self.assertEqual(len(self.home.samples), 1)

    def test_quality_not_bypassed_by_rmc(self):
        for i in range(6):
            utc = "12000%d" % i
            self.assertIsNone(self.step(i, gga(utc, hdop="8.0"), rmc(utc)))
        self.assertFalse(self.home.check()[0])

    def test_invalid_input_and_recovery(self):
        for lat in ["9100.0", "nan", "inf", "9060", "-100", "9000.01"]:
            self.assertIsNone(parse_sentence(gga("120000", lat)))
        for arg in [dict(axis="X"),dict(axis="W"),dict(hdop="nan")]:
            self.assertIsNone(parse_sentence(gga("120000", **arg)))
        for utc in ["", "240000", "126000", "invalid"]:
            self.assertIsNone(parse_sentence(gga(utc)))
        self.assertIsNotNone(self.step(1, gga("120000")))

    def test_burst_counts_once(self):
        self.step(0, *(gga("12000%d" % i) for i in range(5)))
        self.assertEqual(len(self.home.samples), 1)
        self.assertFalse(self.home.check()[0])

    def test_outlier(self):
        self.fill()
        self.step(5, gga("120005", "3841.600"))
        self.assertFalse(self.home.check()[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
