param(
    [int]$Restarts = 1500,
    [int]$ActiveWalks = 0,
    [int]$Steps = 250,
    [int]$NeighborsPerStep = 1,
    [int]$GpuScoreBatch = 0,
    [int]$GpuTargetBatch = 0,
    [int]$GpuPrefilterFactor = 0,
    [int]$Keep = 100,
    [int]$ScrambleLength = 55,
    [UInt64]$Seed = 20260509,
    [int]$ProgressEvery = 1000,
    [string]$EdgePdb = "data\edge_full_3050.pdb",
    [string[]]$CenterBridgePdb = @(),
    [string]$Diversity = "none",
    [string]$Mode = "hill-climb",
    [switch]$GpuProgress,
    [string]$NtfyTopic = "",
    [string]$NtfyServer = "https://ntfy.sh",
    [int[]]$NtfyThreshold = @(14, 15)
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
if ($ActiveWalks -le 0) { $ActiveWalks = $Restarts }
if ($NeighborsPerStep -lt 1) { throw "-NeighborsPerStep must be positive" }
if ($GpuScoreBatch -lt 0) { throw "-GpuScoreBatch must be nonnegative" }
if ($GpuTargetBatch -lt 0) { throw "-GpuTargetBatch must be nonnegative" }
if ($GpuPrefilterFactor -lt 0) { throw "-GpuPrefilterFactor must be nonnegative" }
$NtfyThresholds = @($NtfyThreshold | Sort-Object -Unique)
foreach ($Threshold in $NtfyThresholds) {
    if ($Threshold -lt 0) { throw "-NtfyThreshold values must be nonnegative" }
}

New-Item -ItemType Directory -Force data\logs, data\candidates, data\proofs, tests\cases | Out-Null

$Stamp = Get-Date -Format yyyyMMdd_HHmmss
$TotalEvaluations = if ($Mode -eq "gpu-rank-beam") {
    $BeamNeighborsPerStep = if ($GpuTargetBatch -gt 0) {
        [Math]::Max($NeighborsPerStep, [int][Math]::Ceiling($GpuTargetBatch / [double]$ActiveWalks))
    } else {
        $NeighborsPerStep
    }
    $ActiveWalks + ($Steps * $ActiveWalks * $BeamNeighborsPerStep)
} else {
    $BeamNeighborsPerStep = $NeighborsPerStep
    $Restarts * (1 + ($Steps * $NeighborsPerStep))
}
$ModeSlug = $Mode -replace '[^A-Za-z0-9]+', '_'
$RunName = "overnight_3050_${ModeSlug}_$Stamp"
$LogPath = "data\logs\$RunName.log"
$CandidatePath = "data\candidates\$RunName.jsonl"
$CasePath = "tests\cases\$RunName.txt"
$ProofPath = "data\proofs\$RunName.jsonl"
$NtfyStatePath = "data\logs\${RunName}.ntfy_proof_state.json"

function Get-NtfyAlertUri {
    if ($NtfyTopic -match '^https?://') { return $NtfyTopic }
    return (($NtfyServer.TrimEnd('/')) + "/" + $NtfyTopic.TrimStart('/'))
}

function Read-NtfyProofState {
    $State = @{}
    if (Test-Path $NtfyStatePath) {
        try {
            $Json = Get-Content $NtfyStatePath -Raw | ConvertFrom-Json
            foreach ($Property in $Json.PSObject.Properties) {
                $State[$Property.Name] = [bool]$Property.Value
            }
        } catch {
            "ntfy_state_warning message=$($_.Exception.Message)" | Tee-Object -FilePath $LogPath -Append
        }
    }
    return $State
}

function Write-NtfyProofState {
    param([hashtable]$State)
    $State | ConvertTo-Json -Compress | Out-File -FilePath $NtfyStatePath -Encoding utf8
}

function Invoke-ProofMilestoneAlerts {
    if ([string]::IsNullOrWhiteSpace($NtfyTopic)) { return }
    $State = Read-NtfyProofState
    $BestByThreshold = @{}
    foreach ($Proof in Get-ChildItem data\proofs -Filter "${RunName}*.jsonl" -ErrorAction SilentlyContinue) {
        foreach ($Line in Get-Content $Proof.FullName -ErrorAction SilentlyContinue) {
            if (-not "$Line".Contains("proved_no_solution_through")) { continue }
            try {
                $Obj = "$Line" | ConvertFrom-Json
            } catch {
                continue
            }
            if ($Obj.PSObject.Properties.Name -notcontains "proved_no_solution_through") { continue }
            $Proved = [int]$Obj.proved_no_solution_through
            foreach ($Threshold in $NtfyThresholds) {
                $Key = "$Threshold"
                if ($Proved -lt $Threshold -or $BestByThreshold.ContainsKey($Key)) { continue }
                $BestByThreshold[$Key] = [pscustomobject]@{
                    threshold = $Threshold
                    proved = $Proved
                    lower_bound = $Proved + 1
                    name = $Obj.name
                    initial_h = $Obj.initial_h
                    nodes = $Obj.nodes
                    time_ms = $Obj.time_ms
                    proof = $Proof.Name
                }
            }
        }
    }

    foreach ($Threshold in $NtfyThresholds) {
        $Key = "$Threshold"
        if ($State.ContainsKey($Key) -or -not $BestByThreshold.ContainsKey($Key)) { continue }
        $Hit = $BestByThreshold[$Key]
        $Message = "FTO proof milestone: $RunName proved no solution through $($Hit.proved), so $($Hit.name) has lower bound >= $($Hit.lower_bound). initial_h=$($Hit.initial_h) nodes=$($Hit.nodes) time_ms=$($Hit.time_ms) proof=$($Hit.proof)"
        try {
            Invoke-RestMethod -Uri (Get-NtfyAlertUri) -Method Post -Body $Message -Headers @{
                Title = "FTO LB >= $($Hit.lower_bound)"
                Tags = "white_check_mark"
            } | Out-Null
            "ntfy_proof_alert_sent proved_no_solution_through=$($Hit.proved) lower_bound=$($Hit.lower_bound) proof=$($Hit.proof)" | Tee-Object -FilePath $LogPath -Append
            $State[$Key] = $true
            Write-NtfyProofState $State
        } catch {
            "ntfy_proof_alert_failed threshold=$Threshold message=$($_.Exception.Message)" | Tee-Object -FilePath $LogPath -Append
        }
    }
}

"overnight_run name=$RunName started=$(Get-Date -Format o)" | Tee-Object -FilePath $LogPath
"overnight_run total_evaluations=$TotalEvaluations mode=$Mode restarts=$Restarts active_walks=$ActiveWalks steps=$Steps neighbors_per_step=$NeighborsPerStep beam_neighbors_per_step=$BeamNeighborsPerStep gpu_target_batch=$GpuTargetBatch gpu_prefilter_factor=$GpuPrefilterFactor gpu_score_batch=$GpuScoreBatch gpu_progress=$($GpuProgress.IsPresent) keep=$Keep seed=$Seed" | Tee-Object -FilePath $LogPath -Append
"overnight_run edge_pdb=$EdgePdb center_bridge_pdbs=$($CenterBridgePdbs -join ',') diversity=$Diversity" | Tee-Object -FilePath $LogPath -Append
"overnight_run ntfy_enabled=$(-not [string]::IsNullOrWhiteSpace($NtfyTopic)) ntfy_topic=$NtfyTopic ntfy_proof_thresholds=$($NtfyThresholds -join ',')" | Tee-Object -FilePath $LogPath -Append

& $Manifest --root . --verify --out data\handoff_manifest.txt | Tee-Object -FilePath $LogPath -Append

$FindArgs = @(
    "--mode", $Mode,
    "--restarts", $Restarts,
    "--active-walks", $ActiveWalks,
    "--steps", $Steps,
    "--neighbors-per-step", $NeighborsPerStep,
    "--gpu-target-batch", $GpuTargetBatch,
    "--gpu-prefilter-factor", $GpuPrefilterFactor,
    "--samples", $TotalEvaluations,
    "--scramble-length", $ScrambleLength,
    "--keep", $Keep,
    "--seed", $Seed,
    "--edge-pdb", $EdgePdb,
    "--diversity", $Diversity,
    "--jsonl",
    "--progress-every", $ProgressEvery,
    "--progress-log", $LogPath,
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
& $FindCandidates @FindArgs | Tee-Object -FilePath $LogPath -Append

& $ExtractCases `
    --input $CandidatePath `
    --out $CasePath `
    --kind lower | Tee-Object -FilePath $LogPath -Append

$VerifyArgs = @(
    "--cases", $CasePath,
    "--edge-pdb", $EdgePdb,
    "--jsonl",
    "--proof-out", $ProofPath
)
foreach ($BridgePdb in $CenterBridgePdbs) {
    $VerifyArgs += @("--center-bridge-pdb", $BridgePdb)
}
& $VerifyCases @VerifyArgs | Tee-Object -FilePath $LogPath -Append
Invoke-ProofMilestoneAlerts

& $Manifest --root . --verify --out data\handoff_manifest.txt | Tee-Object -FilePath $LogPath -Append
Invoke-ProofMilestoneAlerts

"overnight_run name=$RunName finished=$(Get-Date -Format o)" | Tee-Object -FilePath $LogPath -Append
"overnight_run candidates=$CandidatePath cases=$CasePath proofs=$ProofPath log=$LogPath" | Tee-Object -FilePath $LogPath -Append
