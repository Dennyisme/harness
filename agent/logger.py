import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


def log_step(log_path: str, step_data: dict) -> None:
    """Append one JSON Lines trace entry."""
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **step_data,
    }
    with Path(log_path).open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(entry) + "\n")


def generate_report(
    report_path: str,
    task: str,
    initial_result: dict,
    actions: Iterable[dict],
    final_result: dict,
    success: bool,
    reached_retry_limit: bool,
) -> None:
    """Write a concise Markdown report for the repair run."""
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    action_lines = []
    for action in actions:
        action_lines.extend(
            [
                f"### Step {action['step']}",
                "",
                f"- Summary: {action['summary']}",
                f"- Problem found: {action.get('problem_found', 'N/A')}",
                f"- Proposed change: {action.get('proposed_change', 'N/A')}",
                f"- Verification: {action.get('verification', 'N/A')}",
                f"- Tests passed: {action.get('tests_passed')}",
                "",
            ]
        )
    if not action_lines:
        action_lines = ["- No fix was needed because tests already passed."]

    if success:
        conclusion = "All tests passed after the harness applied the fix."
    elif reached_retry_limit:
        conclusion = "The harness reached the retry limit before all tests passed."
    else:
        conclusion = "The run stopped before a verified fix was produced."

    report = f"""# AI Agent Fix Report

## Task

{task}

## Initial Test Result

- Return code: {initial_result.get('returncode')}

```text
{initial_result.get('stdout', '')}
{initial_result.get('stderr', '')}
```

## Actions Taken

{chr(10).join(action_lines)}

## Final Test Result

- Return code: {final_result.get('returncode')}

```text
{final_result.get('stdout', '')}
{final_result.get('stderr', '')}
```

## Conclusion

{conclusion}
"""
    Path(report_path).write_text(report, encoding="utf-8")
