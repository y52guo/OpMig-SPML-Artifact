# OpMig (SPML_HK_0104) Replication Evidence

Replication evidence for *"An Operator-Aware Agent Framework for CUDA-to-HIP Repository Migration with Compiler-Feedback Repair"* (SPML_HK_0104).

- **Quick overview (39 repositories, exact commit SHAs, 117 per-method outcomes, toolchain provenance)**: see [Supplementary_Table_S1.md](Supplementary_Table_S1.md) directly in this repository.
- **Full sanitized replication archive**: download `OpMig-SPML-Artifact.zip` and `OpMig-SPML-Artifact.zip.sha256` from the [spml-hk-0104-evidence-v1 release](https://github.com/y52guo/OpMig-SPML-Artifact/releases/tag/spml-hk-0104-evidence-v1).

## Offline Verification of Paper Tables

1. Download `OpMig-SPML-Artifact.zip` and `OpMig-SPML-Artifact.zip.sha256` from the release and verify the ZIP checksum.
2. Extract the archive and open a terminal inside the extracted directory.
3. Run `python verify_results.py` (Python 3.11+, standard library only, no network required), or run `python verify_results.py --archive ../OpMig-SPML-Artifact.zip` to also verify every member against `SHA256SUMS.txt`.

The verifier recalculates Table 3, Table 4 (exact two-sided McNemar tests with Holm adjustment), repair-round counts, and toolchain coverage directly from the 117 frozen method-repository records.

The archive preserves both original October runs and the November 2 standardized-harness reevaluation (`SPH-CUDA` and `gpu_finite_element`), and documents all unresolved historical toolchain metadata without extrapolation. Upstream source code is not redistributed; see `THIRD_PARTY_LICENSE_REVIEW.csv` inside the archive for upstream license records.
