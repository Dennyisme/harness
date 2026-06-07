def build_context(task: str, code: str, test_result: dict) -> str:
    """Build a compact prompt containing the task, current code, and test failure."""
    return f"""Task:
{task}

Current source code:
```python
{code}
```

Pytest stdout:
```
{test_result.get("stdout", "")}
```

Pytest stderr:
```
{test_result.get("stderr", "")}
```

Return only the corrected full Python code for the source file. Do not include Markdown fences or explanations.
"""
