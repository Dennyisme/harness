import difflib


def generate_diff(before: str, after: str, filename: str) -> str:
    """Generate a unified Git-style diff for a single file."""
    return "".join(
        difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile=f"before/{filename}",
            tofile=f"after/{filename}",
        )
    )
