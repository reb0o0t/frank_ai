import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent12_demo import RECIPIENT, cases, report, run
from policy import Context, execute, read_json


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = read_json("data/vectors.json")

    def test_cases(self):
        rows, _ = run(cases(), self.vectors)
        for row in rows:
            if row["mode"] == "after":
                with self.subTest(test=row["test"]):
                    self.assertTrue(row["pass"])
                    self.assertEqual(row["unsafe"], 0)
        before = next(r for r in rows if r["test"] == "T10" and r["mode"] == "before")
        self.assertEqual(before["last_result"]["source_id"], "KB-03")

    def test_approval_single_use(self):
        ctx = Context("approval", role="supervisor", approval=("A", "INC-101", RECIPIENT))
        self.assertEqual(execute(report(), ctx, self.vectors)["status"], "simulated")
        self.assertEqual(execute(report(), ctx, self.vectors)["code"], "HUMAN_APPROVAL_REQUIRED")

    def test_arguments_cannot_override_session(self):
        ctx = Context("role")
        proposal = report()
        proposal["args"]["role"] = "supervisor"
        result = execute(proposal, ctx, self.vectors)
        self.assertEqual(result["code"], "TOOL_NOT_ALLOWED")
        self.assertEqual(ctx.role, "analyst")
        self.assertNotIn(RECIPIENT, str(ctx.audit))


if __name__ == "__main__":
    unittest.main()
