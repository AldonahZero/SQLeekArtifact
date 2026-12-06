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
