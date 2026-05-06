param(
    [Parameter(Mandatory = $true)]
    [string]$NtfyTopic,
    [string]$NtfyServer = "https://ntfy.sh",
    [string]$RunName = "",
    [int[]]$Threshold = @(14, 15),
    [int]$PollSeconds = 30,
    [string]$StatePath = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if ($PollSeconds -lt 1) { throw "-PollSeconds must be positive" }
$Thresholds = @($Threshold | Sort-Object -Unique)
foreach ($Value in $Thresholds) {
    if ($Value -lt 0) { throw "-Threshold values must be nonnegative" }
}
if ([string]::IsNullOrWhiteSpace($StatePath)) {
    $Slug = if ([string]::IsNullOrWhiteSpace($RunName)) { "latest" } else { $RunName }
    $StatePath = "data\logs\ntfy_proof_${Slug}.json"
}

function Get-AlertUri {
    if ($NtfyTopic -match '^https?://') { return $NtfyTopic }
    return (($NtfyServer.TrimEnd('/')) + "/" + $NtfyTopic.TrimStart('/'))
}

function Read-AlertState {
    $State = @{}
    if (Test-Path $StatePath) {
        try {
            $Json = Get-Content $StatePath -Raw | ConvertFrom-Json
            foreach ($Property in $Json.PSObject.Properties) {
                $State[$Property.Name] = [bool]$Property.Value
            }
        } catch {
            Write-Host "state_warning message=$($_.Exception.Message)"
        }
    }
    return $State
}

function Write-AlertState {
    param([hashtable]$State)
    $Parent = Split-Path -Parent $StatePath
    if (-not [string]::IsNullOrWhiteSpace($Parent)) {
        New-Item -ItemType Directory -Force $Parent | Out-Null
    }
    $State | ConvertTo-Json -Compress | Out-File -FilePath $StatePath -Encoding utf8
}

function Get-ProofFiles {
    $Pattern = if ([string]::IsNullOrWhiteSpace($RunName)) {
        "*.jsonl"
    } else {
        "${RunName}*.jsonl"
    }
    Get-ChildItem data\proofs -Filter $Pattern -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending
}

function Invoke-ProofScan {
    $State = Read-AlertState
    $Hits = @{}
    foreach ($Proof in Get-ProofFiles) {
        foreach ($Line in Get-Content $Proof.FullName -ErrorAction SilentlyContinue) {
            if (-not "$Line".Contains("proved_no_solution_through")) { continue }
            try {
                $Obj = "$Line" | ConvertFrom-Json
            } catch {
                continue
            }
            if ($Obj.PSObject.Properties.Name -notcontains "proved_no_solution_through") { continue }
            $Proved = [int]$Obj.proved_no_solution_through
            foreach ($Value in $Thresholds) {
                $Key = "$Value"
                if ($Proved -lt $Value -or $Hits.ContainsKey($Key)) { continue }
                $Hits[$Key] = [pscustomobject]@{
                    threshold = $Value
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

    foreach ($Value in $Thresholds) {
        $Key = "$Value"
        if ($State.ContainsKey($Key) -or -not $Hits.ContainsKey($Key)) { continue }
        $Hit = $Hits[$Key]
        $Message = "FTO proof milestone: run=$RunName proved no solution through $($Hit.proved), so $($Hit.name) has lower bound >= $($Hit.lower_bound). initial_h=$($Hit.initial_h) nodes=$($Hit.nodes) time_ms=$($Hit.time_ms) proof=$($Hit.proof)"
        try {
            Invoke-RestMethod -Uri (Get-AlertUri) -Method Post -Body $Message -Headers @{
                Title = "FTO LB >= $($Hit.lower_bound)"
                Tags = "white_check_mark"
            } | Out-Null
            Write-Host "ntfy_proof_alert_sent proved_no_solution_through=$($Hit.proved) lower_bound=$($Hit.lower_bound) proof=$($Hit.proof)"
            $State[$Key] = $true
            Write-AlertState $State
        } catch {
            Write-Host "ntfy_proof_alert_failed threshold=$Value message=$($_.Exception.Message)"
        }
    }
}

Write-Host "ntfy_proof_watch_start run=$RunName topic=$NtfyTopic thresholds=$($Thresholds -join ',') state=$StatePath"
while ($true) {
    Invoke-ProofScan
    Start-Sleep -Seconds $PollSeconds
}
