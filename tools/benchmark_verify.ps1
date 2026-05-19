param(
    [string]$CasePath = "tests\cases\shallow_cases.txt",
    [string[]]$Profile = @("cpu", "gpu-prefix", "gpu-recursive"),
    [int]$Iterations = 1,
    [string]$Out = "",
    [string]$RunName = "",
    [string]$VerifyCases = "",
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
    [int]$GpuPrefixDepth = 2,
    [int]$GpuPrefixBatch = 4096,
    [int]$GpuRecursiveDepth = 3,
    [int]$GpuRecursiveBatch = 4096,
    [uint64]$CheckpointSurvivors = 0,
    [uint64]$MaxActiveSurvivors = 0,
    [int]$StartDepth = 0,
    [int]$AssumeNoSolutionThrough = -1,
    [switch]$NoMoveOrdering,
    [switch]$NoCommutationPruning,
    [switch]$NoVertexPdb,
    [switch]$NoCenterPdb,
    [switch]$NoCenterPairPdb,
    [switch]$GpuLegacyHeuristic,
    [switch]$NoGpuChildPruning,
    [int]$GpuChildPruneMaxRemaining = -1
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ([string]::IsNullOrWhiteSpace($VerifyCases)) {
    $VerifyCases = Join-Path $Root "build\fto_verify_cases.exe"
}
if (-not (Test-Path $VerifyCases)) {
    throw "Missing executable: $VerifyCases. Run .\build.ps1 first."
}
if (-not (Test-Path $CasePath)) {
    throw "Missing case file: $CasePath"
}
if (-not (Test-Path $EdgePdb)) {
    throw "Missing edge PDB: $EdgePdb"
}
if ($Iterations -lt 1) { throw "-Iterations must be positive" }
if ($GpuPrefixDepth -lt 0 -or $GpuPrefixDepth -gt 6) {
    throw "-GpuPrefixDepth must be between 0 and 6"
}
if ($GpuPrefixBatch -lt 1) { throw "-GpuPrefixBatch must be positive" }
if ($GpuRecursiveDepth -lt 1 -or $GpuRecursiveDepth -gt 14) {
    throw "-GpuRecursiveDepth must be between 1 and 14"
}
if ($GpuRecursiveBatch -lt 1) { throw "-GpuRecursiveBatch must be positive" }
if ($GpuChildPruneMaxRemaining -lt -1 -or $GpuChildPruneMaxRemaining -gt 14) {
    throw "-GpuChildPruneMaxRemaining must be -1 or between 0 and 14"
}
if ($StartDepth -lt 0) { throw "-StartDepth must be nonnegative" }
if ($StartDepth -gt 0 -and $AssumeNoSolutionThrough -lt ($StartDepth - 1)) {
    throw "-StartDepth N requires -AssumeNoSolutionThrough at least N-1"
}

$Profiles = @(@($Profile) |
    ForEach-Object { "$_".Split(',', [System.StringSplitOptions]::RemoveEmptyEntries) } |
    ForEach-Object { $_.Trim().ToLowerInvariant() } |
    Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
if ($Profiles.Count -eq 0) { throw "At least one -Profile is required" }

$ValidProfiles = @("cpu", "gpu-prefix", "gpu-recursive")
foreach ($Item in $Profiles) {
    if ($ValidProfiles -notcontains $Item) {
        throw "Unknown profile '$Item'. Expected one of: $($ValidProfiles -join ', ')"
    }
}
if ($MaxActiveSurvivors -gt 0 -and ($Profiles -notcontains "gpu-recursive")) {
    throw "-MaxActiveSurvivors requires the gpu-recursive profile"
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

New-Item -ItemType Directory -Force data\benchmarks | Out-Null
if ([string]::IsNullOrWhiteSpace($RunName)) {
    $RunName = "verify_$(Get-Date -Format yyyyMMdd_HHmmss)"
}
if ([string]::IsNullOrWhiteSpace($Out)) {
    $Out = "data\benchmarks\$RunName.jsonl"
}

function ConvertTo-JsonLine {
    param([object]$Value)
    return ($Value | ConvertTo-Json -Compress -Depth 16)
}

function Get-JsonProperty {
    param(
        [object]$Object,
        [string]$Name,
        [object]$Fallback = $null
    )
    if ($null -eq $Object) { return $Fallback }
    $Property = $Object.PSObject.Properties[$Name]
    if ($null -eq $Property) { return $Fallback }
    return $Property.Value
}

function Add-CommonArgs {
    param([string]$ProofPath)
    $VerifyArgs = @(
        "--cases", $CasePath,
        "--edge-pdb", $EdgePdb,
        "--jsonl",
        "--proof-out", $ProofPath
    )
    foreach ($BridgePdb in $CenterBridgePdbs) {
        $VerifyArgs += @("--center-bridge-pdb", $BridgePdb)
    }
    if ($NoMoveOrdering) { $VerifyArgs += "--no-move-ordering" }
    if ($NoCommutationPruning) { $VerifyArgs += "--no-commutation-pruning" }
    if ($StartDepth -gt 0) {
        $VerifyArgs += @("--start-depth", $StartDepth, "--assume-no-solution-through", $AssumeNoSolutionThrough)
    }
    if ($CheckpointSurvivors -gt 0) {
        $VerifyArgs += @("--checkpoint-survivors", $CheckpointSurvivors)
    }
    if ($MaxActiveSurvivors -gt 0) {
        $VerifyArgs += @("--max-active-survivors", $MaxActiveSurvivors)
    }
    if ($NoVertexPdb) { $VerifyArgs += "--no-vertex-pdb" }
    if ($NoCenterPdb) { $VerifyArgs += "--no-center-pdb" }
    if ($NoCenterPairPdb) { $VerifyArgs += "--no-center-pair-pdb" }
    if ($GpuLegacyHeuristic) { $VerifyArgs += "--gpu-legacy-heuristic" }
    if ($NoGpuChildPruning) { $VerifyArgs += "--no-gpu-child-pruning" }
    if ($GpuChildPruneMaxRemaining -ge 0) {
        $VerifyArgs += @("--gpu-child-prune-max-remaining", $GpuChildPruneMaxRemaining)
    }
    return $VerifyArgs
}

function Add-ProfileArgs {
    param(
        [string]$ProfileName,
        [string]$ProofPath
    )
    $VerifyArgs = Add-CommonArgs $ProofPath
    if ($ProfileName -eq "gpu-prefix" -or $ProfileName -eq "gpu-recursive") {
        $VerifyArgs += @(
            "--gpu-prefix-depth", $GpuPrefixDepth,
            "--gpu-prefix-batch", $GpuPrefixBatch
        )
    }
    if ($ProfileName -eq "gpu-recursive") {
        $VerifyArgs += @(
            "--gpu-recursive-ida",
            "--gpu-recursive-depth", $GpuRecursiveDepth,
            "--gpu-recursive-batch", $GpuRecursiveBatch
        )
    }
    return $VerifyArgs
}

function Read-ProofSummary {
    param([string]$ProofPath)

    $Cases = @()
    $Summary = $null
    $Header = $null
    foreach ($Line in Get-Content -LiteralPath $ProofPath -ErrorAction Stop) {
        if ([string]::IsNullOrWhiteSpace($Line)) { continue }
        $Obj = $Line | ConvertFrom-Json
        $Properties = @($Obj.PSObject.Properties.Name)
        if ($Properties -contains "proof_report") {
            $Header = $Obj.proof_report
        } elseif ($Properties -contains "summary") {
            $Summary = $Obj.summary
        } else {
            $Cases += $Obj
        }
    }

    $TotalTimeMs = 0L
    $TotalNodes = 0L
    $MaxDepth = 0
    $MaxInitialH = 0
    $GpuPrefixScoreMs = 0L
    $GpuIdaMs = 0L
    $GpuIdaNodes = 0L
    $GpuIdaLeaves = 0L
    $GpuIdaBatches = 0L
    $GpuIdaQueueWaitMs = 0L
    $GpuIdaFallbackDepths = 0L
    $GpuChildEvaluated = 0L
    $GpuChildPruned = 0L
    $PartialCases = 0
    $CompletedSurvivors = 0L
    $ActiveSurvivorCount = 0L
    foreach ($Case in $Cases) {
        $TimeMs = Get-JsonProperty $Case "time_ms"
        $Nodes = Get-JsonProperty $Case "nodes"
        $MaxDepthValue = Get-JsonProperty $Case "max_depth"
        $InitialH = Get-JsonProperty $Case "initial_h"
        $PrefixScoreMs = Get-JsonProperty $Case "gpu_prefix_score_ms"
        $IdaMs = Get-JsonProperty $Case "gpu_ida_ms"
        $IdaNodes = Get-JsonProperty $Case "gpu_ida_nodes"
        $IdaLeaves = Get-JsonProperty $Case "gpu_ida_leaves"
        $IdaBatches = Get-JsonProperty $Case "gpu_ida_batches"
        $IdaQueueWaitMs = Get-JsonProperty $Case "gpu_ida_queue_wait_ms"
        $FallbackDepths = Get-JsonProperty $Case "gpu_ida_fallback_depths"
        $ChildEvaluated = Get-JsonProperty $Case "gpu_child_evaluated"
        $ChildPruned = Get-JsonProperty $Case "gpu_child_pruned"
        $Status = Get-JsonProperty $Case "status"
        $PartialCompleted = Get-JsonProperty $Case "partial_completed_survivors"
        $PartialTotal = Get-JsonProperty $Case "partial_active_survivor_count"

        if ($null -ne $TimeMs) { $TotalTimeMs += [int64]$TimeMs }
        if ($null -ne $Nodes) { $TotalNodes += [int64]$Nodes }
        if ($null -ne $MaxDepthValue) { $MaxDepth = [Math]::Max($MaxDepth, [int]$MaxDepthValue) }
        if ($null -ne $InitialH) { $MaxInitialH = [Math]::Max($MaxInitialH, [int]$InitialH) }
        if ($null -ne $PrefixScoreMs) { $GpuPrefixScoreMs += [int64]$PrefixScoreMs }
        if ($null -ne $IdaMs) { $GpuIdaMs += [int64]$IdaMs }
        if ($null -ne $IdaNodes) { $GpuIdaNodes += [int64]$IdaNodes }
        if ($null -ne $IdaLeaves) { $GpuIdaLeaves += [int64]$IdaLeaves }
        if ($null -ne $IdaBatches) { $GpuIdaBatches += [int64]$IdaBatches }
        if ($null -ne $IdaQueueWaitMs) { $GpuIdaQueueWaitMs += [int64]$IdaQueueWaitMs }
        if ($null -ne $FallbackDepths) { $GpuIdaFallbackDepths += [int64]$FallbackDepths }
        if ($null -ne $ChildEvaluated) { $GpuChildEvaluated += [int64]$ChildEvaluated }
        if ($null -ne $ChildPruned) { $GpuChildPruned += [int64]$ChildPruned }
        if ($Status -eq "partial") { ++$PartialCases }
        if ($null -ne $PartialCompleted) { $CompletedSurvivors += [int64]$PartialCompleted }
        if ($null -ne $PartialTotal) { $ActiveSurvivorCount += [int64]$PartialTotal }
    }

    return [pscustomobject]@{
        header = $Header
        summary = $Summary
        cases = $Cases
        case_count = $Cases.Count
        passed = [int](Get-JsonProperty $Summary "passed" 0)
        failed = [int](Get-JsonProperty $Summary "failed" 0)
        partial = [int](Get-JsonProperty $Summary "partial" $PartialCases)
        completed_survivors = $CompletedSurvivors
        active_survivor_count = $ActiveSurvivorCount
        survivor_percent = if ($ActiveSurvivorCount -gt 0) { [Math]::Round(100.0 * [double]$CompletedSurvivors / [double]$ActiveSurvivorCount, 4) } else { 0.0 }
        case_time_ms = $TotalTimeMs
        nodes = $TotalNodes
        max_depth = $MaxDepth
        max_initial_h = $MaxInitialH
        gpu_prefix_score_ms = $GpuPrefixScoreMs
        gpu_ida_ms = $GpuIdaMs
        gpu_ida_nodes = $GpuIdaNodes
        gpu_ida_node_percent = if ($TotalNodes -gt 0) { [Math]::Round(100.0 * [double]$GpuIdaNodes / [double]$TotalNodes, 4) } else { 0.0 }
        gpu_ida_leaves = $GpuIdaLeaves
        gpu_ida_batches = $GpuIdaBatches
        gpu_ida_queue_wait_ms = $GpuIdaQueueWaitMs
        gpu_ida_fallback_depths = $GpuIdaFallbackDepths
        gpu_heuristic_stack = Get-JsonProperty $Summary "gpu_heuristic_stack" (Get-JsonProperty $Header "gpu_heuristic_stack" "")
        gpu_full_projection_enabled = [bool](Get-JsonProperty $Summary "gpu_full_projection_enabled" (Get-JsonProperty $Header "gpu_full_projection_enabled" $false))
        gpu_child_pruning_enabled = [bool](Get-JsonProperty $Summary "gpu_child_pruning_enabled" (Get-JsonProperty $Header "gpu_child_pruning_enabled" $false))
        gpu_child_evaluated = $GpuChildEvaluated
        gpu_child_pruned = $GpuChildPruned
        gpu_child_prune_percent = if ($GpuChildEvaluated -gt 0) { [Math]::Round(100.0 * [double]$GpuChildPruned / [double]$GpuChildEvaluated, 4) } else { 0.0 }
    }
}

$Header = [pscustomobject]@{
    verify_benchmark = [pscustomobject]@{
        version = 1
        run_name = $RunName
        cases_path = $CasePath
        verify_cases = $VerifyCases
        profiles = $Profiles
        iterations = $Iterations
        edge_pdb = $EdgePdb
        center_bridge_pdb_count = $CenterBridgePdbs.Count
        gpu_prefix_depth = $GpuPrefixDepth
        gpu_prefix_batch = $GpuPrefixBatch
        gpu_recursive_depth = $GpuRecursiveDepth
        gpu_recursive_batch = $GpuRecursiveBatch
        checkpoint_survivors = $CheckpointSurvivors
        max_active_survivors = $MaxActiveSurvivors
        bounded_benchmark = ($MaxActiveSurvivors -gt 0)
        start_depth = $StartDepth
        assume_no_solution_through = $AssumeNoSolutionThrough
        no_move_ordering = [bool]$NoMoveOrdering
        no_commutation_pruning = [bool]$NoCommutationPruning
        no_vertex_pdb = [bool]$NoVertexPdb
        no_center_pdb = [bool]$NoCenterPdb
        no_center_pair_pdb = [bool]$NoCenterPairPdb
        gpu_legacy_heuristic = [bool]$GpuLegacyHeuristic
        no_gpu_child_pruning = [bool]$NoGpuChildPruning
        gpu_child_prune_max_remaining = $GpuChildPruneMaxRemaining
        started = Get-Date -Format o
    }
}
ConvertTo-JsonLine $Header | Out-File -FilePath $Out -Encoding utf8

$Results = @()
foreach ($ProfileName in $Profiles) {
    for ($Iteration = 1; $Iteration -le $Iterations; ++$Iteration) {
        $ProofPath = "data\benchmarks\{0}_{1}_iter{2:D2}.proof.jsonl" -f $RunName, $ProfileName, $Iteration
        $VerifyArgs = Add-ProfileArgs $ProfileName $ProofPath
        Write-Host "verify_benchmark_start profile=$ProfileName iteration=$Iteration proof=$ProofPath"

        $Stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
        & $VerifyCases @VerifyArgs | Out-Host
        $ExitCode = $LASTEXITCODE
        $Stopwatch.Stop()
        if ($ExitCode -ne 0) {
            throw "fto_verify_cases failed for profile=$ProfileName iteration=$Iteration exit=$ExitCode"
        }

        $Summary = Read-ProofSummary $ProofPath
        $WallMs = [int64]$Stopwatch.ElapsedMilliseconds
        $NodesPerWallSecond = if ($WallMs -gt 0) {
            [double]$Summary.nodes / ([double]$WallMs / 1000.0)
        } else {
            0.0
        }
        $NodesPerCaseSecond = if ($Summary.case_time_ms -gt 0) {
            [double]$Summary.nodes / ([double]$Summary.case_time_ms / 1000.0)
        } else {
            0.0
        }

        $Result = [pscustomobject]@{
            verify_benchmark_result = [pscustomobject]@{
                run_name = $RunName
                profile = $ProfileName
                iteration = $Iteration
                cases_path = $CasePath
                proof_path = $ProofPath
                exit_code = $ExitCode
                wall_ms = $WallMs
                case_time_ms = $Summary.case_time_ms
                nodes = $Summary.nodes
                nodes_per_wall_second = [Math]::Round($NodesPerWallSecond, 2)
                nodes_per_case_second = [Math]::Round($NodesPerCaseSecond, 2)
                case_count = $Summary.case_count
                passed = $Summary.passed
                failed = $Summary.failed
                partial = $Summary.partial
                max_active_survivors = $MaxActiveSurvivors
                completed_survivors = $Summary.completed_survivors
                active_survivor_count = $Summary.active_survivor_count
                survivor_percent = $Summary.survivor_percent
                max_depth = $Summary.max_depth
                max_initial_h = $Summary.max_initial_h
                gpu_prefix_score_ms = $Summary.gpu_prefix_score_ms
                gpu_ida_ms = $Summary.gpu_ida_ms
                gpu_ida_nodes = $Summary.gpu_ida_nodes
                gpu_ida_node_percent = $Summary.gpu_ida_node_percent
                gpu_ida_leaves = $Summary.gpu_ida_leaves
                gpu_ida_batches = $Summary.gpu_ida_batches
                gpu_ida_queue_wait_ms = $Summary.gpu_ida_queue_wait_ms
                gpu_ida_fallback_depths = $Summary.gpu_ida_fallback_depths
                gpu_heuristic_stack = $Summary.gpu_heuristic_stack
                gpu_full_projection_enabled = $Summary.gpu_full_projection_enabled
                gpu_child_pruning_enabled = $Summary.gpu_child_pruning_enabled
                gpu_child_evaluated = $Summary.gpu_child_evaluated
                gpu_child_pruned = $Summary.gpu_child_pruned
                gpu_child_prune_percent = $Summary.gpu_child_prune_percent
                command = "$VerifyCases $($VerifyArgs -join ' ')"
            }
        }
        ConvertTo-JsonLine $Result | Out-File -FilePath $Out -Encoding utf8 -Append
        $Results += $Result.verify_benchmark_result

        Write-Host ("verify_benchmark_done profile={0} iteration={1} wall_ms={2} case_time_ms={3} nodes={4} nodes_per_wall_second={5} failed={6}" -f
            $ProfileName,
            $Iteration,
            $WallMs,
            $Summary.case_time_ms,
            $Summary.nodes,
            [Math]::Round($NodesPerWallSecond, 2),
            $Summary.failed)
    }
}

$Footer = [pscustomobject]@{
    verify_benchmark_summary = [pscustomobject]@{
        run_name = $RunName
        result_count = $Results.Count
        out = $Out
        finished = Get-Date -Format o
    }
}
ConvertTo-JsonLine $Footer | Out-File -FilePath $Out -Encoding utf8 -Append

Write-Host ""
Write-Host "Verifier benchmark results:"
$Results |
    Select-Object `
        @{Name="profile"; Expression={$_.profile}},
        @{Name="iter"; Expression={$_.iteration}},
        @{Name="wall_ms"; Expression={$_.wall_ms}},
        @{Name="case_ms"; Expression={$_.case_time_ms}},
        @{Name="branches"; Expression={"$($_.completed_survivors)/$($_.active_survivor_count)"}},
        @{Name="nodes_s"; Expression={$_.nodes_per_wall_second}},
        @{Name="gpu_node_pct"; Expression={$_.gpu_ida_node_percent}},
        @{Name="child_prune_pct"; Expression={$_.gpu_child_prune_percent}},
        @{Name="stack"; Expression={$_.gpu_heuristic_stack}},
        @{Name="partial"; Expression={$_.partial}},
        @{Name="failed"; Expression={$_.failed}} |
    Format-Table -AutoSize
Write-Host "benchmark_out=$Out"
