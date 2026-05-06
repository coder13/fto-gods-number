param(
    [int]$Chunks = 288,
    [int]$ParallelChunks = 2,
    [int]$RestartsPerChunk = 2500,
    [int]$ActiveWalks = 0,
    [int]$StepsPerRestart = 5000,
    [int]$NeighborsPerStep = 1,
    [int]$GpuScoreBatch = 0,
    [int]$GpuTargetBatch = 0,
    [int]$GpuPrefilterFactor = 0,
    [int]$KeepPerChunk = 500,
    [int]$ScrambleLength = 75,
    [UInt64]$Seed = 20260511,
    [int]$ProgressEvery = 100000,
    [string]$EdgePdb = "data\edge_full_3050.pdb",
    [string[]]$CenterBridgePdb = @(),
    [string]$Diversity = "edge-bridge",
    [string]$Mode = "hill-climb",
    [string]$RunName = "",
    [int]$StartChunk = 1,
    [switch]$ResumeExisting,
    [switch]$GpuProgress
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$FindCandidates = Join-Path $Root "build\fto_find_candidates.exe"
$ExtractCases = Join-Path $Root "build\fto_extract_cases.exe"
$VerifyCases = Join-Path $Root "build\fto_verify_cases.exe"
$Manifest = Join-Path $Root "build\fto_handoff_manifest.exe"

foreach ($Exe in @($FindCandidates, $ExtractCases, $VerifyCases, $Manifest)) {
    if (-not (Test-Path $Exe)) {
        throw "Missing executable: $Exe. Run .\build.ps1 first."
    }
}
if (-not (Test-Path $EdgePdb)) {
    throw "Missing edge PDB: $EdgePdb"
}

$CenterBridgePdbs = @($CenterBridgePdb) |
    ForEach-Object { "$_".Split(',', [System.StringSplitOptions]::RemoveEmptyEntries) } |
    ForEach-Object { $_.Trim() } |
    Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
foreach ($BridgePdb in $CenterBridgePdbs) {
    if (-not (Test-Path $BridgePdb)) {
        throw "Missing center bridge PDB: $BridgePdb"
    }
}

$ValidDiversity = @("none", "edge", "center", "bridge", "edge-center", "edge-bridge", "center-bridge")
if ($ValidDiversity -notcontains $Diversity) {
    throw "Invalid diversity mode '$Diversity'. Expected one of: $($ValidDiversity -join ', ')"
}
$ValidMode = @("hill-climb", "gpu-rank-walk", "gpu-rank-beam")
if ($ValidMode -notcontains $Mode) {
    throw "Invalid mode '$Mode'. Expected one of: $($ValidMode -join ', ')"
}
if ($Diversity -like "*bridge*" -and $CenterBridgePdbs.Count -eq 0) {
    throw "Bridge diversity requires -CenterBridgePdb"
}
if (($Mode -eq "gpu-rank-walk" -or $Mode -eq "gpu-rank-beam") -and $GpuScoreBatch -le 0) {
    throw "-Mode gpu-rank-walk/gpu-rank-beam requires -GpuScoreBatch"
}
if ($ActiveWalks -le 0) { $ActiveWalks = $RestartsPerChunk }
if ($Chunks -lt 1) { throw "-Chunks must be positive" }
if ($ParallelChunks -lt 1) { throw "-ParallelChunks must be positive" }
if ($NeighborsPerStep -lt 1) { throw "-NeighborsPerStep must be positive" }
if ($GpuScoreBatch -lt 0) { throw "-GpuScoreBatch must be nonnegative" }
if ($GpuTargetBatch -lt 0) { throw "-GpuTargetBatch must be nonnegative" }
if ($GpuPrefilterFactor -lt 0) { throw "-GpuPrefilterFactor must be nonnegative" }
if ($StartChunk -lt 1) { throw "-StartChunk must be at least 1" }
if ($StartChunk -gt $Chunks) { throw "-StartChunk cannot be greater than -Chunks" }

New-Item -ItemType Directory -Force data\logs, data\candidates, data\proofs, tests\cases | Out-Null

if ([string]::IsNullOrWhiteSpace($RunName)) {
    $Started = Get-Date -Format yyyyMMdd_HHmmss
    $ModeSlug = $Mode -replace '[^A-Za-z0-9]+', '_'
    $RunName = "parallel_3050_${ModeSlug}_$Started"
}

$MasterLog = "data\logs\$RunName.log"
$TotalPerChunk = if ($Mode -eq "gpu-rank-beam") {
    $BeamNeighborsPerStep = if ($GpuTargetBatch -gt 0) {
        [Math]::Max($NeighborsPerStep, [int][Math]::Ceiling($GpuTargetBatch / [double]$ActiveWalks))
    } else {
        $NeighborsPerStep
    }
    $ActiveWalks + ($StepsPerRestart * $ActiveWalks * $BeamNeighborsPerStep)
} else {
    $BeamNeighborsPerStep = $NeighborsPerStep
    $RestartsPerChunk * (1 + ($StepsPerRestart * $NeighborsPerStep))
}
$TotalPlanned = $Chunks * $TotalPerChunk

function Write-RunLog {
    param([string]$Line)
    Write-Host $Line
    $Line | Out-File -FilePath $MasterLog -Encoding utf8 -Append
}

function Test-ChunkComplete {
    param(
        [string]$Name,
        [int]$Chunk
    )
    $CandidatePath = "data\candidates\{0}_chunk_{1:D4}.jsonl" -f $Name, $Chunk
    $CasePath = "tests\cases\{0}_chunk_{1:D4}.txt" -f $Name, $Chunk
    $ProofPath = "data\proofs\{0}_chunk_{1:D4}.jsonl" -f $Name, $Chunk
    return (Test-Path $CandidatePath) -and (Test-Path $CasePath) -and (Test-Path $ProofPath)
}

function Receive-FinishedJob {
    param([System.Management.Automation.Job]$Job)
    $Output = Receive-Job -Job $Job
    foreach ($Line in $Output) {
        if ($null -ne $Line) {
            "$Line" | Out-File -FilePath $MasterLog -Encoding utf8 -Append
        }
    }
    if ($Job.State -ne "Completed") {
        throw "Parallel chunk job failed: $($Job.Name) state=$($Job.State)"
    }
    Remove-Job -Job $Job
}

Write-RunLog "parallel_run name=$RunName started=$(Get-Date -Format o)"
Write-RunLog "parallel_run chunks=$Chunks parallel_chunks=$ParallelChunks mode=$Mode restarts_per_chunk=$RestartsPerChunk active_walks=$ActiveWalks steps_per_restart=$StepsPerRestart neighbors_per_step=$NeighborsPerStep beam_neighbors_per_step=$BeamNeighborsPerStep gpu_target_batch=$GpuTargetBatch gpu_prefilter_factor=$GpuPrefilterFactor gpu_score_batch=$GpuScoreBatch gpu_progress=$($GpuProgress.IsPresent) evaluations_per_chunk=$TotalPerChunk total_planned=$TotalPlanned keep=$KeepPerChunk seed=$Seed"
Write-RunLog "parallel_run edge_pdb=$EdgePdb center_bridge_pdbs=$($CenterBridgePdbs -join ',') diversity=$Diversity"
Write-RunLog "parallel_run cancel_note=Press Ctrl+C any time. Completed chunk artifacts remain usable. Resume with -RunName $RunName -ResumeExisting."

& $Manifest --root . --verify --out data\handoff_manifest.txt | Out-File -FilePath $MasterLog -Encoding utf8 -Append
if ($LASTEXITCODE -ne 0) {
    throw "Initial manifest verification failed with exit code $LASTEXITCODE"
}

$Running = @()
for ($Chunk = $StartChunk; $Chunk -le $Chunks; $Chunk++) {
    if ($ResumeExisting -and (Test-ChunkComplete $RunName $Chunk)) {
        Write-RunLog ("chunk_skip chunk={0} reason=already_complete" -f $Chunk)
        continue
    }

    while ($Running.Count -ge $ParallelChunks) {
        $Finished = Wait-Job -Job $Running -Any
        Receive-FinishedJob $Finished
        $Running = @($Running | Where-Object { $_.Id -ne $Finished.Id })
    }

    $ChunkSeed = $Seed + [UInt64]$Chunk - 1
    $ChunkName = "{0}_chunk_{1:D4}" -f $RunName, $Chunk
    $ChunkLog = "data\logs\$ChunkName.log"
    $ChunkProgressLog = "data\logs\$ChunkName.progress.log"
    $CandidatePath = "data\candidates\$ChunkName.jsonl"
    $CasePath = "tests\cases\$ChunkName.txt"
    $ProofPath = "data\proofs\$ChunkName.jsonl"

    Write-RunLog "chunk_launch chunk=$Chunk name=$ChunkName seed=$ChunkSeed started=$(Get-Date -Format o)"

    $Job = Start-Job -Name $ChunkName -ArgumentList @(
        $Root,
        $FindCandidates,
        $ExtractCases,
        $VerifyCases,
        $Chunk,
        $ChunkName,
        $ChunkSeed,
        $RestartsPerChunk,
        $ActiveWalks,
        $StepsPerRestart,
        $NeighborsPerStep,
        $GpuScoreBatch,
        $GpuTargetBatch,
        $GpuPrefilterFactor,
        $TotalPerChunk,
        $ScrambleLength,
        $KeepPerChunk,
        $ProgressEvery,
        $EdgePdb,
        [string[]]$CenterBridgePdbs,
        $Diversity,
        $Mode,
        [bool]$GpuProgress,
        $ChunkLog,
        $ChunkProgressLog,
        $CandidatePath,
        $CasePath,
        $ProofPath
    ) -ScriptBlock {
        param(
            [string]$Root,
            [string]$FindCandidates,
            [string]$ExtractCases,
            [string]$VerifyCases,
            [int]$Chunk,
            [string]$ChunkName,
            [UInt64]$ChunkSeed,
            [int]$RestartsPerChunk,
            [int]$ActiveWalks,
            [int]$StepsPerRestart,
            [int]$NeighborsPerStep,
            [int]$GpuScoreBatch,
            [int]$GpuTargetBatch,
            [int]$GpuPrefilterFactor,
            [int]$TotalPerChunk,
            [int]$ScrambleLength,
            [int]$KeepPerChunk,
            [int]$ProgressEvery,
            [string]$EdgePdb,
            [string[]]$CenterBridgePdbs,
            [string]$Diversity,
            [string]$Mode,
            [bool]$GpuProgress,
            [string]$ChunkLog,
            [string]$ChunkProgressLog,
            [string]$CandidatePath,
            [string]$CasePath,
            [string]$ProofPath
        )
        Set-StrictMode -Version Latest
        $ErrorActionPreference = "Stop"
        Set-Location $Root

        "chunk_start chunk=$Chunk name=$ChunkName seed=$ChunkSeed started=$(Get-Date -Format o)" |
            Tee-Object -FilePath $ChunkLog

        $FindArgs = @(
            "--mode", $Mode,
            "--restarts", $RestartsPerChunk,
            "--active-walks", $ActiveWalks,
            "--steps", $StepsPerRestart,
            "--neighbors-per-step", $NeighborsPerStep,
            "--gpu-target-batch", $GpuTargetBatch,
            "--gpu-prefilter-factor", $GpuPrefilterFactor,
            "--samples", $TotalPerChunk,
            "--scramble-length", $ScrambleLength,
            "--keep", $KeepPerChunk,
            "--seed", $ChunkSeed,
            "--edge-pdb", $EdgePdb,
            "--diversity", $Diversity,
            "--jsonl",
            "--progress-every", $ProgressEvery,
            "--progress-log", $ChunkProgressLog,
            "--candidates-out", $CandidatePath
        )
        if ($GpuScoreBatch -gt 0) {
            $FindArgs += @("--gpu-score-batch", $GpuScoreBatch)
        }
        if ($GpuProgress) {
            $FindArgs += @("--gpu-progress")
        }
        foreach ($BridgePdb in $CenterBridgePdbs) {
            $FindArgs += @("--center-bridge-pdb", $BridgePdb)
        }
        & $FindCandidates @FindArgs 2>&1 | Tee-Object -FilePath $ChunkLog -Append
        if ($LASTEXITCODE -ne 0) {
            throw "Candidate search failed with exit code $LASTEXITCODE"
        }

        & $ExtractCases --input $CandidatePath --out $CasePath --kind lower 2>&1 |
            Tee-Object -FilePath $ChunkLog -Append
        if ($LASTEXITCODE -ne 0) {
            throw "Case extraction failed with exit code $LASTEXITCODE"
        }

        $VerifyArgs = @(
            "--cases", $CasePath,
            "--edge-pdb", $EdgePdb,
            "--jsonl",
            "--proof-out", $ProofPath
        )
        foreach ($BridgePdb in $CenterBridgePdbs) {
            $VerifyArgs += @("--center-bridge-pdb", $BridgePdb)
        }
        & $VerifyCases @VerifyArgs 2>&1 | Tee-Object -FilePath $ChunkLog -Append
        if ($LASTEXITCODE -ne 0) {
            throw "Case verification failed with exit code $LASTEXITCODE"
        }

        "chunk_done chunk=$Chunk name=$ChunkName candidates=$CandidatePath cases=$CasePath proofs=$ProofPath log=$ChunkLog finished=$(Get-Date -Format o)" |
            Tee-Object -FilePath $ChunkLog -Append
    }

    $Running += $Job
}

while ($Running.Count -gt 0) {
    $Finished = Wait-Job -Job $Running -Any
    Receive-FinishedJob $Finished
    $Running = @($Running | Where-Object { $_.Id -ne $Finished.Id })
}

& $Manifest --root . --verify --out data\handoff_manifest.txt | Out-File -FilePath $MasterLog -Encoding utf8 -Append
if ($LASTEXITCODE -ne 0) {
    throw "Final manifest verification failed with exit code $LASTEXITCODE"
}

Write-RunLog "parallel_run name=$RunName finished=$(Get-Date -Format o)"
