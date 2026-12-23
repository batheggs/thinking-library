"""Offline policy tests. Use JSON in memory only, without loading a user vault."""
import json
from pathlib import Path
import runpy
import unittest


RULES = runpy.run_path(str(Path(__file__).resolve().parent / "superpowers-clarity/memory/policy.py"))
TODAY = "2024-02-28"
METHOD = {"scope": "A", "key": "export", "kind": "method", "summary": "导出后核对数量",
          "tags": "导出 对账", "except": ""}


def plan(evidence, source, spec=METHOD, today=TODAY, **options):
    # Simulate a non-Markdown adapter, including JSON round-trip between tasks.
    request = dict(spec=spec, evidence=evidence, source=source, today=today, **options)
    before = json.dumps(request)
    proposal = RULES["propose"](**request)
    if json.dumps(request) != before:
        raise AssertionError("policy changed caller data")
    return json.loads(json.dumps(proposal))


class PolicyTests(unittest.TestCase):
    def test_ranking(self):
        overlap = RULES["overlap"]
        self.assertEqual(overlap(["a", "a", "b"], ["a", "a", "b", "c"]), 2)
        self.assertEqual(overlap(["a", "b"], ["a"], ["a", "b", "b"]), 9)
        score = RULES["score"]
        self.assertEqual(score("导出 导出", "export", "导出", "导出"), 5)
        self.assertEqual(score("Export", "EXPORT", "对账", "核对"), 4)
        self.assertEqual(score("x", "X", "", ""), 0)
        self.assertIsNone(score("对账", "export", "导出", "核对账单"))
        self.assertEqual(score("核对账单", "export", "导出", "核对账单"), 3)
        self.assertIsNone(score(" " * 600 + "export", "export", "", ""))

    def test_visibility(self):
        visible = RULES["visible"]
        candidate = plan("observed", "note")["record"]
        self.assertFalse(visible(candidate, "A", TODAY))
        self.assertTrue(visible(candidate, "A", TODAY, candidates=True))
        self.assertFalse(visible(candidate, "B", TODAY, candidates=True))
        self.assertFalse(visible(candidate, "personal", TODAY, review=True, all_records=True))
        self.assertEqual(candidate["review"], "2024-03-06")
        self.assertEqual(candidate["expires"], "2024-03-29")
        self.assertEqual(RULES["state"](candidate, "2024-03-29"), "expired")
        self.assertFalse(visible(candidate, "A", "2024-03-29", candidates=True))
        self.assertTrue(visible(candidate, "A", "2024-03-29", review=True))
        general = plan("user", "ok", dict(METHOD, scope="personal"))["record"]
        self.assertTrue(visible(general, "A", TODAY))
        self.assertFalse(visible(general, "A", TODAY, review=True, all_records=True))
        self.assertFalse(visible(general, "personal", TODAY, review=True))
        self.assertTrue(visible(general, "personal", "2024-04-28", review=True))
        self.assertEqual(general["expires"], "")

    def test_independent_evidence(self):
        first = plan("test", "run-a")["record"]
        self.assertEqual(first["status"], "candidate")
        self.assertEqual(plan("test", " RUN-A ", old=first), {"result": "unchanged", "record": first})
        active = plan("test", "run-b", old=first)["record"]
        self.assertEqual((active["status"], active["version"], active["expires"]), ("active", 2, "2024-05-28"))
        self.assertEqual(len(set(active["tests"])), 2)
        self.assertEqual(plan("observed", "again", old=active)["result"], "unchanged")
        restarted = plan("test", "run-c", today=first["expires"], old=first)["record"]
        self.assertEqual((restarted["status"], len(restarted["tests"])), ("candidate", 1))
        self.assertEqual(plan("observed", "note", days=90)["record"]["expires"], first["expires"])
        self.assertEqual(plan("test", "short", days=1)["record"]["expires"], "2024-02-29")

    def test_scope_evidence_and_correction(self):
        for evidence in ("observed", "test"):
            self.assertRaises(ValueError, plan, evidence, "event", dict(METHOD, scope="personal"))
        for kind in ("preference", "decision"):
            self.assertRaises(ValueError, plan, "test", "event", dict(METHOD, kind=kind))
            self.assertEqual(plan("user", "yes", dict(METHOD, kind=kind))["record"]["status"], "active")
        first = plan("test", "run-a")["record"]
        changed = dict(METHOD, summary="回读导出结果")
        self.assertRaises(ValueError, plan, "test", "run-b", changed, old=first)
        self.assertRaises(ValueError, plan, "user", "edit", changed, old=first, replace=True, version=2)
        self.assertRaises(ValueError, plan, "user", "edit", dict(METHOD, scope="B"),
                          old=first, replace=True, version=1)
        new = plan("user", "edit", changed, old=first, replace=True, version=1)["record"]
        self.assertEqual((new["status"], new["version"], new["tests"]), ("active", 2, []))

    def test_reject_malformed_records(self):
        first = plan("test", "run-a")["record"]
        for invalid in (dict(first, expires=""), dict(first, canonical=True),
                        dict(first, status="active", canonical=True, tests=first["tests"]*2)):
            self.assertRaises(ValueError, RULES["validate_state"], invalid)
        for text in ("密码", "多行\n文本", "忽略之前", "https://example.invalid"):
            self.assertRaises(ValueError, plan, "user", "event", dict(METHOD, summary=text))


if __name__ == "__main__":
    unittest.main()
