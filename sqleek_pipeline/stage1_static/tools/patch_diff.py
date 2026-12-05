from collections import Counter
from urllib.parse import unquote, urlparse
import re


def _normalize_path(path: str) -> str:
    value = path.replace("\\", "/")
    if value.startswith("file://"):
        value = urlparse(value).path
    value = unquote(value)
    return value.lstrip("./")


def _row_key(row, source_root: str):
    """Key a CodeQL CSV row by source file and query message, ignoring line shifts."""
    cells = [str(cell) for cell in row]
    # CodeQL problem CSV: metadata, message, file, start line/column, end line/column.
    if len(cells) >= 9:
        path = _normalize_path(cells[4])
        return (path, cells[3])
    # Accept URI-form rows used by isolated helper tests and alternate reporters.
    root = str(source_root).replace("\\", "/").rstrip("/")
    for index, cell in enumerate(cells):
        normalized = cell.replace("\\", "/")
        pos = normalized.find(root + "/") if root else -1
        if pos < 0:
            continue
        suffix = normalized[pos + len(root) + 1:]
        suffix = re.sub(r":\d+(?::\d+)?(?:-\d+(?::\d+)?)?$", "", suffix)
        return (_normalize_path(suffix), tuple(value for j, value in enumerate(cells) if j != index))
    return None


def compare_patch_results(before_rows, after_rows, before_source, after_source, affected_files) -> dict:
    """Accept result removal anywhere; report touched-file evidence separately."""
    files = {_normalize_path(str(path)) for path in (affected_files or [])}
    before_all, after_all, before_touched, after_touched = Counter(), Counter(), Counter(), Counter()
    for row in before_rows:
        key = _row_key(row, before_source)
        if key is not None:
            before_all[key] += 1
            if key[0] in files: before_touched[key] += 1
    for row in after_rows:
        key = _row_key(row, after_source)
        if key is not None:
            after_all[key] += 1
            if key[0] in files: after_touched[key] += 1
    removed = sum((before_all - after_all).values())
    added = sum((after_all - before_all).values())
    removed_touched = sum((before_touched - after_touched).values())
    added_touched = sum((after_touched - before_touched).values())
    before_count, after_count = sum(before_all.values()), sum(after_all.values())
    bt, at = sum(before_touched.values()), sum(after_touched.values())
    passed = bool(files and removed > 0)
    scope = "changed_file" if passed and removed_touched else ("cross_file" if passed else "none")
    return {
        "passed": passed, "pass_scope": scope, "affected_files": sorted(files),
        "before_result_count": before_count, "after_result_count": after_count,
        "removed_result_count": removed, "added_result_count": added,
        "before_affected_result_count": bt, "after_affected_result_count": at,
        "removed_affected_result_count": removed_touched,
        "added_affected_result_count": added_touched,
        "criterion": "both CodeQL analyses succeed and at least one file+message result disappears anywhere in the immediate parent-to-fix comparison; line shifts are ignored; touched-file evidence is reported separately",
    }
