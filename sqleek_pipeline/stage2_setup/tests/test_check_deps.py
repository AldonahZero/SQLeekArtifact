import unittest
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_deps import differential_confirm, validate_state_ops
from pipeline import _stage2_check_flag
from llm_inference import infer_sql_template

class Stage2CheckTests(unittest.TestCase):
    def setUp(self):
        self.contexts = {
            "create_obj": "10: struct Obj *cache;\n11: cache = create_obj();\n12: use(cache);\n13: free(cache);",
            "reuse_obj": "20: struct Obj *cache;\n21: return use(cache);\n22: free(cache);",
        }

    def test_fabricated_evidence_rejected(self):
        ops = [{"id":"e", "op_type":"Establish", "object_key":"cache", "func":"create_obj",
                "line":11, "evidence":"cache = made_up();", "sql_stmt_index":1}]
        result = validate_state_ops(ops, self.contexts, "CREATE TABLE t(i int);")
        self.assertFalse(result["validation_passed"])
        self.assertIn("grounding_evidence_not_in_source_line_plus_minus_2", result["rejected"][0]["reasons"])

    def test_lifecycle_order_violation_rejected(self):
        ops = [
            {"id":"e", "op_type":"Establish", "object_key":"cache", "func":"create_obj", "line":11, "evidence":"cache = create_obj();", "sql_stmt_index":1},
            {"id":"m", "op_type":"Mutate", "object_key":"cache", "func":"create_obj", "line":12, "evidence":"use(cache);", "sql_stmt_index":3},
            {"id":"r", "op_type":"Reuse", "object_key":"cache", "func":"reuse_obj", "line":21, "evidence":"return use(cache);", "sql_stmt_index":2},
        ]
        result = validate_state_ops(ops, self.contexts, "CREATE TABLE a(i int); UPDATE a SET i=1; SELECT * FROM a;")
        self.assertFalse(result["validation_passed"])
        self.assertTrue(any("lifecycle_order_violation" in item["reasons"] for item in result["rejected"]))

    def test_object_key_absent_from_snippet_rejected(self):
        ops = [{"id":"e", "op_type":"Establish", "object_key":"missing_cache", "func":"create_obj",
                "line":11, "evidence":"cache = create_obj();", "sql_stmt_index":1}]
        result = validate_state_ops(ops, self.contexts, "CREATE TABLE t(i int);")
        self.assertFalse(result["validation_passed"])
        self.assertIn("object_key_identifier_absent_from_operation_source", result["rejected"][0]["reasons"])

    def test_same_object_lifecycle_passes_static_checks(self):
        ops = [
            {"id":"e", "op_type":"Establish", "object_key":"cache", "func":"create_obj", "line":11, "evidence":"cache = create_obj();", "sql_stmt_index":1},
            {"id":"m", "op_type":"Mutate", "object_key":"cache", "func":"create_obj", "line":12, "evidence":"use(cache);", "sql_stmt_index":2},
            {"id":"r", "op_type":"Reuse", "object_key":"cache", "func":"reuse_obj", "line":21, "evidence":"return use(cache);", "sql_stmt_index":3},
        ]
        result = validate_state_ops(ops, self.contexts, "CREATE TABLE a(i int); UPDATE a SET i=1; SELECT * FROM a;")
        self.assertTrue(result["validation_passed"])
        self.assertEqual(result["same_object_paths"], ["cache"])

    def test_prompt_is_unchanged_when_stage2_check_is_off(self):
        class FakeClient:
            prompt = ""
            def load_skill(self, name):
                return "{{dbms}}|{{entry_fn}}|{{chain_str}}|{{source_context}}|{{phi_hints}}"
            def complete(self, system_prompt, user_prompt, temperature):
                self.prompt = system_prompt
                return '{"template":"SELECT 1;","clauses":[]}'
        client = FakeClient()
        infer_sql_template(client, "postgres", "target", [], {}, [], request_state_ops=False)
        self.assertEqual(client.prompt, "postgres|target|||NONE")
        infer_sql_template(client, "postgres", "target", [], {}, [], request_state_ops=True)
        self.assertIn("state_ops", client.prompt)

    def test_stage2_check_defaults_off(self):
        self.assertFalse(_stage2_check_flag([]))
        self.assertFalse(_stage2_check_flag(["--stage2-check=off"]))
        self.assertTrue(_stage2_check_flag(["--stage2-check=on"]))

    def test_no_difference_is_not_confirmed(self):
        same = {"executed": True, "crashed": False, "hit_funcs": ["target", "callee"]}
        with patch("check_deps._coverage_run", return_value=same):
            result = differential_confirm("SELECT 1;", "SELECT 1;", ["dummy"], ["target", "callee"], repeats=5)
        self.assertFalse(result["dep_confirmed"])
        self.assertEqual(result["confirm_by"], "none")

if __name__ == "__main__": unittest.main()