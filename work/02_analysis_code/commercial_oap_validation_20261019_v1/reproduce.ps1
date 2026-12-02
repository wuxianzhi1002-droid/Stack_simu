param([Parameter(Mandatory=$true)][string]$OutputRoot)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$pythonExe = Join-Path $projectRoot 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe'
$targetRoot = [IO.Path]::GetFullPath($OutputRoot, $projectRoot)
if (Test-Path -LiteralPath $targetRoot) { throw 'Choose a new output directory; existing evidence is never overwritten.' }
New-Item -ItemType Directory -Path $targetRoot | Out-Null
$steps = @(
    @{Script='collimator_freeform_v3.py'; Arguments=@('--output', (Join-Path $targetRoot 'geometry'))},
    @{Script='pop_lossless_control_v2.py'; Arguments=@('--output', (Join-Path $targetRoot 'lossless_512'))},
    @{Script='matching_and_aperture.py'; Arguments=@('--output', (Join-Path $targetRoot 'matching'))}
)
foreach ($step in $steps) {
    $entry = Join-Path $PSScriptRoot $step.Script
    $runArgs = $step.Arguments
    Push-Location $projectRoot
    try {
        & $pythonExe $entry @runArgs 1> (Join-Path $targetRoot ($step.Script + '.stdout.log')) 2> (Join-Path $targetRoot ($step.Script + '.stderr.log'))
        if ($LASTEXITCODE -ne 0) { throw ('Failed: ' + $step.Script + '; evidence retained.') }
    } finally { Pop-Location }
}
Write-Output ('Replay controls complete; run finalize_audit.py with --replay ' + $targetRoot)
