import json
import shlex
from pathlib import Path

from agent.context_builder import build_context
from agent.logger import log_step
from agent.planner import ask_llm
from agent.reporter import write_case_report
from agent.verifier import is_test_passed
from tools.diff_tools import generate_diff
from tools.file_tools import read_file, write_file
from tools.test_tools import run_pytest


REPORT_ROOT = Path("reports")
FIX_REPORT_ROOT = REPORT_ROOT / "fix_reports"
TRACE_LOG_ROOT = REPORT_ROOT / "trace_logs"


def run_case(case_path: str, max_steps: int = 3) -> dict:
    """Run the repair loop for one bug case."""
    case_dir = Path(case_path).resolve()
    metadata = load_metadata(case_dir)
    case_id = metadata["case_id"]
    trace_path = TRACE_LOG_ROOT / f"{case_id}.jsonl"
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    trace_path.write_text("", encoding="utf-8")

    print(f"\n=== Evaluating {case_id}: {metadata['title']} ===")
    _validate_test_command(metadata["test_command"])
    initial_result = run_pytest("tests", cwd=str(case_dir))
    final_result = initial_result
    initial_passed = is_test_passed(initial_result)
    modified_files: list[str] = []
    diffs: dict[str, str] = {}
    retry_count = 0
    original_files = {
        relative_file: read_file(str(_safe_target_path(case_dir, relative_file)))
        for relative_file in metadata["target_files"]
    }

    log_step(
        str(trace_path),
        {
            "step": 0,
            "action": "run_initial_tests",
            "test_returncode": initial_result["returncode"],
            "tests_passed": initial_passed,
            "summary": "Ran initial case tests.",
        },
    )

    if initial_passed:
        result = _build_result(metadata, "passed", 0, [], {}, initial_result, final_result)
        write_case_report(str(FIX_REPORT_ROOT / f"{case_id}_report.md"), result)
        _restore_original_files(case_dir, original_files)
        return result

    for step in range(1, max_steps + 1):
        retry_count = step
        print(f"Step {step}: reading target files and building context...")
        for relative_file in metadata["target_files"]:
            target_path = _safe_target_path(case_dir, relative_file)
            before = read_file(str(target_path))
            task = _build_case_task(metadata, relative_file)
            context = build_context(task, before, final_result)
            corrected = _clean_llm_output(ask_llm(context))
            diff = generate_diff(before, corrected, relative_file)
            print(diff or f"No diff proposed for {relative_file}")

            write_file(str(target_path), corrected)
            if relative_file not in modified_files:
                modified_files.append(relative_file)
            diffs[relative_file] = diff

        print("Re-running case tests...")
        final_result = run_pytest("tests", cwd=str(case_dir))
        passed = is_test_passed(final_result)
        log_step(
            str(trace_path),
            {
                "step": step,
                "action": "apply_fix_and_verify",
                "test_returncode": final_result["returncode"],
                "tests_passed": passed,
                "summary": "Applied planner output and re-ran case tests.",
                "modified_files": modified_files,
            },
        )
        if passed:
            result = _build_result(
                metadata,
                "passed",
                retry_count,
                modified_files,
                diffs,
                initial_result,
                final_result,
            )
            write_case_report(str(FIX_REPORT_ROOT / f"{case_id}_report.md"), result)
            _restore_original_files(case_dir, original_files)
            return result

    result = _build_result(
        metadata,
        "failed",
        retry_count,
        modified_files,
        diffs,
        initial_result,
        final_result,
    )
    write_case_report(str(FIX_REPORT_ROOT / f"{case_id}_report.md"), result)
    _restore_original_files(case_dir, original_files)
    return result


def load_metadata(case_dir: Path) -> dict:
    return json.loads((case_dir / "metadata.json").read_text(encoding="utf-8"))


def _validate_test_command(test_command: str) -> None:
    allowed = ["python", "-m", "pytest", "tests"]
    if shlex.split(test_command) != allowed:
        raise ValueError(f"Unsupported test command: {test_command}")


def _safe_target_path(case_dir: Path, relative_file: str) -> Path:
    target_path = (case_dir / relative_file).resolve()
    src_dir = (case_dir / "src").resolve()
    if not target_path.is_relative_to(src_dir):
        raise ValueError(f"Refusing to modify file outside case src/: {relative_file}")
    if "tests" in target_path.parts:
        raise ValueError(f"Refusing to modify tests/: {relative_file}")
    return target_path


def _build_case_task(metadata: dict, relative_file: str) -> str:
    return (
        f"Fix bug case {metadata['case_id']}: {metadata['title']}.\n"
        f"Description: {metadata['description']}\n"
        f"Return only corrected full Python code for {relative_file}."
    )


def _clean_llm_output(content: str) -> str:
    stripped = content.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    return stripped + "\n"


def _build_result(
    metadata: dict,
    status: str,
    retry_count: int,
    modified_files: list[str],
    diffs: dict[str, str],
    initial_result: dict,
    final_result: dict,
) -> dict:
    return {
        "case_id": metadata["case_id"],
        "title": metadata["title"],
        "description": metadata["description"],
        "status": status,
        "retry_count": retry_count,
        "modified_files": modified_files,
        "diffs": diffs,
        "initial_test_passed": is_test_passed(initial_result),
        "final_test_passed": is_test_passed(final_result),
        "initial_test_result": initial_result,
        "final_test_result": final_result,
    }


def _restore_original_files(case_dir: Path, original_files: dict[str, str]) -> None:
    """Keep canonical bug cases reusable after an evaluation run."""
    for relative_file, content in original_files.items():
        write_file(str(_safe_target_path(case_dir, relative_file)), content)
