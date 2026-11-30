# V2：可配置的 SQLGlot 结构修复

入口是 `submission/submission_v2.py`，配置是 `submission/config-v2.json`，规则实现位于 `submission/sql_repair_v2/`。继续使用现有 `.venv`；V1 的 `submission/submission.py`、原使用说明、官方源码与数据保留原样。

本版本生成少量可解释的修复假设，再交给官方 `check` 验证。规则操作 SQLGlot AST；题目意图识别和错误消息提取可以使用正则，但不会对 SQL 文本做全局正则替换。没有模型调用、训练、数据库文件直读或任务答案表。

## 配置与开关

默认配置：

```json
{
  "schema": true,
  "aggregation": true,
  "duplicates": true,
  "negation": true,
  "projection": true,
  "remove_distinct": true,
  "text_case": true,
  "repair_on_public_match": false,
  "max_repair_checks": 5
}
```

| 配置项 | 作用 |
|---|---|
| `schema` | 列、别名、列所属表和直接缺失 JOIN 修复。 |
| `aggregation` | 分组粒度、聚合函数及聚合条件位置修复。 |
| `duplicates` | JOIN 后投影去重和按实体主键计数修复。 |
| `negation` | 将有明确否定关系依据的 JOIN 不等式改为 `NOT EXISTS`。 |
| `projection` | 将公开样例列与已有 SELECT 表达式逐列匹配。每列都能唯一对应时才删减或重排，按已移除别名排序时使用原表达式。 |
| `remove_distinct` | 题目允许重复时，尝试移除 SELECT 最外层的 DISTINCT。实际行数少于样例时优先检查。 |
| `text_case` | WHERE 等值条件的文本值出现在题目中时，尝试用 SQLite 的 COLLATE NOCASE 比较该值。 |
| `repair_on_public_match` | 默认 `false`：仅在 V1 的最终候选没有通过公开样例时进入结构修复。设为 `true` 后，通过样例的基线候选也会进入结构审查；通过检查的新修复可以替换原候选，可能改善或降低完整准确率。 |
| `max_repair_checks` | 结构修复候选最多检查几次，整数 `0`–`5`。这是额外上限，实际还受每题总计 8 次工具预算限制；设为 `0` 可关闭结构修复。 |

七个规则开关可以独立组合，全部关闭可复现 V1。旧版完整配置同时包含原有四个规则开关且省略全部三个新开关时，加载器会关闭三个新规则，以便复现历史结果。其他配置中省略的键使用默认值。

配置文件通过 `--checkpoint` 指定。不传此参数时使用上面的默认配置。配置仅在加载时读取；修改后重新运行预测命令。

## 依赖 schema 的四类修复

### 1. `schema`：列、别名、列归属和缺失 JOIN

仅在真实执行反馈报告 `no such column` 或 `ambiguous column name` 时触发。优先使用当前 schema 中的确切列归属；拼写修复限定在已确定的表中，要求相似度高且匹配唯一。缺失 JOIN 要求缺失列有明确所属表，并且有唯一直接外键关系，或唯一、类型兼容且非泛化名称的共享键。后者是较弱推断，检查优先级较低。

例如 `students.full_name` 在 `FROM students AS s` 后应使用别名 `s`。另一个例子是条件列 `grade` 只存在于未加入的学生名单表中，且名单与教师表有唯一 `classroom` 共享键，可生成补 JOIN 的候选。补 JOIN 时会为原来可唯一解析的共享列补上原表限定，避免新增同名列引起歧义。

不做宽泛列名同义词猜测、多跳关系搜索、缺失表名猜测，也不在多条可能 FK 或复合关系之间任意选择。共享键推断只是一种待验证假设。

### 2. `aggregation`：分组、聚合和 HAVING

支持的窄模式包括：题目要求 each/per 实体且同时投影实体列与聚合值时补 `GROUP BY`；对明确数值度量按总量或均值排名，而非单行排名；题意明确时在 `SUM`、`AVG`、`COUNT` 间修正；把 `WHERE` 中独立的聚合 AND 条件移动至 `HAVING`，保留普通行过滤。

