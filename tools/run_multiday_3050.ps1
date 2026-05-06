param(
    [int]$Chunks = 288,
    [int]$RestartsPerChunk = 1000,
    [int]$ActiveWalks = 0,
    [int]$StepsPerRestart = 1000,
    [int]$NeighborsPerStep = 1,
    [int]$GpuScoreBatch = 0,
    [int]$GpuTargetBatch = 0,
    [int]$GpuPrefilterFactor = 0,
    [int]$KeepPerChunk = 250,
    [int]$ScrambleLength = 65,
    [UInt64]$Seed = 20260510,
    [int]$ProgressEvery = 10000,
    [string]$EdgePdb = "data\edge_full_3050.pdb",
    [string[]]$CenterBridgePdb = @(),
    [string]$Diversity = "none",
    [string]$Mode = "hill-climb",
    [string]$RunName = "",
    [int]$StartChunk = 0,
    [switch]$ResumeLatest,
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
if ($NeighborsPerStep -lt 1) { throw "-NeighborsPerStep must be positive" }
if ($GpuScoreBatch -lt 0) { throw "-GpuScoreBatch must be nonnegative" }
if ($GpuTargetBatch -lt 0) { throw "-GpuTargetBatch must be nonnegative" }
if ($GpuPrefilterFactor -lt 0) { throw "-GpuPrefilterFactor must be nonnegative" }

New-Item -ItemType Directory -Force data\logs, data\candidates, data\proofs, tests\cases | Out-Null

if ($ResumeLatest -and [string]::IsNullOrWhiteSpace($RunName)) {
    $LatestMaster = Get-ChildItem data\logs -Filter "multiday_3050_hillclimb_*.log" |
        Where-Object { $_.BaseName -match '^multiday_3050_hillclimb_\d{8}_\d{6}$' } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $LatestMaster) {
        throw "No previous multiday master log found to resume."
    }
    $RunName = $LatestMaster.BaseName
}

if ([string]::IsNullOrWhiteSpace($RunName)) {
    $Started = Get-Date -Format yyyyMMdd_HHmmss
    $ModeSlug = $Mode -replace '[^A-Za-z0-9]+', '_'
    $RunName = "multiday_3050_${ModeSlug}_$Started"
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

function Invoke-Logged {
    param(
        [string]$LogPath,
        [scriptblock]$Command
    )
    & $Command | ForEach-Object {
        Write-Host $_
        $_ | Out-File -FilePath $LogPath -Encoding utf8 -Append
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE"
    }
}

function Get-CompletedChunkCount {
    param([string]$Name)
    $Pattern = "{0}_chunk_*.jsonl" -f $Name
    $Completed = 0
    foreach ($Candidate in Get-ChildItem data\candidates -Filter $Pattern -ErrorAction SilentlyContinue) {
        if ($Candidate.BaseName -match '_chunk_(\d{4})$') {
            $Chunk = [int]$Matches[1]
            $CasePath = "tests\cases\{0}_chunk_{1:D4}.txt" -f $Name, $Chunk
            $ProofPath = "data\proofs\{0}_chunk_{1:D4}.jsonl" -f $Name, $Chunk
            if ((Test-Path $CasePath) -and (Test-Path $ProofPath)) {
                $Completed = [Math]::Max($Completed, $Chunk)
            }
        }
    }
    return $Completed
}

if ($StartChunk -le 0) {
    $StartChunk = (Get-CompletedChunkCount $RunName) + 1
}
if ($StartChunk -lt 1) {
    throw "-StartChunk must be at least 1"
}
if ($StartChunk -gt $Chunks) {
    throw "Start chunk $StartChunk is greater than total chunks $Chunks"
}

Write-RunLog "multiday_run name=$RunName started_or_resumed=$(Get-Date -Format o)"
Write-RunLog "multiday_run chunks=$Chunks mode=$Mode restarts_per_chunk=$RestartsPerChunk active_walks=$ActiveWalks steps_per_restart=$StepsPerRestart neighbors_per_step=$NeighborsPerStep beam_neighbors_per_step=$BeamNeighborsPerStep gpu_target_batch=$GpuTargetBatch gpu_prefilter_factor=$GpuPrefilterFactor gpu_score_batch=$GpuScoreBatch gpu_progress=$($GpuProgress.IsPresent) evaluations_per_chunk=$TotalPerChunk total_planned=$TotalPlanned keep=$KeepPerChunk seed=$Seed"
Write-RunLog "multiday_run edge_pdb=$EdgePdb center_bridge_pdbs=$($CenterBridgePdbs -join ',') diversity=$Diversity"
Write-RunLog "multiday_run resume_start_chunk=$StartChunk"
Write-RunLog "multiday_run cancel_note=Press Ctrl+C any time. Completed chunk artifacts remain usable."

Invoke-Logged $MasterLog { & $Manifest --root . --verify --out data\handoff_manifest.txt }

for ($Chunk = $StartChunk; $Chunk -le $Chunks; $Chunk++) {
    $ChunkSeed = $Seed + [UInt64]$Chunk - 1
    $ChunkName = "{0}_chunk_{1:D4}" -f $RunName, $Chunk
    $ChunkLog = "data\logs\$ChunkName.log"
    $CandidatePath = "data\candidates\$ChunkName.jsonl"
    $CasePath = "tests\cases\$ChunkName.txt"
    $ProofPath = "data\proofs\$ChunkName.jsonl"

    Write-RunLog "chunk_start chunk=$Chunk name=$ChunkName seed=$ChunkSeed started=$(Get-Date -Format o)"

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
        "--progress-log", $ChunkLog,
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
    & $FindCandidates @FindArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Candidate search failed with exit code $LASTEXITCODE"
    }

    Get-Content $ChunkLog -Tail 20 | ForEach-Object { $_ | Out-File -FilePath $MasterLog -Encoding utf8 -Append }

    Invoke-Logged $MasterLog {
        & $ExtractCases `
            --input $CandidatePath `
            --out $CasePath `
            --kind lower
    }

    Invoke-Logged $MasterLog {
        $VerifyArgs = @(
            "--cases", $CasePath,
            "--edge-pdb", $EdgePdb,
            "--jsonl",
            "--proof-out", $ProofPath
        )
        foreach ($BridgePdb in $CenterBridgePdbs) {
            $VerifyArgs += @("--center-bridge-pdb", $BridgePdb)
        }
        & $VerifyCases @VerifyArgs
    }

    Invoke-Logged $MasterLog { & $Manifest --root . --verify --out data\handoff_manifest.txt }

    Write-RunLog "chunk_done chunk=$Chunk name=$ChunkName candidates=$CandidatePath cases=$CasePath proofs=$ProofPath log=$ChunkLog finished=$(Get-Date -Format o)"
}

Write-RunLog "multiday_run name=$RunName finished=$(Get-Date -Format o)"
