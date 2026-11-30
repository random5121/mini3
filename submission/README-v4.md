# SQL 修复 v4

入口是 `submission/submission_v4.py`。默认启用两个开关，并继承 v3 默认配置。每道题先检查原稿，再读取固定 hints，共享 8 次工具调用和至多 5 次额外候选检查。

- **`joint`（单表组合修复）**。取得官方 schema 后，从已经检查过的原稿和 hint 中尝试同时选择一张表、按公开表头重建 SELECT，并保留可绑定的过滤、分组和排序。只有一个目标表满足条件时，优先检查该候选。例如查询某人的职位、电话和入职日期，草稿却从额外连接的表取姓名，一次编辑就能同时修复 FROM 和 SELECT。规则限定单层 SELECT，跳过外连接和带额外过滤的连接。对题目是否提及被移除的表，使用英文词形匹配判断。
- **`rerank`（空样例候选选择）**。在准备提交、公开样例为零行且已有多个通过检查的候选时，比较查询结构及 WHERE 条件。只在其余结构一致、条件差异有词面证据时更换选择。例如题目只要求某教室的教师，候选额外要求教师编号大于 20，而另一条已通过的 SQL 仅保留教室条件，规则会选择后一条。此步骤不额外调用工具。隐含条件、复杂子查询、不同 JOIN 路径等情况仍有覆盖局限。

## 验证结果

下表使用同一份官方验证集的 120 题，每题需要三个实例全部通过。相对 v3 的新增和改错按题目 ID 对比。

| 版本 | 正确数 | 准确率 | 新增 / 改错 | 工具调用总数 |
|---|---:|---:|---:|---:|
| v3 | 93 | 77.50% | 基线 | 432 |
| 仅单表组合修复 | 93 | 77.50% | 0 / 0 | 431 |
| 仅空样例候选选择 | 93 | 77.50% | 0 / 0 | 432 |
| 完整 v4 | 93 | 77.50% | 0 / 0 | 431 |

组合修复改变了两道原本就正确的题的最终 SQL，其中一道少用一次检查。验证集中有 13 道题同时满足公开样例为空和至少两条 SQL 通过检查，候选选择规则在这些题上均保留了 v3 的选择。

## 复现

使用 Python 3.11 或 3.12，在项目根目录安装 `requirements.txt`。下面的 PowerShell 命令生成完整 v4 的预测和逐题评分。

```powershell
$env:PYTHONPATH = (Resolve-Path submission).Path
python -X utf8 -m mp3_sql.predict --split validation --method submission/submission_v4.py --workers 2 --output outputs/v4/validation.json
python -X utf8 -m mp3_sql.score --split validation --predictions outputs/v4/validation.json --workers 2 --output outputs/v4/validation-score.json
```

单项消融在预测命令中分别加上 `--checkpoint outputs/v4/joint/config.json` 或 `--checkpoint outputs/v4/rerank/config.json`，并将预测和评分路径改为相应子目录。v3 同环境基线位于 `outputs/v4/baseline/`，使用 `submission/submission_v3.py` 和 `submission/config-v2.json`。本次运行使用 Windows、Python 3.12.14、SQLGlot 27.29.0 和两个 worker。
