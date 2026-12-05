import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import seed_scheduler as ss


class PaperScoringTests(unittest.TestCase):
    def test_component_bounds_and_ras_bound(self):
        chains = {"postgres": [{"entry": "entry_fn", "target": "target_fn",
                                "depth": 4, "functions": ["entry_fn", "target_fn"]}]}
        phi = {"entry_fn": ["SELECT", "MEMORY_COPY"], "target_fn": ["SELECT"]}
        with patch.object(ss, "target_lexical_affinity", return_value=0.2):
            score = ss.score_seed("SELECT * FROM t WHERE x=0; COPY t FROM STDIN;",
                                  "postgres", chains, phi)
        self.assertTrue(0 <= score.reachability <= 1)
        self.assertTrue(0 <= score.clause_coverage <= 1)
        self.assertTrue(0 <= score.state_fraction <= 1)
        self.assertGreaterEqual(score.final, 0)
        self.assertLessEqual(score.final, 2 + ss.LAMBDA_WEIGHT_RUNTIME)

    def test_reachability_uses_remaining_depth_and_max(self):
        chains = [
            {"entry": "entry_fn", "target": "target_fn", "depth": 4,
             "functions": ["entry_fn", "target_fn"]},
            {"entry": "other_fn", "target": "closer_fn", "depth": 1,
             "functions": ["other_fn", "closer_fn"]},
        ]
        value, rows = ss.callchain_reachability({"entry_fn", "other_fn"}, chains)
        self.assertEqual(value, 0.5)
        self.assertEqual(rows[0]["remaining_depth"], 1)
        self.assertEqual(rows[1]["remaining_depth"], 4)

    def test_clause_coverage_is_set_ratio(self):
        self.assertEqual(ss.clause_coverage_score(
            {"SELECT", "MEMORY_COPY"},
            [{"functions": ["f1", "f2"]}],
            {"f1": ["SELECT", "MEMORY_COPY"], "f2": ["UNKNOWN"]},
        ), 1.0)

    def test_text_progress_is_fraction_of_nine(self):
        conditions = ss.estimate_text_state_progress("CREATE TYPE t AS (x INT);")
        self.assertEqual(len(conditions), 9)
        self.assertTrue(0 <= sum(conditions.values()) / 9 <= 1)


class AddedPhiTagRuleTests(unittest.TestCase):
    CASES = {
        "BINARY_PAYLOAD": ("INSERT INTO t VALUES (X'CAFE');", "SELECT 1;"),
        "COLUMN_STORE": ("CREATE TABLE t (x INT) USING COLUMNAR;", "CREATE TABLE t (x INT);"),
        "COPY": ("COPY t FROM STDIN;", "SELECT 1;"),
        "EMBEDDED_API": ("SELECT monetdbe_query_internal('select 1');", "SELECT 1;"),
        "MAL_EXECUTION": ("CALL run_block();", "SELECT 1;"),
        "MEMORY_ALLOCATION": ("CREATE TEMP TABLE t (x INT);", "CREATE TABLE t (x INT);"),
        "MEMORY_COPY": ("INSERT INTO dst SELECT * FROM src;", "INSERT INTO dst VALUES (1);"),
        "MEMORY_MANAGEMENT": ("DEALLOCATE stmt;", "SELECT 1;"),
        "QUERY_EXECUTION": ("SELECT * FROM t;", "-- no statement\n"),
        "RELATIONAL_OPTIMIZER": ("SELECT * FROM a JOIN b ON a.id=b.id;", "SELECT 1;"),
        "SELECT": ("SELECT 1;", "INSERT INTO t VALUES (1);"),
        "SQL_ENGINE": ("UPDATE t SET x=1;", "-- no statement\n"),
        "SQL_PARSE": ("WITH q AS (SELECT 1) SELECT * FROM q;", "SELECT 1;"),
        "SQL_REWRITE": ("CREATE VIEW v AS SELECT 1;", "CREATE TABLE t (x INT);"),
        "STREAM_IO": ("COPY t TO STDOUT;", "SELECT 1;"),
        "STRING_FUNCTION": ("SELECT CONCAT(a,b) FROM t;", "SELECT a+b FROM t;"),
    }

    def test_each_added_phi_tag_has_positive_and_negative_example(self):
        for tag, (positive, negative) in self.CASES.items():
            with self.subTest(tag=tag):
                self.assertIn(tag, ss.seed_sql_clauses(positive))
                self.assertNotIn(tag, ss.seed_sql_clauses(negative))


if __name__ == "__main__":
    unittest.main()
