from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

COMMIT_MESSAGE_MAX_CHARS = 1800
PATCH_DIFF_MAX_CHARS = 7000
SOURCE_CONTEXT_MAX_CHARS = 4500
PROMPT_CONTEXT_MAX_CHARS = 24000
TRUNCATION_MARKER = "...[truncated]"
C_SOURCE_SUFFIXES = {".c", ".h", ".cc", ".cpp", ".cxx", ".hpp"}
CONTROL_NAMES = {"if", "while", "for", "switch", "sizeof", "return", "catch"}


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True)


def _function_definitions(source: str) -> list[tuple[str, int, int]]:
    lines = source.splitlines()
    definitions = []
    for start, line in enumerate(lines):
        if line.lstrip().startswith(("#", "//", "/*", "*")):
            continue
        for match in re.finditer(r"\b([A-Za-z_]\w*)\s*\(", line):
            name = match.group(1)
            if name in CONTROL_NAMES:
                continue
            prefix = line[:match.start()].strip()
            if prefix.endswith(("=", ".", "->")):
                continue
            if not prefix and start == 0:
                continue
            if not prefix and not any(token.strip() for token in lines[max(0, start - 2):start]):
                continue
            paren_depth = 0
            header = []
            found_open = False
            for header_line in lines[start:min(len(lines), start + 12)]:
                header.append(header_line)
                for char in header_line:
                    if char == "(":
                        paren_depth += 1
                        found_open = True
                    elif char == ")" and found_open:
                        paren_depth -= 1
                if found_open and paren_depth <= 0:
                    following = start + len(header)
                    while following < min(len(lines), start + 15):
                        header.append(lines[following])
                        if "{" in lines[following] or ";" in lines[following]:
                            break
                        following += 1
                    break
            if not found_open or paren_depth > 0:
                continue
            after = "\n".join(header)
            tail = after[after.rfind(")") + 1:]
            if ";" in tail.split("{", 1)[0]:
                continue
            if "{" not in tail:
                if not re.search(r"\n\s*\{", after):
                    continue
            opening_line = start + next(
                (index for index, value in enumerate(header) if "{" in value), 0
            )
            opening_col = lines[opening_line].find("{")
            if opening_col < 0:
                continue
            end = next(
                (index for index in range(opening_line + 1, len(lines))
                 if lines[index].strip() == "}" and not lines[index][:1].isspace()),
                None,
            )
            if end is not None:
                definitions.append((name, start, end))
            break
    return definitions


def _enclosing_function(source: str, line_number: int) -> tuple[str, int, int] | None:
    line_index = max(0, line_number - 1)
    matches = [
        item for item in _function_definitions(source)
        if item[1] <= line_index <= item[2]
    ]
    return max(matches, key=lambda item: item[1]) if matches else None


def _line_context(source: str, function: tuple[str, int, int], changed_line: int) -> str:
    lines = source.splitlines()
    name, start, end = function
    if end - start + 1 <= 90:
        first, last = start, end
    else:
        center = min(max(changed_line - 1, start), end)
        first, last = max(start, center - 44), min(end, center + 45)
    excerpt = "\n".join(f"{index + 1}: {lines[index]}" for index in range(first, last + 1))
    return f"Function {name}, source lines {first + 1}-{last + 1}:\n{excerpt}"


def _truncate(value: str, limit: int) -> tuple[str, bool]:
    if len(value) <= limit:
        return value, False
    if limit <= len(TRUNCATION_MARKER):
        return TRUNCATION_MARKER[:limit], True
    return value[:limit - len(TRUNCATION_MARKER)] + TRUNCATION_MARKER, True


