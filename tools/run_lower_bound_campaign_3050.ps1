param(
    [int]$Chunks = 72,
    [int]$ActiveWalks = 2048,
    [int]$StepsPerChunk = 100,
    [int]$NeighborsPerStep = 16,
    [int]$GpuTargetBatch = 1048576,
    [int]$GpuPrefilterFactor = 8,
    [int]$GpuScoreBatch = 1,
    [object]$BeamUniqueMoves = $true,
    [int]$BeamExpandDepth = 2,
    [object]$OrbitConflictScoring = $true,
    [string[]]$MacroFile = @(),
    [int]$MacroMutationRate = 0,
    [int]$KeepPerChunk = 500,
    [int]$ScrambleLength = 80,
    [UInt64]$Seed = 20260512,
    [int]$ProgressEvery = 0,
    [string]$EdgePdb = "data\edge_full_3050.pdb",
    [string[]]$CenterBridgePdb = @(
        "data\bridges\center_bridge_o0_m1_c0.pdb",
        "data\bridges\center_bridge_o0_m1_c1.pdb",
        "data\bridges\center_bridge_o0_m1_c2.pdb",
        "data\bridges\center_bridge_o0_m1_c3.pdb",
        "data\bridges\center_bridge_o1_m0_c0.pdb",
        "data\bridges\center_bridge_o1_m0_c1.pdb",
        "data\bridges\center_bridge_o1_m0_c2.pdb",
        "data\bridges\center_bridge_o1_m0_c3.pdb"
    ),
    [string]$RunName = "",
    [int]$StartChunk = 1,
    [switch]$ResumeExisting,
    [switch]$GpuProgress,
    [switch]$SkipManifest,
    [switch]$SkipChunkVerify,
    [int]$ProbeEveryChunks = 6,
    [int]$ProbeTop = 3,
    [int]$ProbeStartDepth = 14,
    [int]$ProbeEndDepth = 15,
    [switch]$ProbeTargetOnly,
    [int]$ProbeGpuPrefixDepth = 5,
    [int]$ProbeGpuPrefixBatch = 262144,
    [object]$ProbeGpuRecursiveIda = $true,
    [int]$ProbeGpuRecursiveDepth = 10,
    [int]$ProbeGpuRecursiveBatch = 262144,
    [object]$ProbeSkipExistingProofs = $true,
    [int]$ProbeMinInitialH = -1,
    [int]$ProbeMinEdgeH = -1,
    [int]$ProbeMinBridgeH = -1,
    [int]$ProbeMinBridgePressure = -1,
    [int]$ProbeMinCenterH = -1,
    [int]$ProbeMinCenterPairH = -1,
    [int]$ProbeMinOrbitConflictScore = -1,
    [int]$ProbeMaxOrbitEscapeMoves = -1,
    [int]$ChunkVerifyGpuPrefixDepth = 0,
    [int]$ChunkVerifyGpuPrefixBatch = 262144,
    [object]$ChunkVerifyGpuRecursiveIda = $true,
    [int]$ChunkVerifyGpuRecursiveDepth = 10,
    [int]$ChunkVerifyGpuRecursiveBatch = 262144,
    [switch]$SkipProbes,
    [string]$NtfyTopic = "",
    [string]$NtfyServer = "https://ntfy.sh",
    [object]$NtfyThreshold = @(14, 15)
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function ConvertTo-CampaignBoolean {
    param(
        [object]$Value,
        [string]$Name
    )
    if ($Value -is [bool]) { return [bool]$Value }
    if ($null -eq $Value) { return $false }
    $Text = "$Value".Trim()
    if ($Text.StartsWith('$')) { $Text = $Text.Substring(1) }
    switch -Regex ($Text.ToLowerInvariant()) {
        '^(true|1|yes|on)$' { return $true }
        '^(false|0|no|off)$' { return $false }
        default { throw "$Name must be a boolean-like value, got '$Value'" }
    }
}

$ProbeGpuRecursiveIda = ConvertTo-CampaignBoolean $ProbeGpuRecursiveIda "-ProbeGpuRecursiveIda"
$ChunkVerifyGpuRecursiveIda = ConvertTo-CampaignBoolean $ChunkVerifyGpuRecursiveIda "-ChunkVerifyGpuRecursiveIda"
$ProbeSkipExistingProofs = ConvertTo-CampaignBoolean $ProbeSkipExistingProofs "-ProbeSkipExistingProofs"
$BeamUniqueMoves = ConvertTo-CampaignBoolean $BeamUniqueMoves "-BeamUniqueMoves"
$OrbitConflictScoring = ConvertTo-CampaignBoolean $OrbitConflictScoring "-OrbitConflictScoring"

function ConvertTo-IntList {
    param(
        [object]$Value,
        [string]$Name
    )
    $Items = @()
    foreach ($Item in @($Value)) {
        if ($null -eq $Item) { continue }
        foreach ($Part in "$Item".Split(',', [System.StringSplitOptions]::RemoveEmptyEntries)) {
            $Text = $Part.Trim()
            if ($Text.Length -eq 0) { continue }
            $Parsed = 0
            if (-not [int]::TryParse($Text, [ref]$Parsed)) {
                throw "$Name values must be integers, got '$Text'"
            }
            $Items += $Parsed
        }
    }
    return @($Items)
}

$FindCandidates = Join-Path $Root "build\fto_find_candidates.exe"
$ExtractCases = Join-Path $Root "build\fto_extract_cases.exe"
$VerifyCases = Join-Path $Root "build\fto_verify_cases.exe"
$Manifest = Join-Path $Root "build\fto_handoff_manifest.exe"
$AnalyzeCandidates = Join-Path $Root "tools\analyze_candidate_chunks.mjs"
$ProbeTopCandidates = Join-Path $Root "tools\probe_top_candidates.ps1"

foreach ($Exe in @($FindCandidates, $ExtractCases, $VerifyCases)) {
    if (-not (Test-Path $Exe)) {
        throw "Missing executable: $Exe. Build the project first."
    }
}
if (-not $SkipManifest -and -not (Test-Path $Manifest)) {
    throw "Missing executable: $Manifest. Build the project first."
}
if (-not (Test-Path $AnalyzeCandidates)) {
    throw "Missing analyzer: $AnalyzeCandidates"
}
if (-not (Test-Path $ProbeTopCandidates)) {
    throw "Missing probe script: $ProbeTopCandidates"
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

$MacroFiles = @($MacroFile) |
    ForEach-Object { "$_".Split(',', [System.StringSplitOptions]::RemoveEmptyEntries) } |
    ForEach-Object { $_.Trim() } |
    Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
foreach ($Path in $MacroFiles) {
    if (-not (Test-Path $Path)) {
        throw "Missing macro file: $Path"
    }
}

if ($CenterBridgePdbs.Count -eq 0) { throw "This campaign expects at least one -CenterBridgePdb" }
if ($Chunks -lt 1) { throw "-Chunks must be positive" }
if ($StartChunk -lt 1) { throw "-StartChunk must be at least 1" }
if ($StartChunk -gt $Chunks) { throw "-StartChunk cannot be greater than -Chunks" }
if ($ActiveWalks -lt 1) { throw "-ActiveWalks must be positive" }
if ($StepsPerChunk -lt 1) { throw "-StepsPerChunk must be positive" }
if ($NeighborsPerStep -lt 1) { throw "-NeighborsPerStep must be positive" }
if ($GpuTargetBatch -lt 0) { throw "-GpuTargetBatch must be nonnegative" }
if ($GpuPrefilterFactor -lt 0) { throw "-GpuPrefilterFactor must be nonnegative" }
if ($GpuScoreBatch -lt 1) { throw "-GpuScoreBatch must be positive for gpu-rank-beam" }
if ($BeamExpandDepth -lt 1 -or $BeamExpandDepth -gt 3) {
    throw "-BeamExpandDepth must be between 1 and 3"
}
if ($MacroMutationRate -lt 0 -or $MacroMutationRate -gt 100) {
    throw "-MacroMutationRate must be between 0 and 100"
}
if ($MacroMutationRate -gt 0 -and $MacroFiles.Count -eq 0) {
    throw "-MacroMutationRate requires at least one -MacroFile"
}
if ($KeepPerChunk -lt 1) { throw "-KeepPerChunk must be positive" }
if ($ProbeEveryChunks -lt 1) { throw "-ProbeEveryChunks must be positive" }
if ($ProbeTop -lt 1) { throw "-ProbeTop must be positive" }
if ($ProbeStartDepth -lt 0 -or $ProbeEndDepth -lt $ProbeStartDepth) {
    throw "-ProbeEndDepth must be greater than or equal to -ProbeStartDepth"
}
if ($ProbeGpuPrefixDepth -lt 0 -or $ProbeGpuPrefixDepth -gt 6) {
    throw "-ProbeGpuPrefixDepth must be between 0 and 6"
}
if ($ChunkVerifyGpuPrefixDepth -lt 0 -or $ChunkVerifyGpuPrefixDepth -gt 6) {
    throw "-ChunkVerifyGpuPrefixDepth must be between 0 and 6"
}
if ($ProbeGpuPrefixBatch -lt 1) { throw "-ProbeGpuPrefixBatch must be positive" }
if ($ChunkVerifyGpuPrefixBatch -lt 1) { throw "-ChunkVerifyGpuPrefixBatch must be positive" }
if ($ProbeGpuRecursiveDepth -lt 1 -or $ProbeGpuRecursiveDepth -gt 12) {
    throw "-ProbeGpuRecursiveDepth must be between 1 and 12"
}
if ($ChunkVerifyGpuRecursiveDepth -lt 1 -or $ChunkVerifyGpuRecursiveDepth -gt 12) {
    throw "-ChunkVerifyGpuRecursiveDepth must be between 1 and 12"
}
if ($ProbeGpuRecursiveBatch -lt 1) { throw "-ProbeGpuRecursiveBatch must be positive" }
if ($ChunkVerifyGpuRecursiveBatch -lt 1) { throw "-ChunkVerifyGpuRecursiveBatch must be positive" }
foreach ($ThresholdSpec in @(
    @{ Name = "-ProbeMinInitialH"; Value = $ProbeMinInitialH },
    @{ Name = "-ProbeMinEdgeH"; Value = $ProbeMinEdgeH },
    @{ Name = "-ProbeMinBridgeH"; Value = $ProbeMinBridgeH },
    @{ Name = "-ProbeMinBridgePressure"; Value = $ProbeMinBridgePressure },
    @{ Name = "-ProbeMinCenterH"; Value = $ProbeMinCenterH },
    @{ Name = "-ProbeMinCenterPairH"; Value = $ProbeMinCenterPairH },
    @{ Name = "-ProbeMinOrbitConflictScore"; Value = $ProbeMinOrbitConflictScore },
    @{ Name = "-ProbeMaxOrbitEscapeMoves"; Value = $ProbeMaxOrbitEscapeMoves }
)) {
    if ([int]$ThresholdSpec.Value -lt -1) {
        throw "$($ThresholdSpec.Name) must be -1 or greater"
    }
}
$NtfyThresholds = @(ConvertTo-IntList $NtfyThreshold "-NtfyThreshold" | Sort-Object -Unique)
foreach ($Threshold in $NtfyThresholds) {
    if ($Threshold -lt 0) { throw "-NtfyThreshold values must be nonnegative" }
}

New-Item -ItemType Directory -Force data\logs, data\candidates, data\proofs, tests\cases | Out-Null

if ([string]::IsNullOrWhiteSpace($RunName)) {
    $RunName = "lower_bound_gpu_beam_3050_$(Get-Date -Format yyyyMMdd_HHmmss)"
}

$MasterLog = "data\logs\$RunName.log"
$BeamNeighborsPerStep = if ($GpuTargetBatch -gt 0) {
    [Math]::Max($NeighborsPerStep, [int][Math]::Ceiling($GpuTargetBatch / [double]$ActiveWalks))
} else {
    $NeighborsPerStep
}
$MaxUniqueAppendMoves = [int][Math]::Pow(14, $BeamExpandDepth)
$BeamEffectiveNeighborsPerStep = if ($BeamUniqueMoves) {
    [Math]::Min($BeamNeighborsPerStep, $MaxUniqueAppendMoves)
} else {
    $BeamNeighborsPerStep
}
$EvaluationsPerChunk = $ActiveWalks + ($StepsPerChunk * $ActiveWalks * $BeamEffectiveNeighborsPerStep)
$TotalPlanned = $Chunks * $EvaluationsPerChunk
if ($ProgressEvery -le 0) {
    $ProgressEvery = [Math]::Max(1, [int][Math]::Floor($EvaluationsPerChunk / 20))
}

function Write-CampaignLog {
    param([string]$Line)
    Write-Host $Line
    $Line | Out-File -FilePath $MasterLog -Encoding utf8 -Append
}

function Invoke-Logged {
    param(
        [string]$LogPath,
        [scriptblock]$Command
    )
    $PreviousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $Command 2>&1 | ForEach-Object {
            Write-Host $_
            "$_" | Out-File -FilePath $LogPath -Encoding utf8 -Append
        }
        $ExitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $PreviousErrorActionPreference
    }
    if ($ExitCode -ne 0) {
        throw "Command failed with exit code $ExitCode"
    }
}

function Test-ChunkComplete {
    param([int]$Chunk)
    $ChunkName = "{0}_chunk_{1:D4}" -f $RunName, $Chunk
    $CandidatePath = "data\candidates\$ChunkName.jsonl"
    $CasePath = "tests\cases\$ChunkName.txt"
    if ($SkipChunkVerify) {
        return Test-Path $CandidatePath
    }
    $ProofPath = "data\proofs\$ChunkName.jsonl"
    return (Test-Path $CandidatePath) -and (Test-Path $CasePath) -and (Test-Path $ProofPath)
}

function Invoke-Manifest {
    if ($SkipManifest) { return }
    Invoke-Logged $MasterLog { & $Manifest --root . --verify --out data\handoff_manifest.txt }
}

function Invoke-CandidateProbe {
    param([int]$Chunk)
    if ($SkipProbes) { return }
    if (($Chunk % $ProbeEveryChunks) -ne 0 -and $Chunk -ne $Chunks) { return }

    Write-CampaignLog "probe_campaign_start chunk=$Chunk top=$ProbeTop depth=$ProbeStartDepth..$ProbeEndDepth started=$(Get-Date -Format o)"
    $ProbeArgs = @(
        "-RunName", $RunName,
        "-Top", $ProbeTop,
        "-StartRank", 1,
        "-StartDepth", $ProbeStartDepth,
        "-EndDepth", $ProbeEndDepth,
        "-GpuPrefixDepth", $ProbeGpuPrefixDepth,
        "-GpuPrefixBatch", $ProbeGpuPrefixBatch,
        "-GpuRecursiveIda:`$$($ProbeGpuRecursiveIda.ToString().ToLowerInvariant())",
        "-GpuRecursiveDepth", $ProbeGpuRecursiveDepth,
        "-GpuRecursiveBatch", $ProbeGpuRecursiveBatch,
        "-SkipExistingProofs:`$$($ProbeSkipExistingProofs.ToString().ToLowerInvariant())",
        "-MinInitialH", $ProbeMinInitialH,
        "-MinEdgeH", $ProbeMinEdgeH,
        "-MinBridgeH", $ProbeMinBridgeH,
        "-MinBridgePressure", $ProbeMinBridgePressure,
        "-MinCenterH", $ProbeMinCenterH,
        "-MinCenterPairH", $ProbeMinCenterPairH,
        "-MinOrbitConflictScore", $ProbeMinOrbitConflictScore,
        "-MaxOrbitEscapeMoves", $ProbeMaxOrbitEscapeMoves,
        "-EdgePdb", $EdgePdb,
        "-CenterBridgePdb", ($CenterBridgePdbs -join ",")
    )
    if ($ProbeTargetOnly) {
        $ProbeArgs += @("-TargetOnly")
    }
    if (-not [string]::IsNullOrWhiteSpace($NtfyTopic)) {
        $ProbeArgs += @(
            "-NtfyTopic", $NtfyTopic,
            "-NtfyServer", $NtfyServer,
            "-NtfyThreshold", ($NtfyThresholds -join ",")
        )
    }
    Invoke-Logged $MasterLog { & powershell -NoProfile -ExecutionPolicy Bypass -File $ProbeTopCandidates @ProbeArgs }
    Write-CampaignLog "probe_campaign_done chunk=$Chunk finished=$(Get-Date -Format o)"
}

function Get-NtfyAlertUri {
    if ($NtfyTopic -match '^https?://') { return $NtfyTopic }
    return (($NtfyServer.TrimEnd('/')) + "/" + $NtfyTopic.TrimStart('/'))
}

function Read-NtfyProofState {
    $StatePath = "data\logs\${RunName}.ntfy_proof_state.json"
    $State = @{}
    if (Test-Path $StatePath) {
        try {
            $Json = Get-Content $StatePath -Raw | ConvertFrom-Json
            foreach ($Property in $Json.PSObject.Properties) {
                $State[$Property.Name] = [bool]$Property.Value
            }
        } catch {
            Write-CampaignLog "ntfy_state_warning message=$($_.Exception.Message)"
        }
    }
    return $State
}

function Write-NtfyProofState {
    param([hashtable]$State)
    $StatePath = "data\logs\${RunName}.ntfy_proof_state.json"
    $State | ConvertTo-Json -Compress | Out-File -FilePath $StatePath -Encoding utf8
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
                if ($Proved -ge $Threshold -and -not $BestByThreshold.ContainsKey("$Threshold")) {
                    $BestByThreshold["$Threshold"] = [pscustomobject]@{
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
            Write-CampaignLog "ntfy_proof_alert_sent proved_no_solution_through=$($Hit.proved) lower_bound=$($Hit.lower_bound) proof=$($Hit.proof)"
            $State[$Key] = $true
            Write-NtfyProofState $State
        } catch {
            Write-CampaignLog "ntfy_proof_alert_failed threshold=$Threshold message=$($_.Exception.Message)"
        }
    }
}

Write-CampaignLog "campaign name=$RunName started=$(Get-Date -Format o)"
Write-CampaignLog "campaign purpose=search_for_stronger_lower_bound mode=gpu-rank-beam diversity=edge-bridge"
Write-CampaignLog "campaign chunks=$Chunks start_chunk=$StartChunk active_walks=$ActiveWalks steps_per_chunk=$StepsPerChunk neighbors_per_step=$NeighborsPerStep beam_neighbors_per_step=$BeamNeighborsPerStep beam_unique_moves=$BeamUniqueMoves beam_expand_depth=$BeamExpandDepth beam_effective_neighbors_per_step=$BeamEffectiveNeighborsPerStep orbit_conflict_scoring=$OrbitConflictScoring macro_mutation_rate=$MacroMutationRate macro_files=$($MacroFiles -join ',') gpu_target_batch=$GpuTargetBatch gpu_prefilter_factor=$GpuPrefilterFactor gpu_score_batch=$GpuScoreBatch"
Write-CampaignLog "campaign evaluations_per_chunk=$EvaluationsPerChunk total_planned=$TotalPlanned keep_per_chunk=$KeepPerChunk scramble_length=$ScrambleLength seed=$Seed progress_every=$ProgressEvery gpu_progress=$($GpuProgress.IsPresent)"
Write-CampaignLog "campaign edge_pdb=$EdgePdb center_bridge_pdbs=$($CenterBridgePdbs -join ',')"
Write-CampaignLog "campaign probes enabled=$(-not $SkipProbes) every_chunks=$ProbeEveryChunks top=$ProbeTop depth=$ProbeStartDepth..$ProbeEndDepth target_only=$($ProbeTargetOnly.IsPresent)"
Write-CampaignLog "campaign probe_policy skip_existing_proofs=$ProbeSkipExistingProofs min_h=$ProbeMinInitialH min_edge=$ProbeMinEdgeH min_bridge=$ProbeMinBridgeH min_bridge_pressure=$ProbeMinBridgePressure min_center=$ProbeMinCenterH min_center_pair=$ProbeMinCenterPairH min_orbit_conflict=$ProbeMinOrbitConflictScore max_orbit_escape_moves=$ProbeMaxOrbitEscapeMoves"
Write-CampaignLog "campaign verifier_gpu probe_prefix_depth=$ProbeGpuPrefixDepth probe_prefix_batch=$ProbeGpuPrefixBatch probe_recursive_ida=$ProbeGpuRecursiveIda probe_recursive_depth=$ProbeGpuRecursiveDepth probe_recursive_batch=$ProbeGpuRecursiveBatch chunk_prefix_depth=$ChunkVerifyGpuPrefixDepth chunk_prefix_batch=$ChunkVerifyGpuPrefixBatch chunk_recursive_ida=$ChunkVerifyGpuRecursiveIda chunk_recursive_depth=$ChunkVerifyGpuRecursiveDepth chunk_recursive_batch=$ChunkVerifyGpuRecursiveBatch"
Write-CampaignLog "campaign ntfy_enabled=$(-not [string]::IsNullOrWhiteSpace($NtfyTopic)) ntfy_topic=$NtfyTopic ntfy_proof_thresholds=$($NtfyThresholds -join ',')"
Write-CampaignLog "campaign cancel_note=Press Ctrl+C any time. Completed chunk artifacts remain usable. Resume with -RunName $RunName -ResumeExisting -StartChunk N."

Invoke-Manifest

for ($Chunk = $StartChunk; $Chunk -le $Chunks; $Chunk++) {
    if ($ResumeExisting -and (Test-ChunkComplete $Chunk)) {
        Write-CampaignLog "chunk_skip chunk=$Chunk reason=already_complete"
        Invoke-CandidateProbe $Chunk
        continue
    }

    $ChunkSeed = $Seed + [UInt64]$Chunk - 1
    $ChunkName = "{0}_chunk_{1:D4}" -f $RunName, $Chunk
    $ChunkLog = "data\logs\$ChunkName.log"
    $ChunkProgressLog = "data\logs\$ChunkName.progress.log"
    $CandidatePath = "data\candidates\$ChunkName.jsonl"
    $CasePath = "tests\cases\$ChunkName.txt"
    $ProofPath = "data\proofs\$ChunkName.jsonl"

    Write-CampaignLog "chunk_start chunk=$Chunk name=$ChunkName seed=$ChunkSeed started=$(Get-Date -Format o)"

    $FindArgs = @(
        "--mode", "gpu-rank-beam",
        "--restarts", $ActiveWalks,
        "--active-walks", $ActiveWalks,
        "--steps", $StepsPerChunk,
        "--neighbors-per-step", $NeighborsPerStep,
        "--gpu-target-batch", $GpuTargetBatch,
        "--gpu-prefilter-factor", $GpuPrefilterFactor,
        "--gpu-score-batch", $GpuScoreBatch,
        "--beam-expand-depth", $BeamExpandDepth,
        "--samples", $EvaluationsPerChunk,
        "--scramble-length", $ScrambleLength,
        "--keep", $KeepPerChunk,
        "--seed", $ChunkSeed,
        "--edge-pdb", $EdgePdb,
        "--diversity", "edge-bridge",
        "--jsonl",
        "--progress-every", $ProgressEvery,
        "--progress-log", $ChunkProgressLog,
        "--candidates-out", $CandidatePath
    )
    if ($BeamUniqueMoves) {
        $FindArgs += @("--beam-unique-moves")
    }
    if ($OrbitConflictScoring) {
        $FindArgs += @("--orbit-conflict-scoring")
    }
    if ($MacroMutationRate -gt 0) {
        $FindArgs += @("--macro-mutation-rate", $MacroMutationRate)
        foreach ($Path in $MacroFiles) {
            $FindArgs += @("--macro-file", $Path)
        }
    }
    if ($GpuProgress) {
        $FindArgs += @("--gpu-progress")
    }
    foreach ($BridgePdb in $CenterBridgePdbs) {
        $FindArgs += @("--center-bridge-pdb", $BridgePdb)
    }

    Invoke-Logged $ChunkLog { & $FindCandidates @FindArgs }
    Get-Content $ChunkProgressLog -Tail 30 -ErrorAction SilentlyContinue |
        ForEach-Object { "$_" | Out-File -FilePath $MasterLog -Encoding utf8 -Append }

    Invoke-Logged $MasterLog { & $ExtractCases --input $CandidatePath --out $CasePath --kind lower }

    if (-not $SkipChunkVerify) {
        $VerifyArgs = @(
            "--cases", $CasePath,
            "--edge-pdb", $EdgePdb,
            "--jsonl",
            "--proof-out", $ProofPath
        )
        if ($ChunkVerifyGpuPrefixDepth -gt 0) {
            $VerifyArgs += @(
                "--gpu-prefix-depth", $ChunkVerifyGpuPrefixDepth,
                "--gpu-prefix-batch", $ChunkVerifyGpuPrefixBatch
            )
            if ($ChunkVerifyGpuRecursiveIda) {
                $VerifyArgs += @(
                    "--gpu-recursive-ida",
                    "--gpu-recursive-depth", $ChunkVerifyGpuRecursiveDepth,
                    "--gpu-recursive-batch", $ChunkVerifyGpuRecursiveBatch
                )
            }
        }
        foreach ($BridgePdb in $CenterBridgePdbs) {
            $VerifyArgs += @("--center-bridge-pdb", $BridgePdb)
        }
        Invoke-Logged $MasterLog { & $VerifyCases @VerifyArgs }
        Invoke-ProofMilestoneAlerts
    }

    Invoke-Logged $MasterLog {
        & node $AnalyzeCandidates --run-name $RunName --top 10
    }

    Invoke-Manifest
    $ProofReport = if ($SkipChunkVerify) { "skipped" } else { $ProofPath }
    Write-CampaignLog "chunk_done chunk=$Chunk name=$ChunkName candidates=$CandidatePath cases=$CasePath proofs=$ProofReport log=$ChunkLog progress_log=$ChunkProgressLog finished=$(Get-Date -Format o)"

    Invoke-CandidateProbe $Chunk
    Invoke-ProofMilestoneAlerts
}

Invoke-Manifest
Invoke-ProofMilestoneAlerts
Write-CampaignLog "campaign name=$RunName finished=$(Get-Date -Format o)"
