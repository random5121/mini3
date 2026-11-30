# SQL Repair Agent：第一个工作版本

可配置的 SQLGlot 结构修复版本见 [README-v2.md](README-v2.md)，其入口为 `submission_v2.py`；本文件及 `submission.py` 保留第一版作为对照。

使用现有 Python 环境；官方代码和数据保持原样。本版本不需要模型、API、训练或配置文件。

## 决策流程

1. 对原始 SQL 原文调用 `check`。
2. 无论原 SQL 是否通过公开样例，都调用 `repair_hint`。
3. 按提示顺序对 SQL 字符串精确去重，跳过空字符串和超过 16,000 UTF-8 字节的提示。
4. 对每个尚未检查的不同提示调用 `check`。提示与原 SQL 相同时复用已有反馈。
5. 检查完成后，提交提示顺序中第一个执行成功且 `matches_example=True` 的候选；没有通过的提示时提交原 SQL。

每次 `act` 只返回一个动作，状态从官方 `history` 重建。四条提示最多产生六次收费调用（一次原 SQL 检查、一次提示调用、最多四次候选检查）；预算耗尽时直接选择并提交。公开样例匹配不代表三个评分实例全部通过。

本版本只消除完全相同的 SQL 字符串，不做 AST 归一化或语义修复。暂不使用 schema、检索或模型。

## 验证集运行

在项目根目录的 PowerShell 中执行，无需激活环境或设置 PYTHONPATH。`-X utf8` 只作用于本次 Python 进程，确保官方工具读取 JSON 时与输出文件的 UTF-8 编码一致，避免 Windows 默认编码导致轨迹重放失败：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.predict --split validation --method submission/submission.py --workers 4 --output outputs/v1/validation.json
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.score --split validation --predictions outputs/v1/validation.json --workers 4 --output outputs/v1/validation-score.json
```

本版本没有 checkpoint，不要传入 `--checkpoint`。

已在当前环境使用以上官方命令验证：120 题中 83 题通过全部三个评分实例，准确率 69.17%，平均工具调用 3.08 次。预测耗时约 7.70 秒，评分约 18.36 秒；这些是本机验证集记录。完整预测与评分分别保存在 `outputs/v1/validation.json`、`outputs/v1/validation-score.json`，尚未运行测试集。

## 测试集运行

```powershell
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.predict --split test --method submission/submission.py --workers 4 --output outputs/test.json
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.score --split test --predictions outputs/test.json --workers 4 --output outputs/test-score.json
```

Linux 上将解释器路径替换为对应环境的 Python，使用相同参数。本目录是工作代码起点；正式提交仍需按根目录 README 补齐报告、依赖说明、复现记录及其他要求。
