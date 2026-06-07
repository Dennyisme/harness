import subprocess
import sys


def run_pytest(project_path: str, cwd: str | None = None) -> dict:
    """Run pytest for a project path and return the complete process result."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", project_path],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
