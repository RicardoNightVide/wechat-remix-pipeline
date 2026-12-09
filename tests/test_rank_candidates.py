import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "rank_candidates.py"
SAMPLE = Path(__file__).resolve().parents[1] / "scripts" / "sample_candidates.json"


class RankCandidatesTests(unittest.TestCase):
    def run_cli(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in.json"
            target = Path(tmp) / "out.csv"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), str(target)],
                capture_output=True, text=True, check=False,
            )
            content = target.read_text(encoding="utf-8-sig") if target.exists() else ""
            return result, content

    def test_sample_ranks_and_runs(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        result, content = self.run_cli(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PRIORITY", content)

    def test_unknown_spread_cannot_claim_high_score(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["spread_signal"] = "unknown"
        data[0]["scores"]["spread"] = 4
        result, _ = self.run_cli(data)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("caps scores.spread at 3", result.stderr)

    def test_hard_blocker_rejects_even_high_score(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["hard_blockers"] = ["核心研究数据无法追溯"]
        result, content = self.run_cli(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("REJECT", content)
        self.assertIn("核心研究数据无法追溯", content)


    def test_s3_is_lead_only_until_s1_s2_corroboration(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["source_tier"] = "S3"
        result, content = self.run_cli(data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HOLD", content)
        self.assertIn("S3 is a discovery lead only", content)

    def test_malformed_scores_returns_validation_error(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["scores"] = None
        result, _ = self.run_cli(data)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("scores must be an object", result.stderr)


    def test_unhashable_source_tier_returns_validation_error(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["source_tier"] = ["S2"]
        result, _ = self.run_cli(data)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source_tier must be S1/S2/S3", result.stderr)

    def test_unhashable_spread_signal_returns_validation_error(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data[0]["spread_signal"] = ["proxy"]
        result, _ = self.run_cli(data)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("spread_signal must be measured/proxy/unknown", result.stderr)

    def test_duplicate_url_is_rejected(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        duplicate = dict(data[0])
        duplicate["title"] = "另一个标题"
        duplicate["url"] = data[0]["url"] + "?utm_source=test"
        result, content = self.run_cli(data + [duplicate])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(content.count("duplicate URL/title"), 1)


if __name__ == "__main__":
    unittest.main()
