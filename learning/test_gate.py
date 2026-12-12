import json
from pathlib import Path
import subprocess
import sys
import unittest

from gate import canonical_source, manifest

ROOT = Path(__file__).resolve().parent
HOLD = [{"group": "evaluation", "source": "https://example.org/evaluation"}]


def row(**overrides):
    r = dict(id="candidate-1", group="training", source="https://example.org/observation",
             payload_sha256="a"*64, reviewed=True, training_opt_in=True, license="CC0-1.0")
    return {**r, **overrides}


class GateTest(unittest.TestCase):
    def test_json_cli(self):
        out = subprocess.check_output([sys.executable, str(ROOT/"gate.py"),
              str(ROOT/"fixtures/candidates.json"), str(ROOT/"fixtures/holdouts.json")])
        m = json.loads(out)
        self.assertEqual((m["eligible_count"], m["rejected_count"]), (1, 2))
        self.assertEqual(m["rejection_reasons"], {"held_out_group": 1, "license_not_allowed": 1, "not_reviewed": 1, "opt_in_missing": 1})
        self.assertNotIn(b"example.org", out)
        self.assertNotIn(b"synthetic", out)
        self.assertNotIn(b"a"*64, out)

    def test_truthiness_and_schema(self):
        m = manifest([row(reviewed=1, training_opt_in="true", license=["CC0-1.0"]),
                      row(id="bad-schema", source="https://example.org/other", payload_sha256="b"*64, extra="private sample")], HOLD)
        self.assertEqual(m["eligible_count"], 0)
        self.assertEqual(m["rejection_reasons"], {"invalid_schema": 1, "license_not_allowed": 1, "not_reviewed": 1, "opt_in_missing": 1})

    def test_holdout_group_and_source(self):
        m = manifest([row(group="evaluation"),
                      row(id="candidate-2", payload_sha256="b"*64, source="https://WWW.example.org/evalu%61tion/")], HOLD)
        self.assertEqual(m["rejection_reasons"], {"held_out_group": 1, "held_out_source": 1})
        for invalid in ([], [{}], [{"group": "evaluation", "source": "http://bad.example.org/x"}]):
            with self.assertRaises(ValueError):
                manifest([row()], invalid)

    def test_duplicate_all_rows(self):
        m = manifest([row(), row(source="https://www.EXAMPLE.org/observation/", reviewed=False),
                      row(id="candidate-2", source="https://example.org/observation-2")], HOLD)
        self.assertEqual(m["eligible_count"], 0)
        self.assertEqual(m["rejection_reasons"], {"duplicate_id": 2, "duplicate_payload": 3,
                                                "duplicate_source": 2, "not_reviewed": 1})

    def test_hash_stable_and_binds_input_and_holdouts(self):
        a = row()
        b = row(id="candidate-2", payload_sha256="b"*64, source="https://example.org/two")
        registry = HOLD + [{"group": "other", "source": "https://example.org/other"}]
        baseline = manifest([a,b], registry)
        self.assertEqual(baseline, manifest([b,a], registry[::-1]))
        self.assertNotEqual(baseline["snapshot_sha256"], manifest([a], registry)["snapshot_sha256"])
        self.assertNotEqual(baseline["snapshot_sha256"], manifest([a,b], HOLD)["snapshot_sha256"])

    def test_reject_ambiguous_or_private_urls(self):
        for url in ("http://example.org/x", "https://127.0.0.1/x", "https://lab.internal/x",
                    "https://user@example.org/x", "https://example.org/x#token", "https://example.org/x?token=abcd",
                    "https://example.org/%2e%2e/x", "https://example.org/a%2Fb",
                    "https://example.org:8443/x", "https://example.org/%00x", "https://example.org/x\\y"):
            self.assertIsNone(canonical_source(url), url)
        self.assertEqual(canonical_source("https://WWW.Example.org/p%61per/"), "https://example.org/paper")


if __name__ == "__main__":
    unittest.main()
