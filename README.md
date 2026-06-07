# AI Coding Agent Harness

This project demonstrates a test-driven AI coding agent harness. Instead of simply asking an LLM to fix code, the system provides the surrounding engineering workflow: test execution, context construction, tool-based file editing, retry control, patch diff generation, verification, trace logging, and benchmark-style evaluation.

The project started as a single bug repair demo and now includes Version 2: a multi-case automated repair and evaluation system.

## What Harness Engineering Means

AI agent harness engineering is the system around the model. The LLM proposes a fix, but the harness controls the workflow:

- run tests
- capture failures
- read source files
- build concise repair context
- call a planner
- apply code changes
- verify with tests
- retry when needed
- log every step
- generate human-readable reports

This makes the project more reliable and explainable than a one-shot prompt.

## Version 1 Features

Version 1 keeps a simple single-file demo in `target_project/`.

- runs pytest on `target_project`
- reads `target_project/calculator.py`
- builds LLM context from code and pytest output
- uses mock mode when `OPENAI_API_KEY` is not set
- writes the corrected code back
- verifies with pytest
- generates `reports/trace_log.jsonl`
- generates `reports/fix_report.md`

Run the demo:

```bash
python -m agent.main --demo
```

Running without arguments also defaults to demo mode.

## Version 2 Features

Version 2 adds multi-case repair and benchmark-style evaluation.

- five independent bug cases under `bug_cases/`
- each case has `src/`, `tests/`, and `metadata.json`
- batch evaluator scans all cases
- per-case repair loop
- case-specific mock planner fixes
- safety checks that only allow edits inside each case's `src/`
- metadata test command validation
- Markdown code fence cleanup from planner output
- Git-style diff generation before writing fixes
- one fix report per case
- one total evaluation summary
- one trace log per case

Run all cases:

```bash
python -m agent.main --evaluate
```

Expected mock-mode result:

```text
Total cases: 5
Passed cases: 5
Failed cases: 0
Pass rate: 100.00%
```

## Project Architecture

```text
agent/
  main.py             CLI entrypoint, demo mode, evaluation mode
  planner.py          mock/OpenAI planner interface
  context_builder.py  prompt context construction
  verifier.py         test pass/fail helper
  logger.py           JSONL trace logging and v1 report generation
  case_runner.py      single bug case repair loop
  evaluator.py        batch evaluation across bug_cases
  reporter.py         v2 case reports and evaluation summary

tools/
  file_tools.py       UTF-8 file read/write helpers
  test_tools.py       pytest subprocess runner
  patch_tools.py      simple full-file patch helper
  diff_tools.py       Git-style unified diff helper

target_project/
  calculator.py       v1 demo source file
  test_calculator.py  v1 demo pytest test

bug_cases/
  case_001_calculator/
  case_002_string_utils/
  case_003_csv_parser/
  case_004_password_validator/
  case_005_shopping_cart/

tests/
  test_harness.py     harness utility tests
```

## Bug Cases

| Case | Bug | Correct Fix |
|---|---|---|
| `case_001_calculator` | `add` subtracts | use `a + b` |
| `case_002_string_utils` | `reverse_string` returns original string | use `s[::-1]` |
| `case_003_csv_parser` | `parse_price` uses `int()` | use `float(value)` |
| `case_004_password_validator` | password length rule is too short | use `len(password) >= 8` |
| `case_005_shopping_cart` | total returns item count | sum item prices |

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Harness Tests

```bash
python -m pytest
```

The tests check:

- file reading and writing
- pytest runner return structure
- pass/fail verification
- diff generation
- metadata readability
- bug case discovery
- mock planner case-specific fixes

## Reports

Demo mode writes:

- `reports/trace_log.jsonl`
- `reports/fix_report.md`

Evaluation mode writes:

- `reports/fix_reports/{case_id}_report.md`
- `reports/evaluation_summary.md`
- `reports/trace_logs/{case_id}.jsonl`

Each case report includes:

- case description
- initial test result
- modified files
- code diff
- final test result
- conclusion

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

## Resume Highlights

This project is useful on a resume because it demonstrates practical AI agent engineering beyond prompt writing:

- built a test-driven automated code repair harness
- designed a tool-based agent loop for reading files, running tests, applying fixes, and verifying results
- implemented multi-case benchmark evaluation
- added trace logs, Markdown reports, and code diffs for observability
- preserved mock mode so the system runs without external API access

## Future Improvements

- apply structured patches instead of full-file replacement
- support multi-file repairs per case
- add richer failure summarization
- capture planner prompts in reports
- support more test commands beyond pytest with a safe allowlist
