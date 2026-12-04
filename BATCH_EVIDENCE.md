# Toolchain evidence by experimental batch

The authors report that all 39 repositories and all three methods used the shared Hygon Z100L (gfx906) HIP compilation environment with `hipcc`. The [repository table](Table_S1_Repository_Toolchains.xlsx) lists that environment for every case. A job-specific version requires a record tied to the selected build. Seventeen of the 117 results have that level of detail, and those jobs identify two DCU Toolkit releases. The counts below measure compiler-version evidence coverage across the shared environment.

| Selected evidence | Rows | What the records establish |
|---|---:|---|
| Previously archived OpMig validation jobs | 17 | Seven selected jobs identify DTK 22.10.1, HIP 5.2.23066 and Clang 14.0.0. Ten identify DTK 25.04.3, dcc 25.08.0-0 and Clang 17.0.0. Blank component fields denote unavailable banners. |
| November 2 frozen-harness batch | 6 | A named SDK probe on the Hygon worker returned dcc 24.10.0-0 and Clang 15.0.0. The worker process was observed before and after the batch. Its executable search path and package release were not captured. The batch comprises all three methods for SPH-CUDA and gpu_finite_element. |
| Other selected historical results | 94 | The controller configuration, run IDs, actual compilation commands and execution times identify a shared compilation service route. No archived deployment fingerprint binds that route to a compiler version across these batches. |

[Batch and method mapping](toolchain_by_batch.csv) lists the selected job, scope of each observation, compiler components and supporting records. [Toolchain manifest](toolchain_manifest.csv) distinguishes the original and paper-selected results. [Route map](evidence/continuation/toolchain_batch_route_map.csv) covers the 100 original remote-service records, including the six subsequently reevaluated cases. Of those 100, 76 fall inside the observed service process lifetime and 24 predate it.

The supplementary HIP snapshot independently records dcc 24.10.0-0 and Clang 15.0.0. The native CUDA reference used NVCC 12.5.82 on GeForce RTX 4090 GPUs. The December audit checked the archived hashes of the six selected November 2 candidates. There were no new compiler or GPU outcomes in this audit. The October original results, November harness outcomes and December file checks are distinct.
