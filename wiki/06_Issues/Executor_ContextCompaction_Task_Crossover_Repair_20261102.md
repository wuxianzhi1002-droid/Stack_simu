---
type: issue
status: reviewed
created: 2026-11-02
updated: 2026-11-02
sources:
  - work/06_environment/codex_dual_agent/task_identity.py
  - work/06_environment/codex_dual_agent/orchestrator.py
  - work/06_environment/codex_dual_agent/native_handoff.py
  - work/06_environment/codex_dual_agent/runtime/bindings/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/continuation.json
tags: [task-routing, context-compaction, echelle]
---

# Executor context-compaction task crossover repair — 2026-11-02

## Conclusion

The 2026-11-02 audit had already established that the Echelle request went to the correct old Executor thread and v43 actually ran. After a `contextCompaction` event, that turn answered an earlier P1 question instead. This repair does not revisit or alter that routing finding. The observed failure is task-content crossover within a correctly addressed conversation after context compaction; the exact internal model mechanism is not independently observable from the supported APIs.

A new persistent Executor thread was created for `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` through the official `create_thread` interface, not by forking Research or the old Executor. Original Research ID `01a169a0-33d7-76f2-92bc-8b0b8b22c591` and old Executor ID `01a169a0-5a23-78b1-8f42-4a0560789ec4` remain unchanged. Fresh Executor ID: `01a19a64-0bd6-7472-a729-713d98ce8b5d`. Its first setup turn supplied only this task's STATE, HANDOFF, ANCHOR, task book, v43 reproduction note, and exact continuation/checkpoint/result JSON paths; no inherited chat history or scientific execution was requested. The task binding also allowlists the exact v43 audit script and the v41 model/config/replay script as task-required code/input references for a future explicit continuation; it does not tell the Executor to rerun them. Setup turn `01a19a64-1224-7952-999b-5c4b690ce745` completed and acknowledged the identity/checkpoint.

## Actual v43 checkpoint (read-only)

The saved continuation identifies phase P2 and next action as full-core native Huygens plus 9 µm pixel-area integration. v43 result JSON records completion at `2026-11-02T03:31:38.232211+00:00`, `errors=[]`, native application closed, 15 audit rows, 15 dispersion rows, and 200/400/600 nm outputs. The qualification is explicitly not passed: losses remain in every audit row and the 400 nm detector boundary is significant. Script OS exit code was not saved (`unknown_not_persisted`); no matching v43/OpticStudio process was present at the read-only local inspection. Therefore: calculation outputs exist and the script reports completion, but OS exit status is unknown and scientific qualification did not pass. No calculation was rerun in this repair.

## Minimal changes

- Added strict shared validators for full project task IDs (including legacy `TASK_####`/`_R1`/`_R2` and uppercase underscore-delimited project IDs), UUID request IDs, thread IDs and repository-relative report paths.
- Added per-task binding records, exact task/request/thread/report-path envelopes at dispatch, receive, cached-result and final-acceptance boundaries; frozen SHA256 checks cover the task packet as well as the STATE file. Rejected reports are kept as `invalid_output` evidence and are not used as valid results.
- The native handoff and local coordinator share `runtime/state.json` operation entries and per-task binding/outbox records; a pending native dispatch blocks a second coordinator transport attempt. Native collection locates by exact request ID and exact delegated turn marker, not simply “latest”.
- Added supported App Server `item/started` / `item/completed` `contextCompaction` event checks scoped to the actual thread. Also recheck task binding/state hash at execution and persisted readback boundaries, so correctness does not depend on a live event arriving.
- Created offline regression coverage for old P1 content coexisting with a new Echelle task; the simulated stale answer is preserved and rejected.

## Transport boundary

The local coordinator cannot intercept or force every direct send made by the Codex desktop application. The supported unified path is: save exact intent with `native_handoff.py prepare-task`, send that emitted prompt via the official native `send_message_to_thread` tool to the bound fresh Executor, then run `collect` with the saved request ID. Direct app sends outside the path are not represented in the outbox and must not be claimed as coordinated. App Server documents `contextCompaction` as a persisted ThreadItem and item lifecycle notifications; live event listening is implemented for coordinator-owned turns, while native collection validates the persisted turn after completion.

## Verification and limits

`python work/06_environment/codex_dual_agent/task_identity_acceptance.py`: 39/39 offline tests passed (31 coordinator safety tests + 8 identity tests), including an end-to-end mocked Echelle route to the bound thread followed by stale old-P1 report rejection. This is L1/static/mock evidence, not a live dispatch test, scientific calculation, or proof that a model cannot produce semantically irrelevant content while echoing the correct IDs. Independent Research review and exact task checkpoint checks remain required.

Official event reference: [Codex App Server documentation](https://learn.chatgpt.com/docs/app-server).


## Research handoff receipt

The repair handoff was sent using the official `send_message_to_thread` tool to the unchanged Research thread `01a169a0-33d7-76f2-92bc-8b0b8b22c591`. The tool returned that exact thread ID. A subsequent `read_thread` showed new Research turn `01a19a6c-4fdb-7531-9a80-ccb965660abc` in progress and containing the `send_message_to_thread` output. The handoff content is recorded in the task binding. This confirms delivery to the Research thread, not that Research has finished reading or reviewing it. No Echelle science request was dispatched.

Research subsequently acknowledged the correction in completed turn `01a19a6e-661c-7323-afbd-b36c465c45c8`: final count 39/39; 37/37 was intermediate; packet hash pass/fail checks added; no science dispatch.
