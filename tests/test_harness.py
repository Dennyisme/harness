from pathlib import Path

from agent.verifier import is_test_passed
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
