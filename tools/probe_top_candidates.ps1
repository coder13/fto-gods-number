param(
    [string]$RunName = "parallel_3050_bridge8_20260505",
    [int]$Top = 5,
    [int]$StartRank = 1,
    [int]$StartDepth = 13,
    [int]$EndDepth = 14,
    [switch]$TargetOnly,
    [int]$GpuPrefixDepth = 5,
    [int]$GpuPrefixBatch = 262144,
    [object]$GpuRecursiveIda = $true,
    [int]$GpuRecursiveDepth = 12,
    [int]$GpuRecursiveBatch = 262144,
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
    [object]$SkipExistingProofs = $true,
    [int]$MinInitialH = -1,
    [int]$MinEdgeH = -1,
    [int]$MinBridgeH = -1,
    [int]$MinBridgePressure = -1,
    [int]$MinCenterH = -1,
    [int]$MinCenterPairH = -1,
    [int]$MinOrbitConflictScore = -1,
    [int]$MaxOrbitEscapeMoves = -1,
    [string]$NtfyTopic = "",
    [string]$NtfyServer = "https://ntfy.sh",
    [object]$NtfyThreshold = @(),
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function ConvertTo-ProbeBoolean {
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

function ConvertTo-ProbeIntList {
    param(
        [object]$Value,
        [string]$Name
    )
    if ($null -eq $Value) { return @() }
    $Items = @()
    if ($Value -is [array]) {
        foreach ($Item in $Value) { $Items += ConvertTo-ProbeIntList $Item $Name }
        return $Items
    }
    $Text = "$Value".Trim()
    if ([string]::IsNullOrWhiteSpace($Text)) { return @() }
    foreach ($Part in ($Text -split ",")) {
        $Clean = $Part.Trim()
        if ([string]::IsNullOrWhiteSpace($Clean)) { continue }
        $Parsed = 0
        if (-not [int]::TryParse($Clean, [ref]$Parsed)) {
            throw "$Name values must be integers, got '$Clean'"
        }
        $Items += $Parsed
    }
    return $Items
}

$GpuRecursiveIda = ConvertTo-ProbeBoolean $GpuRecursiveIda "-GpuRecursiveIda"
$SkipExistingProofs = ConvertTo-ProbeBoolean $SkipExistingProofs "-SkipExistingProofs"
$NtfyThresholds = @(ConvertTo-ProbeIntList $NtfyThreshold "-NtfyThreshold" | Sort-Object -Unique)

if ($Top -le 0) { throw "-Top must be positive" }
if ($StartRank -lt 1) { throw "-StartRank must be at least 1" }
if ($StartRank -gt $Top) { throw "-StartRank must be less than or equal to -Top" }
if ($StartDepth -lt 0 -or $EndDepth -lt $StartDepth) {
    throw "-EndDepth must be greater than or equal to -StartDepth"
}
if ($GpuPrefixDepth -lt 0 -or $GpuPrefixDepth -gt 6) {
    throw "-GpuPrefixDepth must be between 0 and 6"
}
if ($GpuPrefixBatch -lt 1) { throw "-GpuPrefixBatch must be positive" }
if ($GpuRecursiveDepth -lt 1 -or $GpuRecursiveDepth -gt 14) {
    throw "-GpuRecursiveDepth must be between 1 and 14"
}
if ($GpuRecursiveBatch -lt 1) { throw "-GpuRecursiveBatch must be positive" }
foreach ($Threshold in $NtfyThresholds) {
    if ($Threshold -lt 0) { throw "-NtfyThreshold values must be nonnegative" }
}
foreach ($ThresholdSpec in @(
    @{ Name = "-MinInitialH"; Value = $MinInitialH },
    @{ Name = "-MinEdgeH"; Value = $MinEdgeH },
    @{ Name = "-MinBridgeH"; Value = $MinBridgeH },
    @{ Name = "-MinBridgePressure"; Value = $MinBridgePressure },
    @{ Name = "-MinCenterH"; Value = $MinCenterH },
    @{ Name = "-MinCenterPairH"; Value = $MinCenterPairH },
    @{ Name = "-MinOrbitConflictScore"; Value = $MinOrbitConflictScore },
    @{ Name = "-MaxOrbitEscapeMoves"; Value = $MaxOrbitEscapeMoves }
)) {
    if ([int]$ThresholdSpec.Value -lt -1) {
        throw "$($ThresholdSpec.Name) must be -1 or greater"
    }
}

$VerifyCases = Join-Path $Root "build\fto_verify_cases.exe"
if (-not (Test-Path $VerifyCases)) {
    throw "Missing executable: $VerifyCases. Run .\build.ps1 first."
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

New-Item -ItemType Directory -Force data\proofs, tests\cases, data\logs | Out-Null

$SummaryPath = "data\logs\probe_${RunName}_$(Get-Date -Format yyyyMMdd_HHmmss)_pid${PID}.log"

function Write-ProbeLog {
    param([string]$Line)
    Write-Host $Line
    $Line | Out-File -FilePath $SummaryPath -Encoding utf8 -Append
}

function Get-ProbeNtfyAlertUri {
    if ($NtfyTopic -match '^https?://') { return $NtfyTopic }
    return (($NtfyServer.TrimEnd('/')) + "/" + $NtfyTopic.TrimStart('/'))
}

function Read-ProbeNtfyState {
    $StatePath = "data\logs\${RunName}.ntfy_proof_state.json"
    $State = @{}
    if (Test-Path $StatePath) {
        try {
            $Json = Get-Content $StatePath -Raw | ConvertFrom-Json
            foreach ($Property in $Json.PSObject.Properties) {
                $State[$Property.Name] = [bool]$Property.Value
            }
        } catch {
            Write-ProbeLog "ntfy_state_warning message=$($_.Exception.Message)"
        }
    }
    return $State
}

function Write-ProbeNtfyState {
    param([hashtable]$State)
    $StatePath = "data\logs\${RunName}.ntfy_proof_state.json"
    $State | ConvertTo-Json -Compress | Out-File -FilePath $StatePath -Encoding utf8
}

function Invoke-ProbeProofMilestoneAlert {
    param(
        [object]$ProofObj,
        [string]$ProofPath
    )
    if ([string]::IsNullOrWhiteSpace($NtfyTopic) -or $NtfyThresholds.Count -eq 0) { return }
    if ($null -eq $ProofObj -or $ProofObj.PSObject.Properties.Name -notcontains "proved_no_solution_through") { return }

    $Proved = [int]$ProofObj.proved_no_solution_through
    $State = Read-ProbeNtfyState
    foreach ($Threshold in $NtfyThresholds) {
        $Key = "$Threshold"
        if ($Proved -lt $Threshold -or $State.ContainsKey($Key)) { continue }

        $LowerBound = $Proved + 1
        $Message = "FTO proof milestone: $RunName proved no solution through $Proved, so $($ProofObj.name) has lower bound >= $LowerBound. initial_h=$($ProofObj.initial_h) nodes=$($ProofObj.nodes) time_ms=$($ProofObj.time_ms) proof=$ProofPath"
        try {
            Invoke-RestMethod -Uri (Get-ProbeNtfyAlertUri) -Method Post -Body $Message -Headers @{
                Title = "FTO LB >= $LowerBound"
                Tags = "white_check_mark"
            } | Out-Null
            Write-ProbeLog "ntfy_proof_alert_sent proved_no_solution_through=$Proved lower_bound=$LowerBound proof=$ProofPath"
            $State[$Key] = $true
            Write-ProbeNtfyState $State
        } catch {
            Write-ProbeLog "ntfy_proof_alert_failed threshold=$Threshold message=$($_.Exception.Message)"
        }
    }
}

function Get-CandidateMetric {
    param(
        [object]$Candidate,
        [string[]]$Names
    )
    foreach ($Name in $Names) {
        if ($Candidate.PSObject.Properties.Name -notcontains $Name) { continue }
        $Value = $Candidate.$Name
        if ($null -eq $Value) { continue }
        try {
            return [int]$Value
        } catch {
            continue
        }
    }
    return $null
}

function Test-CandidateThresholds {
    param([object]$Candidate)

    $Checks = @(
        @{ Label = "h"; Names = @("initial_h"); Minimum = $MinInitialH },
        @{ Label = "edge"; Names = @("edge_h"); Minimum = $MinEdgeH },
        @{ Label = "bridge"; Names = @("center_bridge_h", "bridge_h"); Minimum = $MinBridgeH },
        @{ Label = "bridge_pressure"; Names = @("center_bridge_pressure", "bridge_pressure"); Minimum = $MinBridgePressure },
        @{ Label = "center"; Names = @("center_h"); Minimum = $MinCenterH },
        @{ Label = "center_pair"; Names = @("center_pair_h"); Minimum = $MinCenterPairH },
        @{ Label = "orbit_conflict"; Names = @("orbit_conflict_score"); Minimum = $MinOrbitConflictScore },
        @{ Label = "orbit_escape_moves"; Names = @("orbit_escape_moves"); Maximum = $MaxOrbitEscapeMoves }
    )

    $Failures = @()
    foreach ($Check in $Checks) {
        if ($Check.ContainsKey("Minimum")) {
            $Minimum = [int]$Check.Minimum
            if ($Minimum -ge 0) {
                $Value = Get-CandidateMetric $Candidate $Check.Names
                if ($null -eq $Value -or $Value -lt $Minimum) {
                    $Actual = if ($null -eq $Value) { "missing" } else { "$Value" }
                    $Failures += "$($Check.Label)=$Actual<$Minimum"
                }
            }
        }
        if ($Check.ContainsKey("Maximum")) {
            $Maximum = [int]$Check.Maximum
            if ($Maximum -lt 0) { continue }
            $Value = Get-CandidateMetric $Candidate $Check.Names
            if ($null -eq $Value -or $Value -gt $Maximum) {
                $Actual = if ($null -eq $Value) { "missing" } else { "$Value" }
                $Failures += "$($Check.Label)=$Actual>$Maximum"
            }
        }
    }
    return [pscustomobject]@{
        passed = ($Failures.Count -eq 0)
        failures = $Failures
    }
}

function Read-MatchingProof {
    param(
        [string]$ProofPath,
        [int]$Depth,
        [string]$Scramble
    )

    if (-not (Test-Path $ProofPath)) {
        return [pscustomobject]@{ reusable = $false; found = $null; proved = $null; reason = "missing" }
    }

    $SawCase = $false
    foreach ($Line in Get-Content $ProofPath -ErrorAction SilentlyContinue) {
        if (-not "$Line".Contains('"name"') -or -not "$Line".Contains('"found"')) { continue }
        try {
            $Obj = "$Line" | ConvertFrom-Json
        } catch {
            continue
        }
        if ($Obj.PSObject.Properties.Name -notcontains "scramble") { continue }
        if ([string]$Obj.scramble -ne $Scramble) { continue }
        $SawCase = $true
        $Found = if ($Obj.PSObject.Properties.Name -contains "found") { $Obj.found } else { $null }
        $Proved = if ($Obj.PSObject.Properties.Name -contains "proved_no_solution_through") { [int]$Obj.proved_no_solution_through } else { $null }
        if ($Found -eq $true) {
            return [pscustomobject]@{ reusable = $true; found = $Found; proved = $Proved; reason = "found_existing_solution" }
        }
        if ($null -ne $Proved -and $Proved -ge $Depth) {
            return [pscustomobject]@{ reusable = $true; found = $Found; proved = $Proved; reason = "proved_existing_depth" }
        }
    }

    $Reason = if ($SawCase) { "matching_case_not_deep_enough" } else { "no_matching_scramble" }
    return [pscustomobject]@{ reusable = $false; found = $null; proved = $null; reason = $Reason }
}

$AnalysisOutput = & node @(
    "tools\analyze_candidate_chunks.mjs",
    "--run-name", $RunName,
    "--top", $Top,
    "--json"
)
if ($LASTEXITCODE -ne 0) {
    throw "candidate analysis failed"
}
$Analysis = ($AnalysisOutput -join "`n") | ConvertFrom-Json

if (-not $Analysis.best -or $Analysis.best.Count -eq 0) {
    throw "No candidate rows found for run: $RunName"
}

$ProbeDepths = if ($TargetOnly) { @($EndDepth) } else { @($StartDepth..$EndDepth) }

Write-ProbeLog "probe_run run=$RunName top=$Top start_rank=$StartRank start_depth=$StartDepth end_depth=$EndDepth target_only=$($TargetOnly.IsPresent) gpu_prefix_depth=$GpuPrefixDepth gpu_prefix_batch=$GpuPrefixBatch gpu_recursive_ida=$GpuRecursiveIda gpu_recursive_depth=$GpuRecursiveDepth gpu_recursive_batch=$GpuRecursiveBatch skip_existing_proofs=$SkipExistingProofs dry_run=$($DryRun.IsPresent)"
Write-ProbeLog "probe_thresholds min_h=$MinInitialH min_edge=$MinEdgeH min_bridge=$MinBridgeH min_bridge_pressure=$MinBridgePressure min_center=$MinCenterH min_center_pair=$MinCenterPairH min_orbit_conflict=$MinOrbitConflictScore max_orbit_escape_moves=$MaxOrbitEscapeMoves"
Write-ProbeLog "probe_input reports=$($Analysis.reports) samples=$($Analysis.samples) rows=$($Analysis.rows)"

$CaseRows = @()
for ($Index = $StartRank - 1; $Index -lt [Math]::Min($Top, $Analysis.best.Count); $Index++) {
    $Candidate = $Analysis.best[$Index]
    $CandidateName = if ($Candidate.name) { [string]$Candidate.name } else { "candidate_$($Candidate.sample)" }
    $BridgeH = Get-CandidateMetric $Candidate @("center_bridge_h", "bridge_h")
    $BridgePressure = Get-CandidateMetric $Candidate @("center_bridge_pressure", "bridge_pressure")
    $CenterPairH = Get-CandidateMetric $Candidate @("center_pair_h")
    $OrbitConflict = Get-CandidateMetric $Candidate @("orbit_conflict_score")
    $OrbitEscapeMoves = Get-CandidateMetric $Candidate @("orbit_escape_moves")
    Write-ProbeLog "candidate rank=$($Index + 1) name=$CandidateName h=$($Candidate.initial_h) edge=$($Candidate.edge_h) bridge=$BridgeH bridge_pressure=$BridgePressure center=$($Candidate.center_h) center_pair=$CenterPairH orbit_conflict=$OrbitConflict orbit_escape_moves=$OrbitEscapeMoves source=$($Candidate.source)"

    $ThresholdResult = Test-CandidateThresholds $Candidate
    if (-not $ThresholdResult.passed) {
        Write-ProbeLog "candidate_skip rank=$($Index + 1) name=$CandidateName reason=threshold failures=$($ThresholdResult.failures -join ',')"
        continue
    }

    foreach ($Depth in $ProbeDepths) {
        $CasePath = "tests\cases\{0}_top{1:D2}_lower{2}.txt" -f $RunName, ($Index + 1), ($Depth + 1)
        $ProofPath = "data\proofs\{0}_top{1:D2}_lower{2}.jsonl" -f $RunName, ($Index + 1), ($Depth + 1)
        $CaseName = "{0}_top{1:D2}_lower{2}" -f $RunName, ($Index + 1), ($Depth + 1)

        if ($SkipExistingProofs) {
            $ExistingProof = Read-MatchingProof $ProofPath $Depth ([string]$Candidate.scramble)
            if ($ExistingProof.reusable) {
                Write-ProbeLog "probe_skip_existing rank=$($Index + 1) depth=$Depth proof=$ProofPath reason=$($ExistingProof.reason) found=$($ExistingProof.found) proved_no_solution_through=$($ExistingProof.proved)"
                $CaseRows += [pscustomobject]@{
                    rank = $Index + 1
                    depth = $Depth
                    exit = 0
                    seconds = 0
                    found = $ExistingProof.found
                    proved_no_solution_through = $ExistingProof.proved
                    case_path = $CasePath
                    proof_path = $ProofPath
                    skipped = $ExistingProof.reason
                }
                if ($ExistingProof.found -eq $true) {
                    Write-ProbeLog "candidate_exact_or_below rank=$($Index + 1) depth=$Depth source=existing_proof stopping_candidate"
                    break
                }
                continue
            } elseif ($ExistingProof.reason -ne "missing") {
                Write-ProbeLog "probe_existing_ignored rank=$($Index + 1) depth=$Depth proof=$ProofPath reason=$($ExistingProof.reason)"
            }
        }

        @(
            "# name|max_depth|expect_depth|expect_no_solution_through|scramble",
            "# generated_from_run=$RunName",
            "# source=$($Candidate.source)",
            "$CaseName|$Depth||$Depth|$($Candidate.scramble)"
        ) | Out-File -FilePath $CasePath -Encoding utf8

        Write-ProbeLog "probe_start rank=$($Index + 1) depth=$Depth case=$CasePath proof=$ProofPath"
        if ($DryRun) {
            Write-ProbeLog "probe_dry_run rank=$($Index + 1) depth=$Depth"
            continue
        }

        $Args = @(
            "--cases", $CasePath,
            "--edge-pdb", $EdgePdb,
            "--jsonl",
            "--proof-out", $ProofPath
        )
        if ($GpuPrefixDepth -gt 0) {
            $Args += @("--gpu-prefix-depth", $GpuPrefixDepth, "--gpu-prefix-batch", $GpuPrefixBatch)
            if ($GpuRecursiveIda) {
                $Args += @(
                    "--gpu-recursive-ida",
                    "--gpu-recursive-depth", $GpuRecursiveDepth,
                    "--gpu-recursive-batch", $GpuRecursiveBatch
                )
            }
        }
        foreach ($BridgePdb in $CenterBridgePdbs) {
            $Args += @("--center-bridge-pdb", $BridgePdb)
        }

        $Started = Get-Date
        $Output = & $VerifyCases @Args 2>&1
        $Exit = $LASTEXITCODE
        $Elapsed = [int]((Get-Date) - $Started).TotalSeconds
        foreach ($Line in $Output) {
            "$Line" | Out-File -FilePath $SummaryPath -Encoding utf8 -Append
        }

        $ProofLine = $Output | Where-Object { "$_".Contains('"name"') -and "$_".Contains('"found"') } | Select-Object -Last 1
        $Found = $null
        $Proved = $null
        if ($ProofLine) {
            $ProofObj = "$ProofLine" | ConvertFrom-Json
            $Found = $ProofObj.found
            if ($ProofObj.PSObject.Properties.Name -contains "proved_no_solution_through") {
                $Proved = $ProofObj.proved_no_solution_through
            }
            Invoke-ProbeProofMilestoneAlert $ProofObj $ProofPath
        }

        Write-ProbeLog "probe_done rank=$($Index + 1) depth=$Depth exit=$Exit seconds=$Elapsed found=$Found proved_no_solution_through=$Proved"
        $CaseRows += [pscustomobject]@{
            rank = $Index + 1
            depth = $Depth
            exit = $Exit
            seconds = $Elapsed
            found = $Found
            proved_no_solution_through = $Proved
            case_path = $CasePath
            proof_path = $ProofPath
        }

        if ($Found -eq $true) {
            Write-ProbeLog "candidate_exact_or_below rank=$($Index + 1) depth=$Depth stopping_candidate"
            break
        }
    }
}

Write-ProbeLog "probe_summary rows=$($CaseRows.Count) log=$SummaryPath"
if ($CaseRows.Count -gt 0) {
    $CaseRows | Format-Table -AutoSize | Out-String | Write-Host
}