例如“哪一年授予学位最多”可以针对 `ORDER BY Degrees DESC LIMIT 1` 生成 `GROUP BY Year ORDER BY SUM(Degrees) DESC LIMIT 1`，前提是题目词、投影、排序和数值 schema 均符合规则。

不会枚举所有聚合函数。数值度量推断主要限制在单表、一个清楚的度量上；复杂表达式、多个独立度量和混合 OR 条件会跳过。当前意图词主要针对英文题目。

### 3. `duplicates`：JOIN 后去重与实体计数

对于无分组、无 LIMIT/OFFSET 的 JOIN 查询，题目明确要求 distinct/unique/different，或真实反馈同时显示重复投影行和超出公开示例的行数时，可生成 `DISTINCT` 候选。

对于 `COUNT(*)` 或基础实体主键计数，要求题目命名基础实体、schema 提供单列主键，且连接等式存在重复该主键的可能性，才生成 `COUNT(DISTINCT 基础实体主键)`。不会给所有 SQL 统一添加 `DISTINCT`；复合主键、分组计数以及 LIMIT 后去重暂不覆盖。

### 4. `negation`：否定关系与 NOT EXISTS

要求题目明确表达“没有、从未、不兼容”等关系否定，SQL 中存在一至两条线性的等值 JOIN，并对末端关联表的字符串列使用 `!=` 或 `NOT (=)`；被排除的字符串值还必须出现在题目中。

例如产品同时兼容 Opera 与另一浏览器时，`browser.name != 'Opera'` 仍可能保留该产品。规则可把完整关联链移入相关 `NOT EXISTS`，排除所有存在 Opera 关系的产品，同时正确保留没有关联记录的实体。

仅处理实体自身列的投影与排序。分支 JOIN、非等值关联、额外关联表过滤、聚合、窗口、星号投影和无法唯一绑定的列会跳过。普通属性不等式，例如“年龄不是 20”，不会因此一律改成关系排除。

## 工具流程与最终选择

1. 对原 SQL **原文**调用 `check`，然后请求固定 `repair_hint`。
2. 检查所有不同的提示；提示等于原 SQL 时复用已有检查。
3. 按 V1 策略确定基线候选：首个通过公开检查的 hint，否则原 SQL。
4. 进入修复后，优先利用已执行成功但未通过公开样例的 SQL 生成输出列、去重和大小写候选。当前没有这类待查候选、启用了依赖 schema 的规则且至少还剩两次调用时，才读取 `schema`。
5. 从原 SQL、hints 和已经检查的修复中生成候选，按规则证据优先级安排检查，使用 AST 格式归一化消除已检查候选。
6. 仅当真实 `check` 反馈执行成功且 `matches_example=true` 时，才能选择该修复。首个通过检查的修复提交；没有通过的修复则保留基线候选。

候选检查后的反馈还能触发下一步规则，例如“补 JOIN → 发现重复 → 添加 DISTINCT”。每次 `act` 仍只返回一个官方动作；所有工具调用合计不超过 8 次，`submit` 免费。公开样例通过不保证三个正式实例全部通过，修复优先级也不等于正确性概率。

输入规则暂限定为单一 SELECT 作用域，跳过 CTE、已有子查询、UNION 和派生表，避免错误绑定列。否定关系修复的输出可以包含新生成的 `NOT EXISTS` 子查询。

## 在现有环境运行

从项目根目录打开 PowerShell，先为本次会话加入导出目录，供入口导入 `sql_repair_v2` 包。`-X utf8` 仅指定当前 Python 进程的编码，不需要重建环境：

```powershell
$env:PYTHONPATH = (Resolve-Path .\submission).Path
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.predict --split validation --method submission/submission_v2.py --checkpoint submission/config-v2.json --workers 4 --output outputs/v2-example-rules/validation.json
.\.venv\Scripts\python.exe -X utf8 -m mp3_sql.score --split validation --predictions outputs/v2-example-rules/validation.json --workers 4 --output outputs/v2-example-rules/validation-score.json
```

