param(
    [switch]$Gpu,
    [switch]$Validate,
    [int]$MaxDepth = -1
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$BridgeTool = Join-Path $Root "build\fto_center_bridge_pdb.exe"
$Manifest = Join-Path $Root "build\fto_handoff_manifest.exe"

foreach ($Exe in @($BridgeTool, $Manifest)) {
    if (-not (Test-Path $Exe)) {
        throw "Missing executable: $Exe. Run .\build.ps1 first."
    }
}

New-Item -ItemType Directory -Force data\bridges, data\logs | Out-Null

$Stamp = Get-Date -Format yyyyMMdd_HHmmss
$LogPath = "data\logs\center_bridge_set_$Stamp.log"

function Write-RunLog {
    param([string]$Line)
    Write-Host $Line
    $Line | Out-File -FilePath $LogPath -Encoding utf8 -Append
}

function Invoke-Logged {
    param([scriptblock]$Command)
    & $Command | ForEach-Object {
        Write-Host $_
        $_ | Out-File -FilePath $LogPath -Encoding utf8 -Append
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE"
    }
}

$Generated = @()
Write-RunLog "center_bridge_set started=$(Get-Date -Format o) gpu=$($Gpu.IsPresent) validate=$($Validate.IsPresent) max_depth=$MaxDepth"

foreach ($FullOrbit in @(0, 1)) {
    $MaskOrbit = 1 - $FullOrbit
    foreach ($MaskColor in @(0, 1, 2, 3)) {
        $Out = "data\bridges\center_bridge_o${FullOrbit}_m${MaskOrbit}_c${MaskColor}.pdb"
        $ProjectionLog = "data\logs\center_bridge_o${FullOrbit}_m${MaskOrbit}_c${MaskColor}_$Stamp.log"
        $ToolArgs = @(
            "--full-orbit", $FullOrbit,
            "--mask-orbit", $MaskOrbit,
            "--mask-color", $MaskColor,
            "--out", $Out,
            "--progress",
            "--progress-log", $ProjectionLog
        )
        if ($Gpu) { $ToolArgs += "--gpu" }
        if ($Validate) { $ToolArgs += "--validate" }
        if ($MaxDepth -ge 0) { $ToolArgs += @("--max-depth", $MaxDepth) }

        Write-RunLog "center_bridge_start full_orbit=$FullOrbit mask_orbit=$MaskOrbit mask_color=$MaskColor out=$Out"
        Invoke-Logged { & $BridgeTool @ToolArgs }
        $Generated += $Out
        Write-RunLog "center_bridge_done out=$Out"
    }
}

Invoke-Logged { & $Manifest --root . --verify --out data\handoff_manifest.txt }
Write-RunLog "center_bridge_set finished=$(Get-Date -Format o) generated=$($Generated -join ',')"
