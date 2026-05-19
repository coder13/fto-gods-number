param(
    [string]$OutDir = "out\vm_handoff",
    [string]$ArchivePath = "out\fto_vm_handoff.zip",
    [switch]$NoArchive
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Stage = Join-Path $Root $OutDir
$ArchiveFull = Join-Path $Root $ArchivePath

$Required = @(
    "data\edge_full_3050.pdb",
    "data\edge_full_3050.pdb.meta.txt",
    "tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.txt",
    "tests\cases\lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt",
    "data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl",
    "data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.branches.jsonl",
    "data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.checkpoint.jsonl",
    "data\proofs\lower_bound_gpu_beam_3050_20260505_183244_top01_lower21.jsonl.metrics.jsonl"
)

$BridgeNames = @(
    "center_bridge_o0_m1_c0",
    "center_bridge_o0_m1_c1",
    "center_bridge_o0_m1_c2",
    "center_bridge_o0_m1_c3",
    "center_bridge_o1_m0_c0",
    "center_bridge_o1_m0_c1",
    "center_bridge_o1_m0_c2",
    "center_bridge_o1_m0_c3"
)
foreach ($Name in $BridgeNames) {
    $Required += "data\bridges\$Name.pdb"
    $Required += "data\bridges\$Name.pdb.meta.txt"
}

$Missing = @()
foreach ($Rel in $Required) {
    if (-not (Test-Path (Join-Path $Root $Rel))) {
        $Missing += $Rel
    }
}
if ($Missing.Count -gt 0) {
    throw "Missing required VM artifact(s): $($Missing -join ', ')"
}

if (Test-Path $Stage) {
    Remove-Item -LiteralPath $Stage -Recurse -Force
}
New-Item -ItemType Directory -Path $Stage | Out-Null

$Copied = @()
foreach ($Rel in $Required) {
    $Source = Join-Path $Root $Rel
    $Dest = Join-Path $Stage $Rel
    New-Item -ItemType Directory -Path (Split-Path $Dest -Parent) -Force | Out-Null
    Copy-Item -LiteralPath $Source -Destination $Dest
    $Copied += $Rel
}

$HashPath = Join-Path $Stage "VM_ARTIFACTS.sha256"
@(
    "# SHA256 hashes for VM handoff artifacts"
    "# Generated: $(Get-Date -Format o)"
) | Set-Content -Path $HashPath -Encoding utf8
foreach ($Rel in $Copied) {
    $Path = Join-Path $Stage $Rel
    $Hash = Get-FileHash -Algorithm SHA256 -LiteralPath $Path
    "$($Hash.Hash.ToLowerInvariant())  $($Rel -replace '\\','/')" |
        Add-Content -Path $HashPath -Encoding utf8
}

$ReadmePath = Join-Path $Stage "README_VM_HANDOFF.md"
$Readme = @'
# FTO VM Handoff Bundle

Unpack this archive at the repository root on the GPU VM after cloning the repo.

```bash
unzip fto_vm_handoff.zip -d fto-gods-number
cd fto-gods-number
sha256sum -c VM_ARTIFACTS.sha256
./build-linux/fto_handoff_manifest --root . --verify --out data/handoff_manifest.txt
```

Primary benchmark command without PowerShell:

```bash
./build-linux/fto_verify_cases --cases tests/cases/lower_bound_gpu_beam_3050_20260505_183244_top01_lower22.txt \
  --jsonl --proof-out data/benchmarks/vm_lower22_p5_d12_4surv_legacy.proof.jsonl \
  --start-depth 21 --assume-no-solution-through 20 \
  --gpu-prefix-depth 5 --gpu-prefix-batch 262144 \
  --gpu-recursive-ida --gpu-recursive-depth 12 --gpu-recursive-batch 262144 \
  --gpu-legacy-heuristic --max-active-survivors 4
```

RTX 3050 comparison target:

```text
bounded lower22 p5/d12 legacy auto checkpoint: 64.2s wall, 51.7s case
```
'@
$Readme | Set-Content -Path $ReadmePath -Encoding utf8

if (-not $NoArchive) {
    if (Test-Path $ArchiveFull) {
        Remove-Item -LiteralPath $ArchiveFull -Force
    }
    New-Item -ItemType Directory -Path (Split-Path $ArchiveFull -Parent) -Force | Out-Null
    Compress-Archive -Path (Join-Path $Stage "*") -DestinationPath $ArchiveFull -CompressionLevel Optimal
}

$TotalBytes = (Get-ChildItem -LiteralPath $Stage -Recurse -File | Measure-Object -Property Length -Sum).Sum
[pscustomobject]@{
    stage = $Stage
    archive = if ($NoArchive) { $null } else { $ArchiveFull }
    files = $Copied.Count + 2
    bytes = $TotalBytes
    gib = [math]::Round($TotalBytes / 1GB, 3)
} | Format-List
