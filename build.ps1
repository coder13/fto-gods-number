param(
    [string]$CudaArch = $(if ($env:FTO_CUDA_ARCHITECTURES) { $env:FTO_CUDA_ARCHITECTURES } else { "86" })
)

$ErrorActionPreference = "Stop"

$cmake = (Get-Command cmake -ErrorAction SilentlyContinue).Source
if (-not $cmake) {
    $candidate = "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
    if (Test-Path -LiteralPath $candidate) {
        $cmake = $candidate
    }
}

if (-not $cmake) {
    throw "Could not find cmake.exe. Install CMake or Visual Studio's CMake component."
}

$vcvars = "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat"
if (-not (Test-Path -LiteralPath $vcvars)) {
    throw "Could not find vcvars64.bat at $vcvars"
}

$configure = "call `"$vcvars`" >nul && `"$cmake`" -S . -B build -G `"NMake Makefiles`" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=cl.exe -DCMAKE_CUDA_HOST_COMPILER=cl.exe -DFTO_CUDA_ARCHITECTURES=$CudaArch"
$build = "call `"$vcvars`" >nul && `"$cmake`" --build build"

cmd.exe /s /c $configure
if ($LASTEXITCODE -ne 0) { throw "CMake configure failed with exit code $LASTEXITCODE" }

cmd.exe /s /c $build
if ($LASTEXITCODE -ne 0) { throw "CMake build failed with exit code $LASTEXITCODE" }
