import unittest
from app.monitor import fixture, summarize

class Monitor(unittest.TestCase):
    def test_sign(self):
        for watts, expected in [(500, "import"), (-1200, "export"), (0, "idle")]:
            msg = fixture()
            msg["points"][1]["value"] = watts
            self.assertEqual(summarize(msg)["direction"], expected)

    def test_bad_samples(self):
        for bad in [{"q":"bad"}, {"age_ms":3001}, {"value":None}, {"value":False}]:
            msg = fixture()
            msg["points"][1].update(bad)
            self.assertFalse(summarize(msg)["available"])

    def test_duplicate(self):
        msg = fixture()
        msg["points"].append(msg["points"][0])
        with self.assertRaises(ValueError):
            summarize(msg)

    def test_version(self):
        with self.assertRaises(ValueError):
            summarize(dict(fixture(), v=2))
