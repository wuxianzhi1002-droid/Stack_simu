# C1a native execution count correction

Correction to the prior handoff arithmetic; no simulation was rerun.

- Before v3 resume, `C1a_case_index_v1.json` held 208 rows: 185 `new_native` and 23 `reuse_native`. The 185 batch-v1 new rows already include two blue smoke targets that were inadvertently traced again by batch v1.
- The smoke checkpoint has four successful native targets. Two blue targets overlap the 185 batch-v1 rows; two red smoke targets were not in that index.
- Five frozen reuse targets were missing from the old index and were restored from verified native/mapped hashes.
- Thus the genuinely missing new-native work was `255 - 208 - 2 red smoke registrations - 5 restored reuse = 40` target traces.
- v3 traversed 42 absent index rows: 2 red smoke registrations (no new trace) followed by 40 new-native traces.

Totals: 185 batch-v1 new target executions + 40 v3 resumed new target executions + 4 smoke executions = **229 actual native trace executions**. Two blue smoke targets were run twice, so there are **227 unique new-native target outputs**, plus **28 reused targets**, for 255 unique frozen targets. The `C1a_case_index_v3.json` preserves the two blue runs as separate trace-history entries with their distinct timings and matching B2/B3 SHA-256 hashes.

The earlier statement “42 continuation traces” was wrong: 42 was the number of absent index rows visited by v3, including two smoke registrations. The actual v3 additional traces were 40. No raw optical data changed during this correction.
