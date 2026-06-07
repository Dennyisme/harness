# Fix Report: case_001_calculator

## Case Description

The add function uses subtraction instead of addition.

## Initial Test Result

- Passed: False
- Return code: 1

```text
============================= test session starts =============================
platform win32 -- Python 3.11.3, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\project\AI Coding Agent Harness
configfile: pytest.ini
plugins: anyio-4.13.0
collected 1 item

tests\test_calculator.py F                                               [100%]

================================== FAILURES ===================================
__________________________________ test_add ___________________________________

    def test_add():
>       assert add(2, 3) == 5
E       assert -1 == 5
E        +  where -1 = add(2, 3)

tests\test_calculator.py:5: AssertionError
=========================== short test summary info ===========================
FAILED tests\test_calculator.py::test_add - assert -1 == 5
============================== 1 failed in 0.08s ==============================


```

## Modified Files

- src/calculator.py

## Code Diff

### src/calculator.py

```diff
--- before/src/calculator.py
+++ after/src/calculator.py
@@ -1,2 +1,2 @@
-def add(a, b):
-    return a - b
+def add(a: int, b: int) -> int:
+    return a + b

```

## Final Test Result

- Passed: True
- Return code: 0

```text
============================= test session starts =============================
platform win32 -- Python 3.11.3, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\project\AI Coding Agent Harness
configfile: pytest.ini
plugins: anyio-4.13.0
collected 1 item

tests\test_calculator.py .                                               [100%]

============================== 1 passed in 0.02s ==============================


```

## Conclusion

All tests passed after the agent applied the fix.
