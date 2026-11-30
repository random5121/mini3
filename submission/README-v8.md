# v8 候选排序、文本取值与 SQL 结构预测

v8 是在 v7 上开展的独立实验。默认入口 `submission_v8.py` 使用成对排序器和文本取值核查。按本轮验证集的正确数和工具成本，推荐入口为 `submission_v7.py`。在同一批 120 道验证题上，两者均答对 97 题，v7 使用 440 次工具，默认 v8 使用 540 次。v7 的训练集为 403/480，默认 v8 为 406/480。

## 方法

- **成对排序。** 先运行 v7，再比较已通过候选，以及删除无引用的 JOIN、调整分组键、纠正输出列、改变去重或计数方式等有限变体。训练程序对每个候选位置重新生成真实轨迹，用官方 scorer 标注三实例正确性。运行时结合题目与 SQL 的特征打分，优先检查能超过当前选择的变体。只有已通过公开检查的候选可以替换已通过的基线。
- **文本取值。** 对执行失败、公开空结果、零计数或 NULL 的简单查询，如果题目支持某个文本条件，则用至多一次官方 execute 查询该列中的可能拼写。精确值已存在、备选不唯一或结果截断时停止。只有唯一近似值产生的新 SQL 通过 check 才换选。
- **显式题意。** 独立实验针对“同时满足”“出现次数最多或最少”“比所有对象更高或更低”等问题，构造交集、分组计数或 MAX/MIN 子查询，再用公开检查验证。
- **结构预测。** 另一组独立实验从全部 480 条训练参考 SQL 提取 17 个结构标签。用题目词和词对、表头类型、排序要求和原稿结构拟合带正则化的逻辑回归。输入特征至少在三个训练数据库上出现。模型可用于安排失败后的重建检查，也可重新选择已通过的候选。

成对排序的训练候选池覆盖 480 题、118 个训练数据库。60 题的候选同时包含三实例正确和错误的 SQL。逐题选最佳可达 416/480，固定池中首选为 404/480。训练程序按数据库做五折留出预测，以换选净收益和改错数选择阈值。阈值取 1 时，相对池中首选救回 1 题、改错 0 题。该结果用于选择阈值。模型权重仅由训练集拟合，验证集用于比较版本。推理不读取训练样本、评分参考、额外数据库或测试标签。

## 官方验证集

| 配置 | 正确数 | 相对 v7 救回 / 改错 | 工具调用总数 |
|---|---:|---:|---:|
| v7 默认 | 97 | — | 440 |
| 成对排序 | 97 | 0 / 0 | 533 |
| 文本取值 | 97 | 0 / 0 | 447 |
| 默认 v8，成对排序与文本取值 | 97 | 0 / 0 | 540 |
| 显式题意 | 97 | 0 / 0 | 447 |
| 显式题意与文本取值 | 97 | 0 / 0 | 454 |
| 结构模型，仅安排检查 | 97 | 0 / 0 | 440 |
| 结构模型，仅最终换选 | 95 | 1 / 3 | 447 |
| 结构模型，同时安排检查和换选 | 95 | 1 / 3 | 447 |

结构模型学到的是常见查询写法。长相不同的两条 SQL 可能在三实例上等价，而结构相同的两条 SQL 也可能引用不同的实体。实际换选有收益也有回归，本轮没有观察到 v8 超过 v7 的验证集成绩。

## 复现与数据来源

使用 Python 3.11 或 3.12 和根目录 `requirements.txt`。本次环境为 Windows、Python 3.12.14、SQLGlot 27.29.0。项目根目录下的 PowerShell 命令如下。

```powershell
$env:PYTHONPATH = (Resolve-Path submission).Path + ';' + (Resolve-Path .).Path
python -X utf8 -m mp3_sql.predict --split validation --method submission/submission_v8.py --workers 2 --output outputs/v8/validation.json
python -X utf8 -m mp3_sql.score --split validation --predictions outputs/v8/validation.json --workers 2 --output outputs/v8/validation-score.json
```

已附 `ranker-v8.json` 与 `shapes-v8.json` 两个小型非 LLM 模型。只需重建模型时，在上述环境运行：

```powershell
$env:PYTHONHASHSEED = '0'
python -X utf8 experiments/train_ranker_v8.py --workers 2
python -X utf8 experiments/train_shapes_v8.py
```

训练程序固定读取官方 train split。成对排序的五折结果、模型和训练集哈希在 `outputs/v8/fit/summary.json`；结构预测的训练设置、来源和哈希在 `outputs/v8/shape-fit.json`。各消融使用对应子目录的 `config.json` 作为 predictor 的 `--checkpoint`，并输出到该子目录。所有实验共享官方每题八次工具预算。本轮实现与分析使用了 Codex 协助。
