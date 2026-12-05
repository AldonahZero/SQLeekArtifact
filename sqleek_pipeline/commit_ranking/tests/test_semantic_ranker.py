import ast
import io
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pytest

from run_ranking import make_records, write_jsonl
from semantic_ranker import (
    Commit, compose_text, config, encode, extract_diff_summary, pass_title_filter,
    rank, read_commits, score,
)


DIFF = """diff --git a/tests/test_counter.c b/tests/test_counter.c
--- a/tests/test_counter.c
+++ b/tests/test_counter.c
@@ -1,2 +1,4 @@ int counter(void)
 keep();
-old();
+assert(index < size);
+if (value == NULL) return error();
+new_call();
"""


class FakeEncoder:
    def encode(self, texts, *, batch_size, show_progress_bar):
        return [[len(text) + 1, sum(map(ord, text)) % 23 + 1] for text in texts]


def test_diff_summary_and_composition():
    summary = extract_diff_summary(DIFF)
    assert (summary["changed_files"], summary["added_lines"], summary["deleted_lines"]) == (1, 3, 1)
    assert summary["touches_test"]
    assert summary["functions"] == ["counter"]
    assert summary["added_evidence"]["null"] == ["if (value == NULL) return error();"]
    assert summary["added_evidence"]["bounds"] == ["assert(index < size);"]
    text = compose_text("m" * 1000, {**summary, "overflow": "d" * 1000}, DIFF.replace("new_call", "s" * 1000))
    message, rest = text.removeprefix("message:\n").split("\ndiff_summary:\n")
    description, snippet = rest.split("\nsnippet:\n")
    assert (len(message), len(description), len(snippet)) == (600, 800, 600)


def test_title_regex_matches_stage0():
    path = Path(__file__).resolve().parents[2] / "stage0_pre_processing" / "preprocess.py"
    module = ast.parse(path.read_text(encoding="utf-8"))
    assignment = next(
        node for node in module.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "FIX_RE" for target in node.targets)
    )
    pattern = ast.literal_eval(assignment.value.args[0])
    assert config()["title_patterns"] == [pattern]
    for title in ("FIX regression", "wrong RESULT", "Rename column", "Docs\nFIX in body"):
        assert pass_title_filter(title, [pattern]) == bool(re.search(pattern, title.splitlines()[0], re.I))


def test_rank_breaks_ties_by_author_time_then_hash():
    records = [
        {"hash": oid, "author_time": time, "score": similarity, "passed_title_filter": passed}
        for oid, time, similarity, passed in (
            ("b", "2026-01-01T02:00:00+01:00", 0.5, True),
            ("a", "2026-01-01T01:00:00+00:00", 0.5, True),
            ("c", "2026-01-01T03:00:00+03:00", 0.5, True),
            ("d", "2026-01-02T00:00:00+00:00", 0.8, True),
            ("e", "2026-01-01T00:00:00+00:00", None, False),
        )
    ]
    expected = [("d", 1), ("c", 2), ("a", 3), ("b", 4), ("e", None)]
    for sample in (records, records[::-1]):
        assert [(row["hash"], row["rank"]) for row in rank(sample)] == expected


def test_jsonl_output_is_byte_deterministic():
    commits = [
        Commit("b", "2026-01-01T00:00:00+00:00", "FIX counter", "", DIFF),
        Commit("c", "2026-01-02T00:00:00+00:00", "Fix assertion", "Body", DIFF),
        Commit("a", "2026-01-01T00:00:00+00:00", "Update docs", "", ""),
    ]
    blobs = []
    for _ in range(2):
        output = io.StringIO()
        write_jsonl(make_records(commits, "postgres", encoder=FakeEncoder()), output)
        blobs.append(output.getvalue().encode("utf-8"))
    assert blobs[0] == blobs[1]
    rows = [json.loads(line) for line in blobs[0].splitlines()]
    assert [row["rank"] for row in rows] == [1, 2, None]
    for row in rows:
        if row["passed_title_filter"]:
            assert abs(row["score"] - (row["a"] - row["b"])) < 1e-9
        else:
            assert all(row[key] is None for key in ("a", "b", "score", "rank"))
    assert np.allclose(np.linalg.norm(encode(["hello"], encoder=FakeEncoder()), axis=1), 1.0)


def test_top_k_marks_only_ranked_records_and_preserves_all_rows():
    timestamp = "2026-01-01T00:00:00+00:00"
    commits = [Commit(f"{i:03}", timestamp, "Fix counter", "", "") for i in range(201)]
    commits.append(Commit("excluded", timestamp, "Update docs", "", ""))
    defaults = make_records(commits, "postgres", encoder=FakeEncoder())
    assert len(defaults) == 202
    assert [row["rank"] for row in defaults if row["in_top_k"]] == list(range(1, 21))
    assert not defaults[20]["in_top_k"]
    assert defaults[201]["rank"] is None and not defaults[201]["in_top_k"]
    for limit in (0, 1):
        rows = make_records(commits, "postgres", encoder=FakeEncoder(), top_k=limit)
        assert [row["in_top_k"] for row in rows] == [True] * limit + [False] * (len(rows) - limit)


def test_read_commits_including_body_and_patch(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    git("init", "-q")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "Ranking test")
    file = tmp_path / "counter.c"
    for value in ("1", "2"):
        file.write_text(value + "\n", encoding="utf-8")
        git("add", "counter.c")
        git("commit", "-qm", "Fix counter " + value, "-m", "Commit body " + value)
    rows = list(read_commits(tmp_path))
    assert [row.title for row in rows] == ["Fix counter 2", "Fix counter 1"]
    assert rows[0].hash == git("rev-parse", "HEAD")
    assert rows[0].body.strip() == "Commit body 2"
    assert "-1\n+2" in rows[0].diff
    assert list(read_commits(tmp_path, max_commits=1)) == rows[:1]
    assert list(read_commits(tmp_path, max_commits=0)) == []


@pytest.mark.model
def test_crash_fixes_score_above_result_corrections_and_refactors():
    texts = [
        "Fix server crash when a nullable pointer is unexpectedly dereferenced.",
        "Prevent a process abort from an out-of-bounds array access.",
        "Correct query results when grouping rows with duplicate values.",
        "Fix an incorrect result returned by a join with an empty input.",
        "Refactor shared code into a helper without changing behavior.",
        "Rename internal variables and reorganize functions for readability.",
    ]
    vectors = encode(texts)
    assert vectors.shape == (6, 384)
    scores = [score(vector)[2] for vector in vectors]
    means = [np.mean(scores[index:index + 2]) for index in (0, 2, 4)]
    assert means[0] > max(means[1:]), means
