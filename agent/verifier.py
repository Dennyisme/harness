def is_test_passed(test_result: dict) -> bool:
    return test_result["returncode"] == 0
