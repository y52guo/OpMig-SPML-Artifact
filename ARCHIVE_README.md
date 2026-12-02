> Historical audit retained from v1. See [v2 batch evidence](BATCH_EVIDENCE.md) and the [release guide](README.md) for the current archive.

# SPML_HK_0104 历史实验复核归档


## 最终补全索引

- `evidence/continuation/toolchain_batch_route_map.csv` 与 `unresolved_toolchains.csv` 将同一编译路由、历史进程存续窗口、6 份复核批次旁证和 17 份直接工具链证据分开。
- `evidence/continuation/repair_trace_39.csv` 提供首轮失败、原链路恢复、既有工件生命周期和最终 Harness 复核对应的完整名单。
- `evidence/continuation/SPH_CUDA_HARNESS_CHANGE.csv` 是 SPH-CUDA 三个方法的新旧结果桥接。
- `THIRD_PARTY_LICENSE_REVIEW.csv` 记录 39 个固定提交的根目录许可或通知文件证据，以及哪些只做了目录查验。未分发任何上游项目源码包或工具链。
- 原稿及内部绝对路径另存于内部交接包。公开候审包供人工审阅，尚未发布。

此包用于 OpMig Minor Revision Comment 3 和 Comment 5。范围为冻结的 39 个仓库、三个方法和已经存在的 11 月 2 日 Harness 复核。包内没有 Word 原稿、完整内部服务归档、模型生成内容、外部项目源码 ZIP 或新运行结果。

## 审阅入口

- `Supplementary_Table_S1.md` 按原档案号给出 GitHub、冻结 SHA、CUDA LOC、分层、Build/Smoke、修订轮与工具链。
- `repository_manifest_39.csv` 每仓库一行。见 `per_method_results_117.csv` 的原始与论文复核视图、原 Run/Task ID、原归档成员和脱敏日志位置。
- `toolchain_manifest.csv` 的 A/B 指工具链编号，`arm` 列的 A/B/C 分别指 HIPIFY、Direct LLM、OpMig。
- `commit_hash_verification.csv` 区分上游冻结提交、基础输入 ZIP 哈希、实际 overlay 输入和历史框架代码提交。
- `evidence/cases/` 含各仓库的输入清单、运行配置、环境、编译命令、历史状态、拟采用的 Harness 复核与原作业证据。相对路径可直接打开。
- `evidence/source_provenance_index.csv` 提供源文件和脱敏成员 SHA-256。原始磁盘绝对路径只保留在交接工作区外部的索引。
- `AUDIT_REPORT.md` 和 `MISSING_EVIDENCE.md` 给出计算口径、差异、未验证项。

## 校验

解压后运行 Python 3.11 或更新版本，无需联网或安装第三方库。

```text
python verify_results.py
```

若原 ZIP 位于上级目录，可同时检查 ZIP 内文件与 SHA256 账本。

```text
python verify_results.py --archive ../experiment_evidence.zip
```

验证器只读取归档并重算 Table 3、Table 4 和修订轮汇总。它不会编译或执行任何仓库。若需要按命令搭建原实验，先核对固定 commit、输入 SHA、编译及 Smoke 目标、方法 Case 配置和实测工具链。需适配的本机路径在脱敏副本中以 `[RESEARCH_HOME]` 等标记。

## 发布状态

本包是本地审核候选。配置和部分 JSON 以必要字段投影保存，文本日志经过脱敏，已分别记录原始和脱敏副本哈希。归档排除了内部身份凭据、访问令牌、服务连接配置、完整原始论文以及与 Comment 3 和 5 无关的素材。由论文负责人确认发布范围和第三方材料授权后再对外发送。

