# AI Coding Agent Harness

This project is a small, working prototype of an AI coding agent harness. It demonstrates how an agent can run tests, inspect failures, build context for an LLM, apply a proposed code fix, verify the result, and write a repair report.

The demo target is intentionally simple: `target_project/calculator.py` starts with a bug in `add`, while `target_project/test_calculator.py` expects addition to work.

## What AI Agent Harness Engineering Means

AI agent harness engineering is the system around the model. The LLM proposes a fix, but the harness controls the workflow: reading files, running tools, constructing context, applying changes, retrying, logging, and verifying success with tests.

This makes the agent more reliable than a one-shot prompt because every proposed fix is checked by an automated test suite.

## Project Architecture

```text
agent/
  main.py             agent loop and retry control
  planner.py          mock/OpenAI planner interface
  context_builder.py  prompt context construction
  verifier.py         test pass/fail helper
  logger.py           JSONL trace logging and Markdown reporting

tools/
  file_tools.py       UTF-8 file read/write helpers
  test_tools.py       pytest subprocess runner
  patch_tools.py      simple full-file patch helper

target_project/
  calculator.py       intentionally buggy source file
  test_calculator.py  pytest test for the bug

tests/
  test_harness.py     basic tests for harness utilities
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Tests

```bash
pytest
```

The repository-level tests check the harness utilities. The target project test may fail before the repair demo runs because the sample bug is intentional.

## Run the Demo

```bash
python -m agent.main
```

Expected flow:

1. The harness runs pytest on `target_project`.
2. The initial test fails because `add` subtracts instead of adding.
3. The harness builds LLM context from the code and pytest output.
4. The planner returns corrected code. Without `OPENAI_API_KEY`, mock mode is used.
5. The harness writes the fix to `target_project/calculator.py`.
6. The harness runs pytest again and verifies that all target tests pass.
7. The run writes `reports/trace_log.jsonl` and `reports/fix_report.md`.

## Example Output

```text
Repair completed: all tests passed.
```

The trace log contains one JSON object per step, including timestamps, action names, test return codes, pass/fail status, and summaries.

While the demo runs, the terminal also prints what the agent is doing:

- reproducing the failing test
- summarizing the pytest assertion failure
- reading the target source file
- building LLM context
- showing the planner's proposed code change
- applying the fix
- re-running pytest to verify the result

This makes the repair process easier to explain because you can see how the agent moves from failure detection to a verified fix.

## OpenAI API Mode

Mock mode is the default, so the project works without secrets. To experiment with a real model, set:

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4.1-mini"
```

On PowerShell:

```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-4.1-mini"
```

Never hardcode API keys in the repository.

## Why This Is Useful

This project demonstrates the core pieces of AI agent engineering in a form that is small enough to explain in an interview:

- Agent loop design
- Tool calling architecture
- Context construction
- Test-based verification
- Retry control
- Execution trace logging
- Markdown report generation

## Future Improvements

- Apply structured patches instead of replacing a full file.
- Support multiple target files.
- Add richer failure summarization.
- Capture diffs in the final report.
- Add a safer planner output parser.
- Support more test commands beyond pytest.
