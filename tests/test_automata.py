"""Regression tests for the reusable simulator core."""
import contextlib
import io
import unittest

from automata import (
    complete_dfa,
    find_dead_states,
    find_reachable,
    is_language_finite,
    run_dfa,
    run_dpda,
    validate_dfa,
    validate_dpda,
)


class DFATests(unittest.TestCase):
    def make_binary_ends_in_one(self):
        return validate_dfa(
            ["q0", "q1"], ["0", "1"], "q0", ["q1"],
            [("q0", "0", "q0"), ("q0", "1", "q1"),
             ("q1", "0", "q0"), ("q1", "1", "q1")],
        )

    def test_execution_and_language_analysis(self):
        dfa = self.make_binary_ends_in_one()
        self.assertTrue(run_dfa(dfa, "101")["accepted"])
        self.assertFalse(run_dfa(dfa, "100")["accepted"])
        self.assertTrue(run_dfa(dfa, "2")["invalid"])
        self.assertEqual(find_reachable(dfa), {"q0", "q1"})
        self.assertFalse(is_language_finite(dfa))

    def test_completion_and_duplicate_transition(self):
        dfa = validate_dfa(["q0"], ["0", "1"], "q0", [], [("q0", "0", "q0")])
        with contextlib.redirect_stdout(io.StringIO()):
            complete_dfa(dfa)
        self.assertIsNotNone(dfa.dead_state)
        self.assertTrue(run_dfa(dfa, "1")["early_stop"])
        self.assertIn(dfa.dead_state, find_dead_states(dfa))
        with self.assertRaises(ValueError):
            validate_dfa(["q0"], ["0"], "q0", [], [
                ("q0", "0", "q0"), ("q0", "0", "q0"),
            ])


class DPDATests(unittest.TestCase):
    def make_equal_counts(self):
        return validate_dpda(
            ["q0", "q1", "q2"], ["a", "b"], ["Z", "A"], "q0", "Z", ["q2"],
            [("q0", "a", "Z", "q0", "AZ"),
             ("q0", "a", "A", "q0", "AA"),
             ("q0", "b", "A", "q1", "λ"),
             ("q1", "b", "A", "q1", "λ"),
             ("q1", "λ", "Z", "q2", "Z")],
        )

    def test_equal_counts(self):
        machine = self.make_equal_counts()
        for word in ("ab", "aabb", "aaabbb"):
            self.assertTrue(run_dpda(machine, word)["accepted"], word)
        for word in ("", "aab", "abb", "abab"):
            self.assertFalse(run_dpda(machine, word)["accepted"], word)
        self.assertTrue(run_dpda(machine, "c")["invalid"])

    def test_determinism_validation(self):
        with self.assertRaises(ValueError):
            validate_dpda(
                ["q"], ["a"], ["Z"], "q", "Z", ["q"],
                [("q", "λ", "Z", "q", "Z"), ("q", "a", "Z", "q", "Z")],
            )


if __name__ == "__main__":
    unittest.main()
