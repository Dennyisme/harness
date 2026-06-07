from tools.file_tools import write_file


def apply_full_file_patch(path: str, corrected_code: str) -> None:
    """Apply the planner output by replacing the target file with full corrected code."""
    write_file(path, corrected_code)
