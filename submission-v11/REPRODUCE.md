# v11 从头复现说明

本目录现包含 v11 提交模块、预测/评分运行框架和所需数据文件。请先复制或解压整个 `submission-v11` 文件夹到任意位置；不要只取其中的 Python 文件。预测及评分会读取 `mp3_sql/data`，其中包含任务集、公共数据库、测试评分引用及支持文件（约 42 MB）。

## Windows / PowerShell

在 `submission-v11` 文件夹中打开 PowerShell。安装 Python 3.11 或 3.12 后执行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m mp3_sql.check_data
```

如果没有 `py` 启动器，将第一条命令改为 `python -m venv .venv`。如果 PowerShell 阻止虚拟环境激活脚本，可在当前窗口执行 `Set-ExecutionPolicy -Scope Process Bypass` 后再激活。v11 只需要 `sqlglot`；不需要安装 `requirements-model.txt` 的模型训练依赖、下载模型、GPU 或 API key。

## 生成测试预测和完整评分

继续在该目录中运行：

```powershell
$env:PYTHONPATH = (Resolve-Path .).Path
python -X utf8 -m mp3_sql.predict --split test --method submission_v11.py --workers 2 --output test.json
python -X utf8 -m mp3_sql.score --split test --predictions test.json --workers 2 --output test-score.json
```

第一条运行 v11 agent 并生成 `test.json`；第二条独立回放工具轨迹，并依据随附测试引用和三套评分数据库生成完整的 `test-score.json`。v11 的 `create_agent` 不使用 checkpoint，所以没有额外配置文件。`--workers 2` 可改为 `1` 或 `4`。

## 可选：验证集复现

```powershell
python -X utf8 -m mp3_sql.predict --split validation --method submission_v11.py --workers 2 --output validation.json
python -X utf8 -m mp3_sql.score --split validation --predictions validation.json --workers 2 --output validation-score.json
```

## 随附内容

- `submission_v11.py` 及依赖的 `submission_v10.py`、`sql_repair_v5.py`、`sql_repair_v7.py`
- `mp3_sql/`：课程运行框架和完整公开复现数据，包括评测用数据库与引用文件
- `requirements.txt`：运行时依赖
- `test.json`、`test-score.json`、`validation-score.json`：已有输出
- `PACKAGE-README.md`：课程项目原说明副本

若要复现课程原始打包版本而不是本目录中的 v11 变体，应按项目根目录 README 的说明运行。数据及代码的许可和署名要求见 `mp3_sql/data/NOTICE.txt` 与 `PACKAGE-README.md`。
