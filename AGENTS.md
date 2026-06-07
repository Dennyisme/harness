Project Overview

This project is an AI Coding Agent Harness for automated bug fixing and test verification.

The goal is to build a small but complete harness engineering project that demonstrates how an AI agent can:

Read source code files.
Run automated tests.
Analyze test failures.
Build useful context for an LLM.
Ask an LLM to propose a code fix.
Apply the fix to the target file.
Re-run tests to verify the result.
Retry if the fix fails.
Log every step of the execution.
Generate a final Markdown repair report.

This project should focus on harness engineering, not just simple prompt engineering. The LLM is only one component. The main value of this project is the surrounding system that manages tools, execution flow, verification, retry logic, logging, and reporting.

Main Objective

Build a minimal but working prototype of an AI coding agent that can fix a simple Python bug.

The first target project should be:

target_project/
├── calculator.py
└── test_calculator.py

Example bug:

def add(a, b):
    return a - b

Example test:

from calculator import add

def test_add():
    assert add(2, 3) == 5

The harness should run pytest, detect the failure, ask the LLM to fix the code, write the corrected code back to calculator.py, run pytest again, and generate a report.

Expected Repository Structure

Please create or maintain the following structure:

ai-agent-harness/
├── agent/
│   ├── __init__.py
│   ├── main.py
│   ├── planner.py
│   ├── context_builder.py
│   ├── verifier.py
│   └── logger.py
│
├── tools/
│   ├── __init__.py
│   ├── file_tools.py
│   ├── test_tools.py
│   └── patch_tools.py
│
├── target_project/
│   ├── calculator.py
│   └── test_calculator.py
│
├── reports/
│   ├── trace_log.jsonl
│   └── fix_report.md
│
├── tests/
│   └── test_harness.py
│
├── requirements.txt
├── README.md
└── AGENTS.md
Core Components
1. Agent Loop

The main agent loop should be implemented in:

agent/main.py

The loop should follow this flow:

1. Run pytest on target_project.
2. If tests pass, stop.
3. If tests fail, read the target source file.
4. Build context using the source code and test output.
5. Ask the LLM planner for a corrected version of the code.
6. Write the corrected code back to the file.
7. Log the action and result.
8. Repeat until tests pass or max retry limit is reached.
9. Generate a final report.

Use a maximum retry limit, for example:

MAX_STEPS = 3
2. File Tools

Implement file operations in:

tools/file_tools.py

Required functions:

def read_file(path: str) -> str:
    ...

def write_file(path: str, content: str) -> None:
    ...

Use UTF-8 encoding.

3. Test Tools

Implement test execution in:

tools/test_tools.py

Required function:

def run_pytest(project_path: str) -> dict:
    ...

The function should use subprocess.run and return:

{
    "returncode": int,
    "stdout": str,
    "stderr": str
}

Do not hide test output. The output is needed for context construction and reporting.

4. Context Builder

Implement context construction in:

agent/context_builder.py

Required function:

def build_context(task: str, code: str, test_result: dict) -> str:
    ...

The context should include:

- The task description
- The current source code
- The pytest stdout
- The pytest stderr
- Clear instruction to return only the corrected full Python code

The context should be concise and structured.

5. Planner

Implement LLM interaction in:

agent/planner.py

Required function:

def ask_llm(context: str) -> str:
    ...

For the first version, support two modes:

Mock mode

Mock mode should return a fixed corrected version of the calculator function. This allows the project to work without an API key.

Example:

def ask_llm(context: str) -> str:
    return '''def add(a, b):
    return a + b
'''
OpenAI API mode

Also provide a clear placeholder or optional implementation for calling the OpenAI API.

Use environment variable:

OPENAI_API_KEY

Do not hardcode API keys.

If no API key is found, use mock mode by default.

6. Verifier

Implement verification in:

agent/verifier.py

Required function:

def is_test_passed(test_result: dict) -> bool:
    return test_result["returncode"] == 0
7. Logger

Implement trace logging in:

agent/logger.py

Required function:

def log_step(log_path: str, step_data: dict) -> None:
    ...

Use JSON Lines format.

Each log entry should include:

- timestamp
- step number
- action name
- test return code
- whether tests passed
- summary of what happened

The log file should be:

reports/trace_log.jsonl
8. Report Generator

Create a simple report generation function.

It may be placed in:

agent/logger.py

or a separate file:

agent/reporter.py

The final report should be saved to:

reports/fix_report.md

The report should include:

# AI Agent Fix Report

## Task

## Initial Test Result

## Actions Taken

## Final Test Result

## Conclusion

If the fix succeeds, clearly say that all tests passed.

If the fix fails after max retries, clearly say that the harness reached the retry limit.

Safety and Constraints

Please follow these constraints:

Only modify files inside target_project/ unless the task explicitly requires changing harness code.
Do not delete files.
Do not hardcode secrets or API keys.
Do not execute dangerous shell commands.
Do not use network access unless explicitly needed.
Keep the project simple and readable.
Prefer clear Python code over complex abstractions.
Add comments where the harness logic may not be obvious.
Make sure the project works even without OpenAI API by using mock mode.
Testing Instructions

After implementation, run:

pip install -r requirements.txt
pytest
python -m agent.main

The expected result is:

1. Initial pytest on target_project fails.
2. Agent reads the failing code.
3. Agent applies a fix.
4. Final pytest on target_project passes.
5. reports/trace_log.jsonl is created.
6. reports/fix_report.md is created.

Also add basic tests in:

tests/test_harness.py

The tests should check:

- read_file works
- write_file works
- run_pytest returns a dictionary
- is_test_passed returns True when returncode is 0
- is_test_passed returns False when returncode is not 0
Code Style

Use:

Python 3.10+
Type hints where reasonable
Clear function names
Small functions
Readable control flow

Avoid:

Over-engineering
Unnecessary frameworks
Large classes
Hidden side effects
Hardcoded absolute paths
README Requirements

Please also create a clear README.md explaining:

1. What this project does
2. What AI Agent Harness Engineering means
3. Project architecture
4. How to install dependencies
5. How to run the demo
6. Example output
7. Why this project is useful for demonstrating AI agent engineering
8. Future improvements

The README should explain that this project demonstrates:

- Agent loop design
- Tool calling architecture
- Context construction
- Test-based verification
- Retry control
- Execution trace logging
- Markdown report generation
Final Deliverable

The final project should be a working prototype of an AI coding agent harness.

The most important success criteria are:

1. The project can be run locally.
2. The harness can fix the sample calculator bug.
3. The fix is verified by pytest.
4. Logs and reports are generated.
5. The code is simple enough for a student to explain in an interview.

Please implement the project step by step and keep the code understandable.