import unittest
from pathlib import Path
from unittest.mock import patch

from sqleek_pipeline.stage1_static.tools import pgqs


class PgqsPromptTests(unittest.TestCase):
    def test_both_messages_use_the_shared_query_line_limit(self):
        skills = Path(__file__).resolve().parents[2] / "llm" / "skills"
        skill = (skills / "pgqs_query_a.md").read_text(encoding="utf-8")

        for limit in (pgqs.QUERY_LINE_LIMIT, pgqs.QUERY_LINE_LIMIT + 7):
            with self.subTest(limit=limit), patch.object(pgqs, "QUERY_LINE_LIMIT", limit):
                system_prompt = pgqs.render_generation_system_prompt(skill, "postgres", "")
                user_prompt = pgqs.build_generation_prompt(
                    {}, set(), "", None, 1, "postgres"
                )

                limit_instruction = f"Keep the query under {limit} lines."
                self.assertIn(limit_instruction, system_prompt)
                self.assertIn(limit_instruction, user_prompt)
                self.assertNotIn("{{query_line_limit}}", system_prompt)

    def test_missing_pre_and_post_contexts_degrade_gracefully(self):
        prompt, stats = pgqs.build_generation_prompt(
            {}, set(), "", None, 1, "postgres",
            refined_context={"commit_message": "fix metadata", "patch_diff": "@@ hunk"},
            return_stats=True,
        )
        self.assertIn("fix metadata", prompt)
        self.assertIn("@@ hunk", prompt)
        self.assertEqual(stats["section_chars"]["context_pre"], 0)
        self.assertEqual(stats["section_chars"]["context_post"], 0)

    def test_total_prompt_budget_truncates_in_priority_order(self):
        from sqleek_pipeline.stage1_static.tools import refined_fix_context

        context = {
            "commit_message": "M" * 100,
            "patch_diff": "D" * 200,
            "context_pre": "P" * 100,
            "context_post": "Q" * 100,
        }
        with patch.object(refined_fix_context, "PROMPT_CONTEXT_MAX_CHARS", 250):
            prompt, stats = refined_fix_context.render_context_sections("BASE", context, reserved_chars=50)

        self.assertLessEqual(len(prompt) + 50, 250)
        self.assertTrue(stats["truncated"])
        self.assertEqual(stats["section_chars"]["commit_message"], 0)
        self.assertEqual(stats["section_chars"]["context_pre"], 0)
        self.assertEqual(stats["section_chars"]["context_post"], 0)
        self.assertLess(stats["section_chars"]["patch_diff"], 200)
        self.assertGreater(stats["section_chars"]["patch_diff"], 0)
        self.assertEqual(stats["reserved_chars"], 50)