新默认配置在训练集答对 **374/480（77.92%）**，比旧 v2 新增答对 15 题，改错 0 题。验证集答对 **89/120（74.17%）**，新增答对 5 题，改错 0 题，平均每题调用工具 **3.425 次**。逐题成绩保存在 `outputs/v2-example-rules/`。下表记录了添加三个新规则之前的历史消融结果，使用 `repair_on_public_match=false`。

| 配置 | 三实例全部正确 | 准确率 | 结构候选检查数（120 题合计） |
|---|---:|---:|---:|
| 全关 `off` | 83/120 | 69.17% | 0 |
| 仅 `schema` | 84/120 | 70.00% | 10 |
| 仅 `aggregation` | 83/120 | 69.17% | 0 |
| 仅 `duplicates` | 83/120 | 69.17% | 0 |
| 仅 `negation` | 83/120 | 69.17% | 0 |
| 四类全开 `all` | 84/120 | 70.00% | 10 |

此配置下的增益来自 `schema`，救回 1 题，没有改错 V1 已正确的题。后三类在“基线公开检查未通过”且满足当前保守触发条件的范围内没有生成新的待检查候选，不能据此认定它们对其他题型无效。全关版本的 120 题预测及完整轨迹与 V1 逐项一致；全部配置均未超过 8 次工具调用。结果和依据见 `outputs/v2/summary.json` 及各目录的 `repair-details.json`。这些都是验证集结果，尚未运行测试集。

运行合成单元测试：

```powershell
$env:PYTHONPATH = (Resolve-Path .\submission).Path
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s submission/tests -v
```

测试中的 SQLite 数据是自行构造的内存样例，不是 benchmark 数据库。正式验证仍由原始官方 predictor/scorer 执行。

## 一次运行消融比较

`submission/evaluate_repairs.py` 调用官方预测和评分命令，保存各版本的配置、预测、评分、修复依据及 `summary.json`。默认比较九种配置，包括全部关闭、七种规则分别单独打开和全部打开。

每种配置在 `outputs/v2/<variant>/` 下保存 `config.json`、`validation.json`、`validation-score.json`、`repair-details.json`，以及 `prediction.log` 和 `score.log`；总表保存在 `outputs/v2/summary.json`。其中 `repair-details.json` 用于查看候选所属规则、触发依据与真实检查反馈。

```powershell
.\.venv\Scripts\python.exe -X utf8 submission/evaluate_repairs.py --variants off projection remove_distinct text_case all --output-dir outputs/v2-example-rules/ablations
```

如果想测试“公开样例已经通过时仍尝试修复”的风险和收益，使用不同输出目录保留对照：

```powershell
.\.venv\Scripts\python.exe -X utf8 submission/evaluate_repairs.py --variants all --audit-public-matches --output-dir outputs/v2-example-rules/audit
```

旧四规则版本的审查模式实测为 **81/120（67.50%）**，相对 V1 救回 1 题、改错 3 题。历史结果保存在 `outputs/v2-audit/summary.json`。当前默认配置采用 `repair_on_public_match=false`。

`--max-repair-checks` 可指定 `0`–`5` 的候选检查上限。已经运行完成后，可用 `--summarize-only` 读取现有输出重新生成汇总，避免重复预测；默认会汇总现有的六种配置，包括已完成的 `all`：

```powershell
.\.venv\Scripts\python.exe -X utf8 submission/evaluate_repairs.py --output-dir outputs/v2 --summarize-only
```

比较时同时看完整正确数、相对关闭规则版本救回和改错的题数、平均工具调用与耗时。额外规则会改变预算和候选竞争关系，单项增益通常不能直接相加。本版本不使用测试集评分反馈来训练或定制规则；最终测试与正式提交仍按根目录 README 执行。
