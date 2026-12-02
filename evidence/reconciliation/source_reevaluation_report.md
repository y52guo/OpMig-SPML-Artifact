# gpu_finite_element / SPH-CUDA：冻结产物 Harness 修复与重评

日期：2026-11-02。权威证据目录：`[RESEARCH_HOME]/boundx-paper-results/harness_revalidation_20261102_v1`。

复用六份已有最终转换 ZIP，SHA256 与原 result.json 一致；所有冻结文件逐项前后哈希一致。模型调用 **0**，新增 Agent 修复轮次 **0**。未修改生产服务、共享 SDK、迁移源码、旧 Run 或论文统计。

| 项目 | 方法 | Build | GPU Smoke |
|---|---|---|---|
| gpu_finite_element | A HIPIFY | FAIL | NOT_RUN |
| gpu_finite_element | B Direct | FAIL | NOT_RUN |
| gpu_finite_element | C Agent | FAIL | NOT_RUN |
| SPH-CUDA | A HIPIFY | PASS | PASS |
| SPH-CUDA | B Direct | PASS | PASS |
| SPH-CUDA | C Agent | PASS | PASS |

## 最小修复与验证依据

**SPH-CUDA**：在 `libraylib.a` 前增加 `-x none`，保留 kernels/main/renderer 三个翻译单元及强制目标 `SPH_CUDA`。随后发现冻结依赖中的 libX11 需要 GLIBC_2.38，而 VM24 是 GLIBC_2.35；这三次中间链接失败单独保留，不当作迁移失败。最终统一优先链接主机现有 `libGL.so.1`、`libX11.so.6`；原 raylib 静态库字节不变，没有安装或更新系统库。

三臂均执行原 `--boundx-smoke`：15000 粒子、10 步、seed 1729；退出码 0，包含 `BOUNDX_SPH_HEADLESS_DONE`，输出 15000 行 × 7 列，所有值有限。执行的是冻结 GPU 计算序列，不是 GUI 启动或 CPU 替代。原 manifest 的 atol=1e-4、rtol=1e-3 保留；本次没有执行新的 CUDA/HIP 数值对照，Smoke Pass 不代表数值等价。

**gpu_finite_element**：先验证了按 SDK 依赖拆分 C/HIP 的混合方案；它触发原 C 代码在 C++ 下的 goto/初始化约束，未选作最终方案。进一步确认这些 .c 文件是调用 HIP/BLAS/SPARSE C API 的主机代码，没有设备 kernel；因此最终保留其 C 语义及全部源文件、`gpu` 强制目标和 main.c 的 Harness 包含方式。

最终命令增加 `-D__HIP_PLATFORM_AMD__=1` 和项目级 SDK include 路径。DTK 官方 hipBLAS 头在 C 模式下有 8 处不受 C++ guard 保护的默认参数；仅在 Harness 副本中删除这 8 处默认值（4 个 trmm 声明），没有重写类型、枚举、ABI、函数体或共享 SDK。受影响的 4 个函数在这三份候选中均未使用。原 SDK 的 C 包含探针失败、HIP/C++ 探针通过；副本 C 包含探针通过。实际 diff 和来源哈希已保存。

## 剩余失败归因

- **A / B：确认的迁移代码问题。** 原 `solver.c` 包含项目自己的 `cuda.h`；冻结 A/B 将其替换为 HIP runtime 头，丢失 `cuda_init`、`cuda_destroy`、`gpu_conj_gradient` 声明。原项目头仍在包内。当前首批致命诊断就是这些未声明调用。
- **C：确认的迁移代码问题。** 冻结 `solver.c` 包含不存在的 `hip.h`，产生 fatal error；没有替它创建别名头或强制补 include。
- 三臂均保留真实 BUILD_FAIL。因强制目标未构建，原定有限 GPU CG Smoke 没有执行，状态为 NOT_RUN，而不是运行失败。其原判据仍为 2×2 矩阵解析解/残差阈值 1e-8。不能据此断言修正这些代码错误后必然没有其他问题。

## 对论文 39 项统计的影响

旧论文、结果和台账均未覆盖。若在一个明确版本化的新统计表中采用这六组结果，仅 SPH-CUDA 从三臂失败变为三臂 Build/Smoke 通过：

| 方法 | 原 Build / Smoke | 采用本次重评后 Build / Smoke | 分母 |
|---|---|---|---|
| A | 11 / 10 | 12 / 11 | 39 |
| B | 14 / 14 | 15 / 15 | 39 |
| C | 34 / 30 | 35 / 31 | 39 |

gpu_finite_element 仍保留为迁移 Build 失败案例，无须为提高通过率排除。上述数字是冻结产物重评后的版本化汇总，不是重新生成的端到端实验；其余历史可比性限制仍沿用上一轮审计结论。

## 文件导航

- [具体修复 diff](harness_fixes.diff)
- [六组执行命令、Run ID 和完整日志路径](commands_and_logs.md)
- [机器可读结果](validation_results.json)
- `SPH-CUDA-v2/{A,B,C}/`：完整构建、GPU 运行、输出 CSV、原失败及哈希证据。
- `gpu_finite_element-v2/{A,B,C}/`：完整构建失败诊断、原失败及哈希证据。
- `SPH-CUDA/`、`gpu_finite_element/`：中间 Harness/环境探查失败，不覆盖最终六组。
- `sdk_c_compat_assets_normalized/`：官方头来源哈希、8 处声明 diff、成功 C 编译探针。
