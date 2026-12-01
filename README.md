# OpMig SPML_HK_0104 replication evidence

Download the [sanitized replication archive](https://github.com/y52guo/OpMig-SPML-Artifact/releases/tag/spml-hk-0104-evidence-v1) from the evidence release.
The archive contains frozen repository identifiers, method results, supporting logs and an offline verifier.

## Recalculate the reported tables

1. Download the ZIP and its SHA-256 sidecar from the release. Compare the ZIP hash against the sidecar.
2. Extract the ZIP and open a terminal in the extracted directory.
3. Run `python verify_results.py` with Python 3.11 or later. No dependencies or network connection are required.
4. Read Supplementary_Table_S1.md for the 39 exact upstream commits, per-method results and evidence links.

The verifier recalculates Table 3 and Table 4 from 117 method records. The archive distinguishes the original runs from the pre-existing harness reevaluation and documents unresolved historical toolchain information.

Repeating external builds requires access to the project source and the recorded test environment. See THIRD_PARTY_LICENSE_REVIEW.csv for upstream notices.
