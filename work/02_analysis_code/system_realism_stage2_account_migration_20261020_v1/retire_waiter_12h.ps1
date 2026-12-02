$ErrorActionPreference = 'Stop'
$taskRoot = 'D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu'
$taskOutput = Join-Path $taskRoot 'work/04_results_and_datasets/system_realism_stage2_account_migration_20261020_v1'
$taskProcess = Get-CimInstance Win32_Process -Filter 'ProcessId=23308'
if (-not $taskProcess -or $taskProcess.Name -ne 'python.exe' -or $taskProcess.CommandLine -notlike '*system_realism_stage2_account_migration_20261020_v1/deferred_foreground.py*') {
    throw 'Original local waiter identity changed; inspect before stopping anything.'
}
if (@(Get-ChildItem -LiteralPath $taskOutput -Filter 'submission_chunk_*.json').Count -gt 0) {
    throw 'Submission receipt exists; reconcile before replacing the waiter.'
}
if (@(Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq 23308 }).Count -gt 0) {
    throw 'Waiter has an active child; inspect it instead of interrupting.'
}
$taskAnchor = $taskProcess.CreationDate.ToUniversalTime()
$taskRecord = [ordered]@{
    action = 'REPLACE_ONLY_OWN_LOCAL_12H_WAITER'
    pid = 23308
    command_line = $taskProcess.CommandLine
    original_started_utc = $taskAnchor.ToString('o')
    deadline_utc = $taskAnchor.AddHours(1).ToString('o')
    max_wait_seconds = 3600
    no_remote_cancellation = $true
    no_automatic_restart_at_deadline = $true
    recorded_at_utc = (Get-Date).ToUniversalTime().ToString('o')
}
$taskPath = Join-Path $taskOutput 'waiter_1h_replacement_20261020.json'
if (Test-Path -LiteralPath $taskPath) { throw 'Replacement record exists; inspect instead of repeating.' }
$taskRecord | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $taskPath -Encoding utf8NoBOM
Stop-Process -Id 23308
if (Get-Process -Id 23308 -ErrorAction SilentlyContinue) { throw 'Local waiter still exists.' }
Get-Content -LiteralPath $taskPath -Raw
