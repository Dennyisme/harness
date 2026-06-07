請你接續我目前的 AI Coding Agent Harness 專案進行延伸開發。

目前專案已經具備基本版本：

可以執行 pytest
可以讀取 target_project 裡的程式碼
可以建立 LLM context
可以使用 mock mode 或 OpenAI API mode 產生修正程式
可以寫回修正後的程式碼
可以重新執行 pytest 驗證
可以產生 trace_log.jsonl 與 fix_report.md

我希望你把這個專案延伸成：

AI Coding Agent Harness 2.0：多案例程式修復與自動化評估系統
一、開發目標

請在現有專案基礎上，加入「多個 bug case 的自動修復與評估功能」。

新版系統不再只修復單一 target_project/calculator.py，而是可以從多個 bug case 中逐一執行：

複製或載入指定 bug case
執行 pytest
讀取錯誤訊息
選擇需要修復的檔案
建立 LLM context
產生修正程式
寫回修正
重新測試
記錄每個 case 的結果
最後產生總評估報告

請優先完成「可以穩定執行」的版本，不要過度複雜化。

二、新增功能需求
1. 新增 bug_cases 資料夾

請新增：

bug_cases/
├── case_001_calculator/
├── case_002_string_utils/
├── case_003_csv_parser/
├── case_004_password_validator/
└── case_005_shopping_cart/

每個 case 裡面都要有：

src/
tests/
metadata.json

範例：

bug_cases/case_001_calculator/
├── src/
│   └── calculator.py
├── tests/
│   └── test_calculator.py
└── metadata.json

metadata.json 內容格式請設計成：

{
  "case_id": "case_001_calculator",
  "title": "Calculator add function bug",
  "description": "The add function uses subtraction instead of addition.",
  "target_files": ["src/calculator.py"],
  "test_command": "python -m pytest tests"
}
2. 建立 5 個 bug cases

請建立以下 5 個簡單但具代表性的 bug cases。

Case 1：Calculator

Bug：

def add(a, b):
    return a - b

測試應該檢查：

assert add(2, 3) == 5
Case 2：String Utils

Bug：

def reverse_string(s):
    return s

測試應該檢查：

assert reverse_string("abc") == "cba"
Case 3：CSV Parser

Bug：

def parse_price(value):
    return int(value)

測試應該檢查：

assert parse_price("12.5") == 12.5

正確邏輯應該使用 float()。

Case 4：Password Validator

Bug：

def is_valid_password(password):
    return len(password) > 3

測試應該檢查：

assert is_valid_password("abc12345") is True
assert is_valid_password("abc") is False

正確邏輯應該要求密碼長度至少 8 碼。

Case 5：Shopping Cart

Bug：

def total_price(items):
    return len(items)

測試應該檢查：

items = [
    {"name": "apple", "price": 10},
    {"name": "banana", "price": 15}
]
assert total_price(items) == 25

正確邏輯應該加總 item 的 price。

三、新增核心模組

請新增或修改以下模組。

1. agent/evaluator.py

負責批次執行所有 bug cases。

需要提供：

def run_all_cases(cases_root: str = "bug_cases") -> dict:
    ...

功能：

掃描 bug_cases/ 底下所有 case
逐一呼叫 agent 修復流程
收集每個 case 的結果
統計：
total_cases
passed_cases
failed_cases
pass_rate
retry_count
modified_files
final_status
2. agent/case_runner.py

負責單一 case 的修復流程。

需要提供：

def run_case(case_path: str, max_steps: int = 3) -> dict:
    ...

功能：

讀取 metadata.json
執行該 case 的 pytest
如果測試失敗，讀取 target_files
建立 context
呼叫 planner
寫回修正程式
重新執行測試
最多重試 3 次
回傳該 case 的修復結果

回傳格式建議：

{
    "case_id": "case_001_calculator",
    "title": "Calculator add function bug",
    "status": "passed",
    "retry_count": 1,
    "modified_files": ["src/calculator.py"],
    "initial_test_passed": False,
    "final_test_passed": True
}
3. tools/diff_tools.py

新增 Git-style diff 功能。

需要提供：

