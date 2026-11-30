# SQL 修复 v3

入口为 `submission/submission_v3.py`。v3 先运行 v2。只有 v2 准备提交的 SQL 未通过公开样例、并且还有检查预算时，才尝试以下两种候选。

1. **去掉 JOIN**。依次尝试只保留原查询中的一张表。投影、过滤、分组和排序中的列都必须能由这张表提供。
2. **补输出列**。根据题目 `example.columns` 的顺序重建 SELECT 列表。支持唯一归属的列以及 `COUNT`、`SUM`、`AVG`、`MIN`、`MAX`。遇到重复表头或无法定位的列时跳过这条候选。

v3 通过官方 `schema` 工具获取表结构，优先复用 v2 已获得的结果。新候选按以上顺序逐条调用 `check`，首个通过公开样例的候选即提交，全部失败则提交 v2 的选择。v2 和 v3 共用每题 8 次工具调用预算和默认 5 次修复检查上限。

## 复现评分

在项目根目录运行以下 PowerShell 命令。v3 复用 v2 配置，训练集和验证集的预测轨迹及评分保存在 `outputs/v3/`。

```powershell
$env:PYTHONPATH = (Resolve-Path submission).Path
foreach ($splitName in 'train', 'validation') {
    .\.venv\Scripts\python.exe -X utf8 -m mp3_sql.predict --split $splitName --method submission/submission_v3.py --checkpoint submission/config-v2.json --workers 2 --output "outputs/v3/$splitName.json"
    if ($LASTEXITCODE -ne 0) { throw "Prediction failed for $splitName" }
    .\.venv\Scripts\python.exe -X utf8 -m mp3_sql.score --split $splitName --predictions "outputs/v3/$splitName.json" --workers 2 --output "outputs/v3/$splitName-score.json"
    if ($LASTEXITCODE -ne 0) { throw "Scoring failed for $splitName" }
}
```