def build_refined_fix_context(repo: Path, commit: str) -> dict[str, Any]:
    repo = repo.resolve()
    commit = _git(repo, "rev-parse", f"{commit}^{{commit}}").strip()
    parent = _git(repo, "rev-parse", f"{commit}^").strip()
    message = _git(repo, "show", "-s", "--format=%B", commit).strip()
    diff = _git(
        repo, "show", "--format=", "--no-ext-diff", "--no-renames",
        "--function-context", commit, "--",
    )
    files: dict[str, list[str]] = {}
    current_file = None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            current_file = line.rsplit(" b/", 1)[-1]
            files[current_file] = []
        elif current_file is not None:
            files[current_file].append(line)

    patch_hunks = []
    before_contexts = []
    after_contexts = []
    affected_functions = []
    for filename, file_lines in files.items():
        path = Path(filename)
        if path.suffix.lower() not in C_SOURCE_SUFFIXES:
            continue
        hunks = []
        active = []
        for line in file_lines:
            if line.startswith("@@ "):
                if active:
                    hunks.append(active)
                active = [line]
            elif active:
                active.append(line)
        if active:
            hunks.append(active)
        exists = subprocess.run(
            ["git", "-C", str(repo), "cat-file", "-e", f"{parent}:{filename}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        ).returncode == 0
        old_source = _git(repo, "show", f"{parent}:{filename}") if exists else ""
        new_exists = subprocess.run(
            ["git", "-C", str(repo), "cat-file", "-e", f"{commit}:{filename}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        ).returncode == 0
        new_source = _git(repo, "show", f"{commit}:{filename}") if new_exists else ""
        old_defs = _function_definitions(old_source)
        new_defs = _function_definitions(new_source)
        for hunk in hunks:
            header = hunk[0]
            match = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", header)
            if not match:
                continue
            old_line, new_line = map(int, match.groups())
            old_function = _enclosing_function(old_source, old_line)
            new_function = _enclosing_function(new_source, new_line)
            function = new_function or old_function
            if function is None:
                trailer = header.split("@@", 2)[-1].strip()
                name_match = re.search(r"([A-Za-z_]\w*)\s*\(", trailer)
                name = name_match.group(1) if name_match else ""
                if name:
                    function = next((item for item in new_defs if item[0] == name), None)
                    if function is None:
                        function = next((item for item in old_defs if item[0] == name), None)
            if function is None:
                continue
            function_name = function[0]
            if function_name not in affected_functions:
                affected_functions.append(function_name)
                if old_function:
                    before_contexts.append(_line_context(old_source, old_function, old_line))
                if new_function:
                    after_contexts.append(_line_context(new_source, new_function, new_line))
            patch_hunks.append(f"File {filename}\n" + "\n".join(hunk))

    return {
        "commit": commit,
        "parent": parent,
        "commit_message": message,
        "patch_diff": "\n\n".join(patch_hunks),
        "affected_functions": affected_functions,
        "context_pre": "\n\n".join(before_contexts),
        "context_post": "\n\n".join(after_contexts),
    }


def render_context_sections(
    base_prompt: str, context: dict[str, Any] | None, reserved_chars: int = 0
) -> tuple[str, dict[str, Any]]:
    source = context or {}
    sections = {
        "commit_message": str(source.get("commit_message") or ""),
        "patch_diff": str(source.get("patch_diff") or ""),
        "context_pre": str(source.get("context_pre") or ""),
        "context_post": str(source.get("context_post") or ""),
    }
    section_limits = {
        "commit_message": COMMIT_MESSAGE_MAX_CHARS,
        "patch_diff": PATCH_DIFF_MAX_CHARS,
        "context_pre": SOURCE_CONTEXT_MAX_CHARS,
        "context_post": SOURCE_CONTEXT_MAX_CHARS,
    }
    truncation = {}
    for key, limit in section_limits.items():
        sections[key], truncation[key] = _truncate(sections[key], limit)

    headings = {
        "commit_message": "## Refined fix commit message",
        "patch_diff": "## Relevant patch hunks",
        "context_pre": "## Affected function context before the fix",
        "context_post": "## Affected function context after the fix",
    }

    def assemble() -> str:
        blocks = [base_prompt]
        for key in ("commit_message", "patch_diff", "context_pre", "context_post"):
            if sections[key]:
                blocks.append(f"{headings[key]}\n{sections[key]}")
        return "\n\n".join(blocks)

    prompt = assemble()
    user_prompt_budget = max(0, PROMPT_CONTEXT_MAX_CHARS - reserved_chars)
    # Preserve the structured features already present in base_prompt, then keep
    # diff, source context, and message in that priority order.
    for key in ("commit_message", "context_pre", "context_post", "patch_diff"):
        excess = len(prompt) - user_prompt_budget
        if excess <= 0:
            break
        current = sections[key]
        sections[key], was_cut = _truncate(current, max(0, len(current) - excess))
        truncation[key] = truncation[key] or was_cut
        prompt = assemble()

    stats = {
        "max_prompt_chars": PROMPT_CONTEXT_MAX_CHARS,
        "reserved_chars": reserved_chars,
        "user_prompt_chars": len(prompt),
        "prompt_chars": reserved_chars + len(prompt),
        "estimated_tokens_char_div_4": (reserved_chars + len(prompt) + 3) // 4,
        "section_chars": {key: len(value) for key, value in sections.items()},
        "truncated": any(truncation.values()),
        "truncated_sections": [key for key, value in truncation.items() if value],
        "affected_functions": list(source.get("affected_functions") or []),
    }
    return prompt, stats


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = build_refined_fix_context(args.repo, args.commit)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "commit": result["commit"],
        "affected_functions": result["affected_functions"],
        "patch_chars": len(result["patch_diff"]),
        "context_pre_chars": len(result["context_pre"]),
        "context_post_chars": len(result["context_post"]),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
