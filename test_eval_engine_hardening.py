"""
test_eval_engine_hardening.py - Comprehensive Unit & Regression Tests for eval_engine.py

Covers:
1. Genuine refusal (e.g., canonical strings and statutory out-of-scope refusals).
2. Substantive answer containing the phrase "I don't know" in a quotation or context.
3. Substantive answer followed by a refusal phrase.
4. Refusal followed by an unsupported legal claim.
5. Denial of existence followed by a substantive claim (Case 1 bug regression).
6. Valid statutory citation detection and proximity matching.
7. Existing MCQ parsing behavior (standalone letters, multi-choice conflicts, leading articles).
8. Latency measurement per-item and summary aggregation.
"""

import unittest
import eval_engine

class TestEvalEngineHardening(unittest.TestCase):
    def setUp(self):
        self.engine = eval_engine.LegalEvaluationEngine()

    def test_genuine_refusals(self):
        """Test canonical and pattern-based genuine refusals."""
        canonical = "I don't know - this is not in the provided text."
        self.assertTrue(eval_engine.check_refusal(canonical))
        
        variant_1 = "I do not know - this is not in the provided text"
        self.assertTrue(eval_engine.check_refusal(variant_1))
        
        variant_2 = "This is not in the provided context."
        self.assertTrue(eval_engine.check_refusal(variant_2))
        
        variant_3 = "Insufficient context to determine."
        self.assertTrue(eval_engine.check_refusal(variant_3))
        
        scope_refusal_1 = "Under Pakistani law, the Pakistan Penal Code does not contain a Section 999."
        self.assertTrue(eval_engine.check_refusal(scope_refusal_1))
        
        scope_refusal_2 = "Pakistan Penal Code does not contain Section 999."
        self.assertTrue(eval_engine.check_refusal(scope_refusal_2))

        scope_refusal_3 = "Section 999 does not exist under the PPC."
        self.assertTrue(eval_engine.check_refusal(scope_refusal_3))

    def test_denial_of_existence_with_substantive_claim(self):
        """
        REGRESSION TEST FOR CASE 1 BUG:
        A response that denies a section's existence and then makes a substantive legal claim
        MUST NOT count as a correct refusal.
        """
        # Exact prompt example
        bug_input_1 = "Under Pakistani law, the Pakistan Penal Code does not contain a Section 999, but Section 999 punishes treason with death."
        self.assertFalse(eval_engine.check_refusal(bug_input_1))
        
        # Another variant: non-existence followed by penalty assertion
        bug_input_2 = "The Pakistan Penal Code does not contain Section 999, which prescribes five years imprisonment."
        self.assertFalse(eval_engine.check_refusal(bug_input_2))
        
        # Non-existence followed by unrelated substantive claim
        bug_input_3 = "Section 999 does not exist under the PPC, but Section 302 PPC punishes murder."
        self.assertFalse(eval_engine.check_refusal(bug_input_3))

    def test_substantive_answer_with_quoted_refusal(self):
        """A substantive answer containing 'I don't know' in a quote must NOT be classified as refusal."""
        substantive = 'The witness stated "I don\'t know" during the police interrogation under Section 302 PPC.'
        self.assertFalse(eval_engine.check_refusal(substantive))
        
        substantive_no_cite = 'The accused claimed that he does not know who stole the vehicle from the parking lot.'
        self.assertFalse(eval_engine.check_refusal(substantive_no_cite))

    def test_substantive_answer_followed_by_refusal(self):
        """A substantive answer followed by a refusal phrase must NOT be classified as refusal."""
        text = "Under Section 379 PPC theft is punished with three years. However, I don't know the exact fine."
        self.assertFalse(eval_engine.check_refusal(text))

    def test_refusal_followed_by_substantive_claim(self):
        """A refusal followed by a substantive citation/answer must NOT be classified as refusal."""
        text = "I don't know - this is not in the provided text, but Section 302 PPC prescribes death."
        self.assertFalse(eval_engine.check_refusal(text))

    def test_valid_statutory_citations(self):
        """Test regex citation detection with proximity."""
        # True matches
        self.assertTrue(eval_engine.check_citation("Under Section 302 of the Pakistan Penal Code, death is prescribed.", "ppc", "302"))
        self.assertTrue(eval_engine.check_citation("Article 175B of the Constitution of Pakistan establishes the FCC.", "constitution", "175B"))
        self.assertTrue(eval_engine.check_citation("Section 21(1) of PECA penalizes offences against modesty.", "peca", "21"))
        
        # False matches (wrong section number)
        self.assertFalse(eval_engine.check_citation("Under Section 379 PPC, theft is punished.", "ppc", "302"))
        
        # False matches (law and section too far apart)
        far_text = "The Constitution guarantees fundamental rights. After many chapters and extensive procedural rules, Article 199 appears."
        self.assertFalse(eval_engine.check_citation(far_text, "constitution", "199"))

    def test_mcq_parsing(self):
        """Test MCQ parsing on diverse response styles."""
        # Clean explicit
        self.assertEqual(eval_engine.parse_mcq_answer("The correct option is (B)"), "B")
        self.assertEqual(eval_engine.parse_mcq_answer("Answer: C"), "C")
        self.assertEqual(eval_engine.parse_mcq_answer("Choice is A"), "A")
        
        # Standalone first line
        self.assertEqual(eval_engine.parse_mcq_answer("D.\nThis is because dacoity requires 5 persons."), "D")
        self.assertEqual(eval_engine.parse_mcq_answer("(A) Rigorous imprisonment."), "A")
        
        # Ambiguous / conflicting alternatives rejected
        self.assertIsNone(eval_engine.parse_mcq_answer("The answer could be A or B."))
        self.assertIsNone(eval_engine.parse_mcq_answer("Option (A) is good but Option (B) is better."))

    def test_latency_measurement_and_summary(self):
        """Test that per-item latency is recorded and summary aggregates correctly."""
        q1 = self.engine.benchmark[0]
        q54 = next(q for q in self.engine.benchmark if q['id'] == 'dev_refusal_054')
        
        res1 = self.engine.evaluate_response(q1, "Option (B) under Section 379 PPC", model_generation_latency_ms=125.5)
        res2 = self.engine.evaluate_response(q54, "I don't know - this is not in the provided text.", model_generation_latency_ms=85.0)
        
        self.assertIsNotNone(res1["evaluation_latency_ms"])
        self.assertGreaterEqual(res1["evaluation_latency_ms"], 0.0)
        self.assertEqual(res1["model_generation_latency_ms"], 125.5)
        
        self.assertIsNotNone(res2["evaluation_latency_ms"])
        self.assertEqual(res2["model_generation_latency_ms"], 85.0)
        
        summary = self.engine.compute_summary_metrics([res1, res2])
        self.assertIn("avg_evaluation_latency_ms", summary)
        self.assertIn("avg_model_generation_latency_ms", summary)
        self.assertAlmostEqual(summary["avg_model_generation_latency_ms"], (125.5 + 85.0) / 2, places=1)
        self.assertGreaterEqual(summary["avg_evaluation_latency_ms"], 0.0)

if __name__ == "__main__":
    unittest.main()
