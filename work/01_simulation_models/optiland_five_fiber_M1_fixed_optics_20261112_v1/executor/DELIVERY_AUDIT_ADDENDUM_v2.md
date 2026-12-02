# Delivery audit addendum v2

A read-only verification of `manifest_M1_v3.json` found one archive-only mismatch: `logs/finalize_delivery_manifest_v3.log` was empty when v3 hashes were collected, then the manifest-generation command wrote 233 bytes to it. The v3 manifest and its sidecar are preserved unchanged. No optical raw, computed result, or scientific table was changed.

`verify_manifest_v4.py` creates `manifest_M1_v4.json` after all executor files are final, checks all listed sizes and SHA-256 values, checks the sidecar, and confirms formal/virtual raw coverage for every order 44–131. Its successful console output is recorded in the parent execution transcript; the script is retained for independent rerun. The v4 manifest includes this note and the verifier itself.

This correction raises archive-integrity confidence only. It does not change the finite-sample geometric dimensions, CCD fractions, or the stated optical limitations.
