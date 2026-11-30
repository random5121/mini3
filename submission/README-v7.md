# v6 外键修复与 v7 查询重建

v7 默认入口为 `submission/submission_v7.py`。在 Python 3.12.14、SQLGlot 27.29.0、两个 worker 的同一环境中，官方验证集由 v5 的 93/120 提升至 97/120。新增答对 4 题，原先答对的 93 题全部保住。训练集由 394/480 提升至 403/480，救回 15 题，改错 6 题。

| 验证集配置 | 三实例正确 | 相对 v5 救回 / 改错 | 工具调用总数 |
|---|---:|---:|---:|
| v5 | 93/120 | — | 431 |
| v6，仅在 v5 失败后补外键路径 | 93/120 | 0 / 0 | 436 |
| v7，在提示失败后提前重建 | 97/120 | 4 / 0 | 441 |
| v7 默认，优先保留一次既有修复机会 | 97/120 | 4 / 0 | 440 |
| v7，提前重建并复查已通过的投影和去重 | 97/120 | 5 / 1 | 461 |

v6 在 v5 准备提交且所有公开检查均失败时使用剩余预算。它从 `schema` 建立外键图，搜索最多四条边的连接路径，优先使用声明的外键，最多允许一条同名、类型相容的单列主键推断边。路径并列时放弃。整个验证集额外调用两次 schema、三次 check，没有新增三实例正确题。

v7 在原稿和提示都失败时提前安排重建。预算允许时先保留一次原修复器的机会，再把公开表头、问题中的数量或集合约束、草稿中的过滤条件与 schema 组合成候选，至多尝试两条。随后仍可用剩余预算执行原流程。所有新候选都经过真实检查。验证集救回的四类查询分别涉及分组计数阈值、跨表金额过滤、跨表最大值及集合差。训练集也出现了因预算竞争而未能检查原正确候选的情况。

在项目根目录，使用已安装官方依赖的 Python 3.11 或 3.12：

```powershell
$env:PYTHONPATH = (Resolve-Path submission).Path
python -X utf8 -m mp3_sql.predict --split validation --method submission/submission_v7.py --workers 2 --output outputs/v7/validation.json
python -X utf8 -m mp3_sql.score --split validation --predictions outputs/v7/validation.json --workers 2 --output outputs/v7/validation-score.json
```

v6 使用 `submission/submission_v6.py`，结果在 `outputs/v6/`。表中提前重建与全量复查实验的配置分别位于 `outputs/v7/generate/config.json` 和 `outputs/v7/all/config.json`，通过 predictor 的 `--checkpoint` 选用。各次运行均共享官方每题八次工具预算。
