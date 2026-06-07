# Fix Report: case_003_csv_parser

## Case Description

The parse_price function uses int() and cannot parse decimal prices.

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

tests\test_csv_parser.py F                                               [100%]

================================== FAILURES ===================================
______________________________ test_parse_price _______________________________

    def test_parse_price():
>       assert parse_price("12.5") == 12.5
               ^^^^^^^^^^^^^^^^^^^

tests\test_csv_parser.py:5: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

value = '12.5'

    def parse_price(value):
>       return int(value)
               ^^^^^^^^^^
E       ValueError: invalid literal for int() with base 10: '12.5'

src\csv_parser.py:2: ValueError
=========================== short test summary info ===========================
FAILED tests\test_csv_parser.py::test_parse_price - ValueError: invalid liter...
============================== 1 failed in 0.10s ==============================


```

## Modified Files

- src/csv_parser.py

## Code Diff

### src/csv_parser.py

```diff
--- before/src/csv_parser.py
+++ after/src/csv_parser.py
@@ -1,2 +1,2 @@
 def parse_price(value):
-    return int(value)
+    return float(value)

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

tests\test_csv_parser.py .                                               [100%]

============================== 1 passed in 0.02s ==============================


```

## Conclusion

All tests passed after the agent applied the fix.
