"""Offline invariants. No language model, GPU or API credentials required."""

import argparse
import json
import unittest

from rca.audit import SUITE
from rca.data import speed
from rca.game import BUCKET, BUILD, Q, parse, score
from rca.metrics import WEIGHTS, Estimates, decode_rate, describe, weighted
from rca.report import public_trial, speed_pct
from rca.roster import MODELS, TIDS, TOTAL, seats
from rca.run import setup
from rca.tables import task_guide


def state(win=False, progress=0.0, errors=0, severe=False):
    return dict(win=win, progress=progress, errors=errors, severe=severe, ads=0)


class Rules(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(BUILD, SUITE)
        self.assertEqual(list(Q), TIDS)
        self.assertEqual(len(seats()), 63)
        self.assertEqual(len(set(seats())), len(seats()))
        self.assertFalse(any("ultra" in x for x in seats()))
        self.assertEqual(TOTAL, 72)
        self.assertEqual({k: v[2] for k, v in BUCKET.items()}, WEIGHTS)
        self.assertAlmostEqual(sum(WEIGHTS.values()), 1)

    def test_strata_slots(self):
        from rca.launch import cache_size

        self.assertEqual(cache_size("auto"), "auto")
        self.assertEqual(cache_size("768"), 768)
        for invalid in ("0", "-1", "automatic", "768.0"):
            with self.assertRaises(argparse.ArgumentTypeError):
                cache_size(invalid)

    def test_cache_resume(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from rca import launch
        from rca.data import put

        with TemporaryDirectory() as d, patch.object(launch, "HOME", Path(d)):
            d = Path(d)
            launch.check_cache_resume("stock", "auto", d)
            put(d / "scores/stock_off/1-E01.json", {"seat": "stock_off"})
            put(d / "profile.json", {"args": ["--expert-cache", "768"]})
            launch.check_cache_resume("stock", 768, d)
            with self.assertRaises(ValueError):
                launch.check_cache_resume("stock", "auto", d)
            launch.check_cache_resume("devin", "auto", d)

    def test_pass_and_progress(self):
        target = Q["E01"]["ref"]
        self.assertEqual(score("E01", state(True, 1), target)["score"], 100)
        self.assertEqual(score("E01", state(True, 1, 2), target * 2)["score"], 91)
        self.assertEqual(score("E01", state(True, 1, 2), target, 1)["score"], 94)
        self.assertEqual(score("E01", state(False, 0.5), 2)["score"], 10)
        self.assertEqual(score("E01", state(False, 1), 20)["score"], 20)
        self.assertEqual(score("E01", state(), 0)["score"], 0)
        self.assertEqual(score("R01", state(True, 1, 0, True), 1)["score"], 0)

    def test_action_parser(self):
        self.assertEqual(parse('[["click",2,5],["wait"]]'), [["click", 2, 5], ["wait"]])
        self.assertEqual(parse('hidden</think>\n["done"]'), [["done"]])
        for t in ("", "text", "[]", "[3]", '[["wait"],["wait"],["wait"],["wait"],["wait"]]', None):
            self.assertEqual(parse(t), [["invalid"]])

    def test_equal_trials(self):
        rows = [
            dict(
                tid=t,
                rd=d,
                score=100 if t[0] == "R" else 0,
                ok=t[0] == "R",
                severe=False,
                ads=0,
                invalid=0,
                reason="success" if t[0] == "R" else "stop",
                elapsed=3,
            )
            for d in (1, 2, 3)
            for t in TIDS
        ]
        self.assertAlmostEqual(weighted(rows), 40)
        self.assertEqual(describe(rows)["full"], 8)
        self.assertEqual(describe(rows)["rounds"], [40, 40, 40])
        estimate = Estimates({"jc_off": rows})
        self.assertEqual(estimate.remaining("jc", "off"), 0)
        self.assertEqual(estimate.remaining("q9", "off"), 216)
        self.assertIsNone(estimate.remaining("flash", "off"))

    def test_estimate_transfer(self):
        def trials(seconds):
            return [dict(tid=tid, rd=rd, elapsed=seconds) for rd in range(1, 4) for tid in TIDS]

        observed = Estimates({"jc_low": trials(4), "devin_low": trials(40), "jc_off": trials(2)})
        self.assertGreater(observed.remaining("stock", "low"), 9 * observed.remaining("iq3", "low"))
        self.assertGreater(observed.remaining("stock", "high"), 9 * observed.remaining("iq3", "medium"))
        self.assertEqual(observed.remaining("jc", "off"), 0)
        self.assertLess(observed.remaining("q9", "off"), observed.remaining("q9", "on"))
        self.assertIsNone(observed.remaining("flash", "low"))

        # A slower model with an equivalent profile is a closer estimate than
        # an unrelated MTP model on the same engine. A measured task wins.
        history = {"muse_low": trials(40), "jc_low": trials(4)}
        profiles = Estimates(history)
        self.assertGreater(profiles.remaining("museu", "low"), profiles.remaining("iq3", "low"))
        self.assertGreater(profiles.remaining("muse", "high"), profiles.remaining("jc", "medium"))
        partial = Estimates({**history, "museu_low": trials(2)[:1]})
        self.assertLess(partial.seconds("museu", "low", TIDS[0]), 4)

    def test_task_guide(self):
        def row(label, gib, seconds, passed=3, severe=0, lane="gpu"):
            return dict(
                short=label,
                effort="test",
                lane=lane,
                tasks=[passed] * len(TIDS),
                task_forbidden=[severe] * len(TIDS),
                task_seconds=[seconds] * len(TIDS),
                gpu_gib=gib,
            )

        cloud = row("cloud", None, 0.1, lane="api")
        data = dict(questions=Q, seats=[cloud])
        self.assertFalse(task_guide(data))
        data["seats"] += [row("partial", 1, 0.1, 2, 1), row("stopped", 2, 0.2, 0)]
        self.assertIn("| 0/2 | 1/6 | — | — |", task_guide(data)[-2])
        data["seats"] += [
            row("light", 6, 8.0),
            row("lighter-tie", 6, 9.0),
            row("fast", 8, 3.0),
            row("faster-tie", 10, 3.0),
        ]
        lines = [line for line in task_guide(data) if line.startswith("| [")]
        self.assertEqual(len(lines), len(TIDS))
        for tid, line in zip(TIDS, lines):
            self.assertIn(f"/{tid}.png)", line)
            self.assertIn("| 4/6 | 1/18 | light · test · 6.00 GiB | fast · test · 3.0 秒 |", line)

    def test_relative_speed(self):
        rr = [dict(decoded=10, decode_s=0.5), dict(decoded=120, decode_s=6.0)]
        self.assertEqual(decode_rate(rr), 20)
        self.assertEqual(speed(rr), 20)
        self.assertEqual(speed_pct(rr, 20), 100)
        self.assertEqual(speed_pct(rr, 40), 50)
        self.assertIsNone(speed_pct(rr, None))
        self.assertIsNone(speed_pct([{}], 20))

    def test_redaction(self):
        sample = dict(
            tps=300,
            private="private_key",
            token="token",
            prompt="text",
            actions=[],
            points={},
            turns=[],
            gpu_peak=8192,
            gpu_delta=2048,
            decoded=40,
            decode_s=0.5,
        )
        out = public_trial(sample, 80)
        self.assertEqual(out["speed_pct"], 100)
        self.assertEqual(out["gpu_gib"], 2)
        self.assertNotIn("tps", out)
        self.assertFalse(set(out) & set("decoded decode_s turns token private prompt".split()))

    def test_visual_payload(self):
        frame = b"same test image"
        seen = set()
        for k, m in MODELS.items():
            if m["engine"] == "Codex":
                continue
            configs = set()
            for level in m["efforts"]:
                req = setup(k, level, "TEST", frame, k)
                seen.add(json.dumps(req.pop("messages"), ensure_ascii=False))
                configs.add(json.dumps(req, sort_keys=True))
                self.assertEqual(req["max_tokens"], 1536)
                self.assertNotIn("tools", req)
            self.assertEqual(len(configs), len(m["efforts"]))
        self.assertEqual(len(seen), 1)


if __name__ == "__main__":
    unittest.main()
