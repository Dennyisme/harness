from pathlib import Path

from agent.case_runner import run_case
from agent.reporter import write_evaluation_summary


def discover_cases(cases_root: str = "bug_cases") -> list[Path]:
    """Return case directories that contain metadata.json."""
    root = Path(cases_root)
    if not root.exists():
        return []
    return sorted(path for path in root.iterdir() if (path / "metadata.json").exists())


def run_all_cases(cases_root: str = "bug_cases") -> dict:
    """Run all bug cases and produce an evaluation summary."""
    case_results = [run_case(str(case_path)) for case_path in discover_cases(cases_root)]
    total_cases = len(case_results)
    passed_cases = sum(1 for result in case_results if result["status"] == "passed")
    failed_cases = total_cases - passed_cases
    pass_rate = (passed_cases / total_cases * 100) if total_cases else 0.0
    retry_count = sum(result["retry_count"] for result in case_results)
    modified_files = {
        result["case_id"]: result["modified_files"]
        for result in case_results
    }
    final_status = "passed" if failed_cases == 0 else "failed"

    summary = {
        "total_cases": total_cases,
        "passed_cases": passed_cases,
        "failed_cases": failed_cases,
        "pass_rate": pass_rate,
        "retry_count": retry_count,
        "modified_files": modified_files,
        "final_status": final_status,
        "case_results": case_results,
    }
    write_evaluation_summary("reports/evaluation_summary.md", summary)
    return summary
