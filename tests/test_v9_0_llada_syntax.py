"""Unit and replay tests for V9.0 (Exp09: Blind LLaDA2.1-mini syntax & BECDA arbiter)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.exp09_v9_0_llada_syntax import run as exp09
from voynich.evaluation.holdout import HoldoutGuard
from voynich.syntax.llada_scorer import (
    adjust_multiple,
    deterministic_derangement,
    paired_sign_flip,
)
from voynich.transcription import ivtff


class SyntaxMath(unittest.TestCase):
    def test_derangement_deterministic_and_different(self):
        words = ["a", "b", "c", "d", "e", "f"]
        d1 = deterministic_derangement(words, "k1")
        d2 = deterministic_derangement(words, "k1")
        self.assertEqual(d1, d2)
        self.assertEqual(sorted(d1), sorted(words))
        self.assertNotEqual(d1, words)

    def test_sign_flip_positive_and_null(self):
        pos = paired_sign_flip([0.4] * 20, "pos", n_flips=2000)
        self.assertAlmostEqual(pos["mean"], 0.4)
        self.assertLess(pos["p"], 0.002)
        neg = paired_sign_flip([-0.4] * 20, "neg", n_flips=2000)
        self.assertGreater(neg["p"], 0.99)

    def test_multiple_adjustments(self):
        q, b = adjust_multiple([0.001, 0.02, 0.5, 0.8])
        self.assertAlmostEqual(b[0], 0.004)
        self.assertAlmostEqual(b[1], 0.08)
        self.assertEqual(b[2], 1.0)
        self.assertLessEqual(q[0], q[1])
        self.assertLessEqual(q[1], q[2])


class PreregAndHoldout(unittest.TestCase):
    def test_protocol_sha(self):
        self.assertEqual(exp09.check_protocol(), exp09.PROTOCOL_SHA)

    def test_no_drive_paths_in_v9_docs(self):
        import re
        for rel in (
            "docs/adr/ADR-003-llada-and-becda-separation.md",
            "hypotheses/H9.0-llada-blind-syntax.md",
            "docs/tr/v9-0-llada-blind-syntax.md",
            "docs/en/v9-0-llada-blind-syntax.md",
            "experiments/exp09_v9_0_llada_syntax/run.py",
            "src/voynich/syntax/llada_scorer.py",
        ):
            txt = (ROOT / rel).read_text("utf-8")
            self.assertIsNone(re.search(r"[A-Za-z]:\\", txt), f"Drive path found in {rel}")

    def test_blind_prediction_masks_code_and_itemid(self):
        from voynich.evaluation.engine import Decision, Example
        seen_runs = []

        class SpyEngine:
            def predict(self, tenant, examples):
                seen_runs.append([(e.record_id, e.fields["k"]) for e in examples])
                return [
                    Decision(e.record_id, e.fields["k"], 0.5, False, "known_pattern", "", False)
                    for e in examples
                ]

        ex = [
            Example("9r", 423 + i, 1, {"k": f"c{i}"}, code=f"c{i}")
            for i in range(12)
        ]
        bp = exp09.BlindPrediction(SpyEngine())
        out1 = bp.predict("t", ex)
        out2 = bp.predict("t", ex)
        # Restored decisions keep exact original order and record_ids
        self.assertEqual([d.record_id for d in out1], [e.record_id for e in ex])
        self.assertEqual([d.code for d in out1], [f"c{i}" for i in range(12)])
        self.assertEqual(out1, out2)
        # Sent IDs are strictly opaque blind:0:1..12 and order is cryptographically randomized
        self.assertEqual([x[0] for x in seen_runs[0]], [f"blind:0:{i}" for i in range(1, 13)])
        self.assertNotEqual([x[1] for x in seen_runs[0]], [x[1] for x in seen_runs[1]])

    def test_arbiter_ordinals_do_not_leak_labels(self):
        import hashlib
        flips = [
            int.from_bytes(
                hashlib.sha256(f"{exp09.SEED}|arbiter_ord|F2_tur_dict|p:{i}".encode("utf-8")).digest()[:4],
                "big",
            ) & 1
            for i in range(40)
        ]
        self.assertGreater(sum(flips), 5)
        self.assertLess(sum(flips), 35)

    def test_holdout_poisoning_immunity(self):
        zl_path = exp09.find_zl3b_path()
        raw = zl_path.read_bytes()
        guard = HoldoutGuard()
        _, loci_clean, _ = ivtff.parse(raw, guard)
        # Corrupt all Hold-out lines in-memory and confirm permitted loci stay identical
        lines = raw.splitlines(keepends=True)
        poisoned = []
        closed_pages = {p for p, s in guard.status.items() if s == "Prospective Hold-out"}
        for ln in lines:
            if ln.startswith(b"<f"):
                pg = ln[2:].split(b".", 1)[0].split(b">", 1)[0].decode("ascii", "ignore")
                if pg in closed_pages:
                    head = ln.split(b">", 1)[0] + b">\t"
                    poisoned.append(head + b"\xff\xfe\xfd\n")
                    continue
            poisoned.append(ln)
        guard2 = HoldoutGuard()
        _, loci_pois, _ = ivtff.parse(b"".join(poisoned), guard2)
        self.assertEqual(len(loci_clean), len(loci_pois))
        self.assertEqual(guard2.log, [])


class PublishedReplay(unittest.TestCase):
    def test_replay_scores_byte_identical(self):
        scores_csv = exp09.OUT_DIR / "line_scores.csv"
        summary_json = exp09.OUT_DIR / "summary.json"
        if not scores_csv.exists() or not summary_json.exists():
            self.skipTest("Exp09 outputs not yet generated")
        with tempfile.TemporaryDirectory() as tmp:
            out_tmp = Path(tmp) / "out"
            exp09.main(["--replay-scores", str(scores_csv), "--out", str(out_tmp)])
            pub = json.loads(summary_json.read_text("utf-8"))
            rep = json.loads((out_tmp / "summary.json").read_text("utf-8"))
            self.assertEqual(pub["verdict"], rep["verdict"])
            self.assertEqual(pub["primary_tests"], rep["primary_tests"])
            self.assertEqual(pub["sanity"], rep["sanity"])
            self.assertEqual(pub["arbiter"], rep["arbiter"])
            self.assertEqual(pub["holdout_access"], [])


if __name__ == "__main__":
    unittest.main()
