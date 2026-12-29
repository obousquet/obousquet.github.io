import importlib.util
from pathlib import Path
import sys
import unittest

import math_prose as prose

script = Path(__file__).resolve().parents[1] / ".claude/skills/submission-prep/scripts/ai_slop_preflight.py"
spec = importlib.util.spec_from_file_location("preflight", script)
preflight = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = preflight
spec.loader.exec_module(preflight)


class ProseTests(unittest.TestCase):
    def test_extraction(self):
        self.assertEqual(prose.normalize("ﬁnite con-\n vex de\x02gree"), "finite convex degree")
        stats, _ = prose.measure("Can we bound the degree? We can bound the degree.", terms=["WE"])
        self.assertEqual((stats["median_length"], stats["questions"], stats["terms"]["WE"]), (5, 1, 2))

    def test_sample(self):
        stats, _ = prose.measure("We show this for trees. The next sentence is cut short.", 7)
        self.assertEqual((stats["words"], stats["sentences"]), (7, 1))
        self.assertIsNone(prose.measure("1 + 1 = 2.")[0]["median_length"])

    def test_reference_density(self):
        _, leads = prose.measure("In Section 2 we use Lemma 3 and Lemma 4 to deduce Theorem 5 and then explain the construction in Section 6.")
        self.assertTrue(any("relationship" in hint for hint, _ in leads))
        self.assertFalse(prose.measure("Section 2 proves Theorem 3 using Lemma 1.")[1])

    def test_parallelism(self):
        line = "We first show that the graph has at least three vertices. "
        self.assertEqual(len(prose.measure(line * 2)[1]), 1)
        self.assertTrue(prose.measure("It is straightforward to conclude the proof.")[1])

    def test_many_claims(self):
        clause = "we show that the graph has at least five vertices"
        self.assertTrue(prose.measure(", and ".join([clause]*4) + ".")[1])

    def test_terminology_in_context(self):
        text = "Boundary conditions. Charges paid for repairs. Wire-price matrix. A profile"
        stats, _ = prose.measure(text, jargon=True)
        hits = stats["jargon_review"]
        self.assertEqual([m["term"] for m in hits],
                         ["Boundary", "Charges", "paid", "repairs", "price", "profile"])
        self.assertIn("conditions", hits[0]["context"])
        self.assertNotEqual(hits[0]["check"], hits[-1]["check"])
        self.assertNotIn("jargon_review", prose.measure(text)[0])
        self.assertEqual(prose.measure(text, 2, jargon=True)[0]["jargon_review"][0]["context"],
                         "Boundary conditions.")

    def test_audit(self):
        raw = ("A measure charges a set of positive mass. Boundary conditions.\n"
               "Mark the row. Charge the marked row. Repair the profile.\n"
               "\fThe estimate only controls a subset.\nLemma 2.3. We bound the difference.")
        found = {r["check"]: r for r in prose.audit(raw)}
        self.assertIn("profile", found["terminology"]["terms"])
        self.assertEqual(found["instructions"]["terms"], ["Mark", "Charge", "Repair"])
        self.assertEqual(found["transition"]["page"], 2)
        self.assertIn("subset. | Lemma", found["transition"]["passage"])
        self.assertFalse(prose.audit("The boundary of a set is closed. " * 8))
        self.assertFalse(prose.audit("Example a reader might supply."))

    def test_sample_preserves_full_concordance(self):
        text = ("Decision boundaries determine decision regions.\n" +
                "This argument is complete.\n" * 8 +
                "Decision boundary and decision region.")
        self.assertEqual(len(prose.audit(text)), 1)
        self.assertEqual(len(list(prose.jargon_contexts(text))), 6)

    def test_transition_coverage(self):
        text = "".join(f"Lemma {i}. A statement.\n" + "Some text.\n" * 8 for i in range(10))
        self.assertIn("Lemma 9.", prose.audit(text, 2)[-1]["passage"])

    def test_scattered_and_unwrapped_terms(self):
        text = "Consider a subset of the plane. " * 25 + "Mark the profile and repair the record."
        self.assertEqual(len(prose.audit(text, 1)), 1)
        self.assertFalse(prose.audit("Mark the row.\fCharge the row. Repair it."))
        self.assertFalse(prose.audit("Let x be zero. Here is why. Take y. Set z."))

    def test_preflight(self):
        def blocks(text):
            return any(row[0] == "BLOCK" for row in preflight.scan_patterns(Path("paper.tex"), text))
        self.assertFalse(blocks("Here is a proof. For completeness we fill in the missing case."))
        self.assertTrue(blocks("Here is the revised draft."))
        self.assertTrue(blocks("TODO insert citation"))
        self.assertTrue(blocks("Let me know if you want changes."))
        self.assertFalse(blocks("We used Codex for copyediting."))
        for phrase in ("pivotal", "a robust framework", "opens new avenues"):
            self.assertTrue(prose.PUFF.search(phrase))
            self.assertTrue(any(row[1] == "generic prose" for row in
                                preflight.scan_patterns(Path("paper.tex"), phrase)))


if __name__ == "__main__":
    unittest.main()
