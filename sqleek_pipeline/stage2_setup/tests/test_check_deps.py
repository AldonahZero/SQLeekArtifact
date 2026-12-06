import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_deps import differential_confirm, validate_state_ops
from pipeline import _stage2_check_flag, _write_ranked_seeds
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

    def test_lifecycle_diagnostics_distinguish_identity_evidence_and_order(self):
        contexts = {
            "create_table": "10: register_table(accounts);",
            "update_table": "20: update_rows(accounts);",
            "read_table": "30: read_rows(accounts);\n31: read_rows(archive);",
        }
        ops = [
            {"id": "create", "op_type": "Establish", "object_key": "accounts",
             "func": "create_table", "line": 10, "evidence": "register_table(accounts);", "sql_stmt_index": 1},
            {"id": "update", "op_type": "Mutate", "object_key": "accounts",
             "func": "update_table", "line": 20, "evidence": "update_rows(accounts);", "sql_stmt_index": 2},
            {"id": "read", "op_type": "Reuse", "object_key": "accounts",
             "func": "read_table", "line": 30, "evidence": "read_rows(accounts);", "sql_stmt_index": 3,
             "depends_on": ["update"],
             "dependency_evidence": [{"func": "read_table", "line": 30, "evidence": "read_rows(accounts);"}]},
        ]
        create = "CREATE TABLE accounts (balance INT);"
        update = "UPDATE accounts SET balance = 1;"
        read = "SELECT balance FROM accounts;"
        cases = [
            ("same object", ops[2], create + update + read, None),
            ("different object", {**ops[2], "object_key": "archive", "line": 31,
                                 "evidence": "read_rows(archive);"},
             create + update + "SELECT balance FROM archive;", "state_dependency_object_key_mismatch"),
            ("wrong order", {**ops[2], "sql_stmt_index": 2}, create + read + update,
             "state_dependency_mutation_must_precede_reuse"),
            ("missing evidence", {**ops[2], "dependency_evidence": []}, create + update + read,
             "state_dependency_source_evidence_missing"),
        ]
        for name, reuse, sql, failure in cases:
            with self.subTest(name=name):
                mutation = {**ops[1], "sql_stmt_index": 3 if name == "wrong order" else 2}
                result = validate_state_ops([ops[0], mutation, reuse], contexts, sql,
                                            require_state_dependency=True)
                self.assertEqual(result["validation_passed"], failure is None)
                self.assertEqual(result["dependency_checks"][0]["accepted"], name != "missing evidence")
                self.assertEqual(result["object_key_checks"][-1]["accepted"], name != "different object")
                if name != "different object":
                    edge_order = next(row for row in result["order_checks"] if row["check"] == "DependencyPrecedes")
                    self.assertEqual(edge_order["accepted"], name != "wrong order")
                if failure:
                    self.assertIn(failure, result["failure_reasons"])

    def test_sql_execution_and_template_dependency_are_recorded_separately(self):
        template = {
            "dbms": "postgres", "bug_type": "memory", "template_id": "ordinary_table",
            "template": "SELECT 1;", "state_ops": [],
            "state_ops_validation": {"validation_passed": False, "failure_reasons": ["state_dependency_edge_missing"]},
        }
        executions = [
            {"validated": True, "sql": "SELECT 1;"},
            {"validated": False, "diagnostics": {"error_kind": "clause"}},
        ]
        with (
            tempfile.TemporaryDirectory() as directory,
            patch("pipeline.expand_template", return_value=["SELECT 1;", "SELECT FROM"]),
            patch("pipeline.load_executor_config"),
            patch("pipeline.validate_and_repair_seed", side_effect=executions),
            patch("pipeline.log") as log,
        ):
            root = Path(directory)
            count, records = _write_ranked_seeds([template], 1, 2, root, None)
            index_path = root / "postgres" / "memory" / ".sqleek_seed_region_index.json"
            index = json.loads(index_path.read_text(encoding="utf-8"))
            accepted_seed = next(iter(index.values()))
            self.assertTrue(Path(records[0]["seed_file"]).exists())
            self.assertFalse(Path(records[1]["seed_file"]).exists())
        self.assertEqual(count, 1)
        self.assertTrue(records[0]["sql_execution_passed"])
        self.assertFalse(records[0]["template_state_dependency"]["passed"])
        self.assertEqual(accepted_seed["template_state_dependency"]["failure_reasons"], ["state_dependency_edge_missing"])
        self.assertEqual(records[1]["sql_execution_failure_reason"], "clause")
        self.assertIn("state_dependency_edge_missing", log.call_args_list[0].args[0])
        self.assertIn("sql_execution_failure_reason=clause", log.call_args_list[1].args[0])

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
