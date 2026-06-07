from pathlib import Path

from agent.evaluator import discover_cases
from agent.planner import ask_llm
from agent.verifier import is_test_passed
from tools.diff_tools import generate_diff
from tools.file_tools import read_file, write_file
from tools.test_tools import run_pytest


def test_read_file(tmp_path: Path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello", encoding="utf-8")

    assert read_file(str(file_path)) == "hello"


def test_write_file(tmp_path: Path):
    file_path = tmp_path / "nested" / "sample.txt"

    write_file(str(file_path), "written")

    assert file_path.read_text(encoding="utf-8") == "written"


def test_run_pytest_returns_dictionary(tmp_path: Path):
    test_file = tmp_path / "test_sample.py"
    test_file.write_text("def test_ok():\n    assert True\n", encoding="utf-8")

    result = run_pytest(str(tmp_path))

    assert set(result) == {"returncode", "stdout", "stderr"}
    assert isinstance(result["returncode"], int)
    assert isinstance(result["stdout"], str)
    assert isinstance(result["stderr"], str)


def test_is_test_passed_true():
    assert is_test_passed({"returncode": 0}) is True


def test_is_test_passed_false():
    assert is_test_passed({"returncode": 1}) is False


def test_generate_diff_contains_changed_lines():
    diff = generate_diff(
        "def add(a, b):\n    return a - b\n",
        "def add(a, b):\n    return a + b\n",
        "src/calculator.py",
    )

    assert "--- before/src/calculator.py" in diff
    assert "+++ after/src/calculator.py" in diff
    assert "-    return a - b" in diff
    assert "+    return a + b" in diff


def test_case_metadata_can_be_read():
    metadata = read_file("bug_cases/case_001_calculator/metadata.json")

    assert "case_001_calculator" in metadata
    assert "target_files" in metadata


def test_evaluator_discovers_bug_cases():
    cases = discover_cases("bug_cases")

    assert len(cases) == 5
    assert cases[0].name == "case_001_calculator"


def test_mock_planner_returns_case_specific_fixes():
    assert "s[::-1]" in ask_llm("Fix reverse_string in string_utils")
    assert "float(value)" in ask_llm("Fix parse_price in csv_parser")
    assert "len(password) >= 8" in ask_llm("Fix is_valid_password in password_validator")
    assert 'sum(item["price"] for item in items)' in ask_llm("Fix total_price in shopping_cart")