def generate_diff(before: str, after: str, filename: str) -> str:
    ...

請使用 Python 標準函式庫 difflib。

diff 格式類似：

--- before/src/calculator.py
+++ after/src/calculator.py
@@
-    return a - b
+    return a + b
4. agent/reporter.py

負責產生報告。

請提供兩種報告：

單一 case 報告

輸出到：

reports/fix_reports/{case_id}_report.md

內容包含：

# Fix Report: case_001_calculator

## Case Description

## Initial Test Result

## Modified Files

## Code Diff

## Final Test Result

## Conclusion
總評估報告

輸出到：

reports/evaluation_summary.md

內容包含：

# AI Coding Agent Harness Evaluation Summary

## Overall Result

Total cases:
Passed cases:
Failed cases:
Pass rate:

## Case Results

| Case ID | Title | Status | Retry Count | Modified Files |
|---|---|---|---:|---|

## Conclusion
四、修改現有 main.py

請修改 agent/main.py，支援兩種執行模式。

模式一：執行單一 demo
python -m agent.main --demo

這個模式可以保留原本 target_project 的簡單 demo。

模式二：執行所有 bug cases
python -m agent.main --evaluate

這個模式會執行 bug_cases/ 底下所有 case，並產生：

reports/fix_reports/
reports/evaluation_summary.md
reports/trace_logs/

請使用 argparse 實作。

五、保留 Mock Mode

請務必保留 mock mode。

如果沒有設定 OPENAI_API_KEY，系統仍然要可以執行。

Mock mode 可以根據 case_id 或 context 關鍵字回傳對應修正，例如：

calculator → return a + b
reverse_string → return s[::-1]
parse_price → return float(value)
password_validator → return len(password) >= 8
shopping_cart → return sum(item["price"] for item in items)

這樣不用 API key 也可以完整展示專案。

六、安全限制

請加入基本安全限制：

Agent 只能修改目前 case 的 src/ 資料夾內檔案。
不允許修改 tests/。
不允許刪除檔案。
不允許執行任意 shell 指令，只能執行 metadata.json 中定義的 pytest 指令。
寫入檔案前，請先產生 diff。
如果 LLM 回傳內容包含 Markdown code fence，例如 ```python，請自動清理，只保留純 Python 程式碼。
七、測試需求

請新增或更新 tests/ 裡的測試，至少包含：

generate_diff() 可以產生 diff。
run_pytest() 可以回傳 returncode/stdout/stderr。
is_test_passed() 可以正確判斷測試結果。
metadata.json 可以被讀取。
evaluator 可以掃描 bug_cases。
mock planner 可以根據不同 case 回傳不同修正。

執行方式：

python -m pytest
八、README 更新

請更新 README，內容包含：

專案介紹
Harness Engineering 是什麼
Version 1 功能
Version 2 新增功能
系統架構
如何安裝
如何執行 demo
如何執行 evaluation
報告輸出位置
履歷亮點

請加入這段專案定位：

This project demonstrates a test-driven AI coding agent harness. Instead of simply asking an LLM to fix code, the system provides the surrounding engineering workflow: test execution, context construction, tool-based file editing, retry control, patch diff generation, verification, trace logging, and benchmark-style evaluation.
九、開發原則

請遵守以下原則：

先確保功能可以跑，不要過度設計。
優先使用 Python 標準函式庫。
保持程式碼清楚易懂，適合學生面試時解釋。
每個 function 不要太長。
加上必要註解。
不要破壞目前已經存在的 demo 功能。
不要硬編碼絕對路徑。
不要把 API key 寫進程式碼。
產生報告時，請清楚呈現初始測試失敗、修復過程與最終測試通過。
十、完成後請幫我確認

請你完成後執行：

python -m pytest
python -m agent.main --evaluate

並確認：

所有 harness tests 通過。
所有 bug cases 可以被執行。
evaluation_summary.md 有產生。
每個 case 都有自己的 fix report。
報告中有 code diff。
沒有 API key 也可以用 mock mode 完整跑完。
README 有更新。

最後請整理你修改了哪些檔案，以及如何執行這個專案。