from pathlib import Path

from agent.context_builder import build_context
from agent.evaluator import run_all_cases
from agent.logger import generate_report, log_step
from agent.planner import ask_llm
from agent.verifier import is_test_passed
from tools.file_tools import read_file
from tools.patch_tools import apply_full_file_patch
from tools.test_tools import run_pytest

MAX_STEPS = 3
ROOT = Path(__file__).resolve().parent.parent
TARGET_PROJECT = ROOT / "target_project"
TARGET_FILE = TARGET_PROJECT / "calculator.py"
LOG_PATH = ROOT / "reports" / "trace_log.jsonl"
REPORT_PATH = ROOT / "reports" / "fix_report.md"
TASK = "Fix the calculator add function so the pytest test suite passes."


def print_section(title: str) -> None:
    print(f"\n=== {title} ===")


def print_detail(label: str, value: str) -> None:
    print(f"{label}: {value}")


def summarize_test_failure(test_result: dict) -> str:
    """Pull the most useful failure signal out of pytest output for humans."""
    output = f"{test_result.get('stdout', '')}\n{test_result.get('stderr', '')}"
    useful_lines = []
    for line in output.splitlines():
        stripped = line.strip()
        if (
            stripped.startswith("E       ")
            or "FAILED " in stripped
            or "AssertionError" in stripped
        ):
            useful_lines.append(stripped)

    if useful_lines:
        return " | ".join(useful_lines[:4])
    return "Pytest failed, but no compact assertion summary was found."


def summarize_code_change(before: str, after: str) -> str:
    """Describe the important changed lines without introducing a diff library."""
    before_lines = before.splitlines()
    after_lines = after.splitlines()
    changes = []
    for index, (old, new) in enumerate(zip(before_lines, after_lines), start=1):
        if old != new:
            changes.append(f"line {index}: {old.strip()} -> {new.strip()}")

    if len(after_lines) > len(before_lines):
        changes.append("planner added new lines to the file")
    elif len(before_lines) > len(after_lines):
        changes.append("planner removed lines from the file")

    if changes:
        return "; ".join(changes)
    return "Planner returned code with no visible line changes."


def run_agent() -> bool:
    """Run the repair loop until tests pass or the retry limit is reached."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("", encoding="utf-8")

    actions: list[dict] = []

    print_section("AI Coding Agent Harness")
    print_detail("Task", TASK)
    print_detail("Target file", str(TARGET_FILE))
    print_detail("Max retries", str(MAX_STEPS))

    print_section("Step 0 - Run Initial Tests")
    print("Running pytest against target_project to reproduce the bug...")
    initial_result = run_pytest(str(TARGET_PROJECT))
    final_result = initial_result
    initial_passed = is_test_passed(initial_result)
    print_detail("Pytest return code", str(initial_result["returncode"]))
    print_detail("Tests passed", str(initial_passed))

    if not initial_passed:
        failure_summary = summarize_test_failure(initial_result)
        print_detail("Problem found", failure_summary)
        print(
            "Agent diagnosis: the failing assertion tells us the current function "
            "returns the wrong numeric result, so the source file must be inspected."
        )
    else:
        failure_summary = "No failure found. Tests already passed."

    log_step(
        str(LOG_PATH),
        {
            "step": 0,
            "action": "run_initial_tests",
            "test_returncode": initial_result["returncode"],
            "tests_passed": initial_passed,
            "summary": "Ran the initial target_project pytest suite.",
            "problem_found": failure_summary,
        },
    )

    if initial_passed:
        print("\nNo repair needed. Report generated.")
        generate_report(str(REPORT_PATH), TASK, initial_result, actions, final_result, True, False)
        return True

    for step in range(1, MAX_STEPS + 1):
        print_section(f"Step {step} - Build Context")
        print("Reading the target source file and combining it with pytest output...")
        current_code = read_file(str(TARGET_FILE))
        context = build_context(TASK, current_code, final_result)
        print_detail("Current code", current_code.strip().replace("\n", " | "))
        print_detail("Context size", f"{len(context)} characters")

        print_section(f"Step {step} - Ask Planner")
        print("Asking the planner for a corrected full version of the Python file...")
        corrected_code = ask_llm(context)
        change_summary = summarize_code_change(current_code, corrected_code)
        print_detail("Planner proposed change", change_summary)

        print_section(f"Step {step} - Apply Fix")
        print("Writing the planner output back to the target file...")
        apply_full_file_patch(str(TARGET_FILE), corrected_code)

        print_section(f"Step {step} - Verify Fix")
        print("Re-running pytest to check whether the proposed fix actually works...")
        final_result = run_pytest(str(TARGET_PROJECT))
        passed = is_test_passed(final_result)
        verification_summary = (
            "Tests passed after applying the fix."
            if passed
            else summarize_test_failure(final_result)
        )
        print_detail("Pytest return code", str(final_result["returncode"]))
        print_detail("Tests passed", str(passed))
        print_detail("Verification result", verification_summary)

        summary = "Applied planner fix and re-ran tests."
        actions.append(
            {
                "step": step,
                "summary": summary,
                "problem_found": failure_summary,
                "proposed_change": change_summary,
                "verification": verification_summary,
                "tests_passed": passed,
            }
        )

        log_step(
            str(LOG_PATH),
            {
                "step": step,
                "action": "apply_fix_and_verify",
                "test_returncode": final_result["returncode"],
                "tests_passed": passed,
                "summary": summary,
                "problem_found": failure_summary,
                "proposed_change": change_summary,
                "verification": verification_summary,
            },
        )

        if passed:
            print_section("Done")
            print("The agent found the failing behavior, applied a code fix, and verified it with pytest.")
            generate_report(str(REPORT_PATH), TASK, initial_result, actions, final_result, True, False)
            return True

        failure_summary = verification_summary

    print_section("Retry Limit Reached")
    print("The agent could not produce a passing fix within the retry limit.")
    generate_report(str(REPORT_PATH), TASK, initial_result, actions, final_result, False, True)
    return False


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="AI Coding Agent Harness")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="Run the original single-file demo.")
    mode.add_argument("--evaluate", action="store_true", help="Run all bug_cases and generate evaluation reports.")
    args = parser.parse_args()

    if args.evaluate:
        summary = run_all_cases()
        print("\n=== Evaluation Summary ===")
        print(f"Total cases: {summary['total_cases']}")
        print(f"Passed cases: {summary['passed_cases']}")
        print(f"Failed cases: {summary['failed_cases']}")
        print(f"Pass rate: {summary['pass_rate']:.2f}%")
        print("Summary report: reports/evaluation_summary.md")
        return

    success = run_agent()
    if success:
        print("Repair completed: all tests passed.")
    else:
        print("Repair failed: retry limit reached.")


if __name__ == "__main__":
    main()
