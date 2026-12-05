import unittest
from sqleek_pipeline.stage1_static.tools.patch_diff import compare_patch_results


class PatchDiffTests(unittest.TestCase):
    before = "/tmp/run/source_before"
    after = "/tmp/run/source_after"
    affected = ["src/backend/exec.c"]

    def test_removed_match_on_patched_file_passes(self):
        row = ["title", "description", "error", "unsafe", "/src/backend/exec.c", "10", "2", "10", "5"]
        r = compare_patch_results([row], [], self.before, self.after, self.affected)
        self.assertTrue(r["passed"])
        self.assertEqual(r["pass_scope"], "changed_file")
        self.assertEqual(r["removed_affected_result_count"], 1)

    def test_unchanged_result_with_line_shift_does_not_pass(self):
        b = ["title", "description", "error", "unsafe", "/src/backend/exec.c", "10", "2", "10", "5"]
        a = ["title", "description", "error", "unsafe", "/src/backend/exec.c", "12", "2", "12", "5"]
        self.assertFalse(compare_patch_results([b], [a], self.before, self.after, self.affected)["passed"])

    def test_cross_file_removal_passes_and_is_labeled(self):
        row = ["title", "description", "error", "shared helper issue", "/src/backend/shared.c", "10", "2", "10", "5"]
        r = compare_patch_results([row], [], self.before, self.after, self.affected)
        self.assertTrue(r["passed"])
        self.assertEqual(r["pass_scope"], "cross_file")
        self.assertEqual(r["before_affected_result_count"], 0)

    def test_identical_project_results_do_not_pass(self):
        b = ["title", "description", "error", "issue", "/src/backend/other.c", "10", "2", "10", "5"]
        a = ["title", "description", "error", "issue", "/src/backend/other.c", "12", "2", "12", "5"]
        self.assertFalse(compare_patch_results([b], [a], self.before, self.after, self.affected)["passed"])

    def test_file_uri_result_is_normalized(self):
        row = ["file:///tmp/run/source_before/src/backend/exec.c:10:2-10:5", "unsafe"]
        r = compare_patch_results([row], [], self.before, self.after, self.affected)
        self.assertTrue(r["passed"])
        self.assertEqual(r["pass_scope"], "changed_file")

    def test_empty_affected_file_set_fails_closed(self):
        row = ["title", "description", "error", "unsafe", "/src/backend/exec.c", "10", "2", "10", "5"]
        self.assertFalse(compare_patch_results([row], [], self.before, self.after, [])["passed"])


if __name__ == "__main__":
    unittest.main()
