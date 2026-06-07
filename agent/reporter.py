from pathlib import Path


def write_case_report(report_path: str, result: dict) -> None:
    """Write a Markdown report for one bug case."""
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    diffs = result.get("diffs", {})
    diff_blocks = []
    for filename, diff in diffs.items():
        diff_blocks.append(f"### {filename}\n\n```diff\n{diff}\n```")
    if not diff_blocks:
        diff_blocks.append("No files were modified.")

    conclusion = (
        "All tests passed after the agent applied the fix."
        if result.get("final_test_passed")
        else "The case did not pass within the retry limit."
    )

    report = f"""# Fix Report: {result.get('case_id')}

## Case Description

{result.get('description', '')}

## Initial Test Result

- Passed: {result.get('initial_test_passed')}
- Return code: {result.get('initial_test_result', {}).get('returncode')}

```text
{result.get('initial_test_result', {}).get('stdout', '')}
{result.get('initial_test_result', {}).get('stderr', '')}
```

## Modified Files

{_format_list(result.get('modified_files', []))}

## Code Diff

{chr(10).join(diff_blocks)}

## Final Test Result

- Passed: {result.get('final_test_passed')}
- Return code: {result.get('final_test_result', {}).get('returncode')}

```text
{result.get('final_test_result', {}).get('stdout', '')}
{result.get('final_test_result', {}).get('stderr', '')}
```

## Conclusion

{conclusion}
"""
    Path(report_path).write_text(report, encoding="utf-8")


def write_evaluation_summary(report_path: str, summary: dict) -> None:
    """Write a Markdown benchmark-style summary for all bug cases."""
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for result in summary.get("case_results", []):
        rows.append(
            "| {case_id} | {title} | {status} | {retry_count} | {files} |".format(
                case_id=result.get("case_id"),
                title=result.get("title"),
                status=result.get("status"),
                retry_count=result.get("retry_count"),
                files=", ".join(result.get("modified_files", [])) or "-",
            )
        )

    conclusion = (
        "All cases passed in mock mode evaluation."
        if summary.get("failed_cases") == 0
        else "Some cases still failed and need further planner or harness improvements."
    )

    report = f"""# AI Coding Agent Harness Evaluation Summary

## Overall Result

- Total cases: {summary.get('total_cases')}
- Passed cases: {summary.get('passed_cases')}
- Failed cases: {summary.get('failed_cases')}
- Pass rate: {summary.get('pass_rate'):.2f}%

## Case Results

| Case ID | Title | Status | Retry Count | Modified Files |
|---|---|---|---:|---|
{chr(10).join(rows)}

## Conclusion

{conclusion}
"""
    Path(report_path).write_text(report, encoding="utf-8")


def _format_list(items: list[str]) -> str:
    if not items:
        return "- None"
    return "\n".join(f"- {item}" for item in items)
