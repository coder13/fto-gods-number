param(
    [int]$InterestingBestH = 14,
    [string]$TopicUrl = "https://ntfy.sh/cailyn-sinclair-notifications",
    [string]$LogGlob = "data\logs\multiday_3050_hillclimb_*.log",
    [string]$StatePath = "data\logs\candidate_watch_state.json",
    [int]$StallMinutes = 30,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Read-WatchState {
    if (-not (Test-Path $StatePath)) {
        return @{
            notified_keys = @()
            best_h_seen = -1
        }
    }
    $Raw = Get-Content -Path $StatePath -Raw
    if ([string]::IsNullOrWhiteSpace($Raw)) {
        return @{
            notified_keys = @()
            best_h_seen = -1
        }
    }
    $Parsed = $Raw | ConvertFrom-Json
    $Keys = @()
    if ($Parsed.PSObject.Properties.Name -contains "notified_keys") {
        $Keys = @($Parsed.notified_keys)
    }
    $Best = -1
    if ($Parsed.PSObject.Properties.Name -contains "best_h_seen") {
        $Best = [int]$Parsed.best_h_seen
    }
    return @{
        notified_keys = $Keys
        best_h_seen = $Best
    }
}

function Write-WatchState {
    param([hashtable]$State)
    $Parent = Split-Path -Parent $StatePath
    if ($Parent) {
        New-Item -ItemType Directory -Force $Parent | Out-Null
    }
    $State | ConvertTo-Json -Depth 5 | Out-File -FilePath $StatePath -Encoding utf8
}

function ConvertTo-Fields {
    param([string]$Line)
    $Fields = @{}
    foreach ($Match in [regex]::Matches($Line, '(\w+)=("[^"]*"|[^\s]+)')) {
        $Key = $Match.Groups[1].Value
        $Value = $Match.Groups[2].Value.Trim('"')
        $Number = 0
        if ([int64]::TryParse($Value, [ref]$Number)) {
            $Fields[$Key] = $Number
        } else {
            $Fields[$Key] = $Value
        }
    }
    return $Fields
}

function Get-FieldInt {
    param(
        [hashtable]$Fields,
        [string[]]$Names,
        [int64]$Fallback = -1
    )
    foreach ($Name in $Names) {
        if ($Fields.ContainsKey($Name)) {
            return [int64]$Fields[$Name]
        }
    }
    return $Fallback
}

function Send-Notification {
    param(
        [string]$Title,
        [string]$Message,
        [string]$Tags = "mag,chart_with_upwards_trend"
    )
    if ($DryRun) {
        Write-Host "DRY RUN: $Title"
        Write-Host $Message
        return $false
    }
    Invoke-RestMethod `
        -Method Post `
        -Uri $TopicUrl `
        -Headers @{ Title = $Title; Tags = $Tags; Priority = "4" } `
        -Body $Message | Out-Null
    return $true
}

function Test-Notified {
    param(
        [hashtable]$State,
        [string]$Key
    )
    return @($State["notified_keys"]) -contains $Key
}

function Add-Notified {
    param(
        [hashtable]$State,
        [string]$Key
    )
    $State["notified_keys"] = @($State["notified_keys"]) + $Key
}

function Get-UnfinishedChunkInfo {
    param([System.IO.FileInfo]$MasterLog)

    $ChunkStarts = Select-String -Path $MasterLog.FullName -Pattern '^chunk_start chunk=(\d+) name=([^\s]+)'
    if (-not $ChunkStarts) {
        return $null
    }

    $LatestStart = $ChunkStarts | Select-Object -Last 1
    $Chunk = [int]$LatestStart.Matches[0].Groups[1].Value
    $ChunkName = $LatestStart.Matches[0].Groups[2].Value

    $ChunkDone = Select-String -Path $MasterLog.FullName -Pattern ("^chunk_done chunk={0}\b" -f $Chunk) | Select-Object -Last 1
    if ($ChunkDone) {
        return $null
    }

    $ChunkLogPath = Join-Path "data\logs" ("{0}.log" -f $ChunkName)
    if (-not (Test-Path $ChunkLogPath)) {
        return $null
    }

    $ChunkLog = Get-Item $ChunkLogPath
    return @{
        chunk = $Chunk
        chunk_name = $ChunkName
        chunk_log = $ChunkLog
    }
}

$State = Read-WatchState
$Logs = Get-ChildItem -Path $LogGlob -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending
if (-not $Logs) {
    Write-Host "No candidate logs found for $LogGlob"
    exit 0
}

$NewestProgress = $null
$NewestLog = $null

foreach ($Log in $Logs | Select-Object -First 20) {
    $ProgressLine = Select-String -Path $Log.FullName -Pattern "candidate_progress" | Select-Object -Last 1
    if ($ProgressLine) {
        $NewestProgress = $ProgressLine.Line
        $NewestLog = $Log
        break
    }
}

if ($NewestProgress) {
    $Fields = ConvertTo-Fields $NewestProgress
    $BestH = [int](Get-FieldInt $Fields @("best_h") -1)
    $Evaluated = [int64](Get-FieldInt $Fields @("evaluated") 0)
    $Total = [int64](Get-FieldInt $Fields @("total") 0)
    $BestEdgeH = [int](Get-FieldInt $Fields @("best_edge_h") -1)
    $BestCenterH = [int](Get-FieldInt $Fields @("best_center_h") -1)
    $BestCenterPairH = [int](Get-FieldInt $Fields @("best_center_pair_h") -1)
    $BestBridgeH = [int](Get-FieldInt $Fields @("best_bridge_h", "best_center_bridge_h") -1)
    $BestVertexH = [int](Get-FieldInt $Fields @("best_vertex_h") -1)
    $LogName = $NewestLog.Name

    if ($BestH -gt [int]$State["best_h_seen"]) {
        $State["best_h_seen"] = $BestH
    }

    if ($BestH -ge $InterestingBestH) {
        $Key = "best_h:${BestH}:${LogName}"
        if (-not (Test-Notified $State $Key)) {
            $Message = @"
FTO candidate search hit best_h=$BestH.

Log: $LogName
Progress: $Evaluated / $Total
Best edge h: $BestEdgeH
Best center h: $BestCenterH
Best center-pair h: $BestCenterPairH
Best bridge h: $BestBridgeH
Best vertex h: $BestVertexH

This is above the current edge-only ceiling of 13 and is worth inspecting.
"@
            if (Send-Notification -Title "FTO candidate best_h=$BestH" -Message $Message) {
                Add-Notified $State $Key
            }
        }
    }

    Write-Host "Latest candidate progress: best_h=$BestH evaluated=$Evaluated/$Total log=$LogName"
}

$MasterLogs = $Logs | Where-Object { $_.Name -match '^multiday_3050_hillclimb_\d{8}_\d{6}\.log$' }
foreach ($Log in $MasterLogs | Select-Object -First 5) {
    $Tail = Get-Content -Path $Log.FullName -Tail 80
    foreach ($Line in $Tail) {
        if ($Line -match 'failed=([1-9]\d*)') {
            $Key = "manifest_failed:$($Log.Name):$Line"
            if (-not (Test-Notified $State $Key)) {
                if (Send-Notification `
                    -Title "FTO manifest failure" `
                    -Tags "warning,rotating_light" `
                    -Message "Manifest failure detected in $($Log.Name):`n$Line") {
                    Add-Notified $State $Key
                }
            }
        }
        if ($Line -match '^chunk_done chunk=(\d+)') {
            $Chunk = $Matches[1]
            $Key = "chunk_done:$($Log.Name):$Chunk"
            if (-not (Test-Notified $State $Key) -and ([int]$Chunk % 25 -eq 0)) {
                if (Send-Notification `
                    -Title "FTO chunk $Chunk complete" `
                    -Tags "white_check_mark,chart_with_upwards_trend" `
                    -Message "Chunk $Chunk completed for $($Log.Name). Latest best_h_seen=$($State["best_h_seen"]).") {
                    Add-Notified $State $Key
                }
            }
        }
    }
}

$LatestMaster = $MasterLogs | Select-Object -First 1
if ($LatestMaster) {
    $UnfinishedChunk = Get-UnfinishedChunkInfo $LatestMaster
    if ($UnfinishedChunk) {
        $LastWriteTime = $UnfinishedChunk["chunk_log"].LastWriteTime
        $Age = (Get-Date) - $LastWriteTime
        if ($Age.TotalMinutes -ge $StallMinutes) {
            $Key = "stalled_chunk:$($LatestMaster.Name):$($UnfinishedChunk["chunk"])"
            if (-not (Test-Notified $State $Key)) {
                $Message = @"
FTO candidate runner appears stalled or stopped.

Run: $($LatestMaster.BaseName)
Chunk: $($UnfinishedChunk["chunk"])
Chunk log: $($UnfinishedChunk["chunk_log"].Name)
Last update: $($LastWriteTime.ToString("o"))
Idle minutes: $([int][Math]::Floor($Age.TotalMinutes))

The master log shows chunk_start for this chunk but no matching chunk_done yet.
"@
                if (Send-Notification `
                    -Title "FTO candidate runner stalled" `
                    -Tags "warning,computer" `
                    -Message $Message) {
                    Add-Notified $State $Key
                }
            }
            Write-Host "Runner stall detected: chunk=$($UnfinishedChunk["chunk"]) idle_minutes=$([int][Math]::Floor($Age.TotalMinutes)) log=$($UnfinishedChunk["chunk_log"].Name)"
        }
    }
}

Write-WatchState $State
