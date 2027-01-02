@echo off
setlocal

if "%BUILD_DIR%"=="" set BUILD_DIR=build
if "%FTO_RELEASE_VERSION%"=="" set FTO_RELEASE_VERSION=0.1.0
set CUDA_ARCH=native
if not "%~1"=="" set CUDA_ARCH=%~1

where cl >nul 2>nul
if errorlevel 1 (
  if exist "%ProgramFiles%\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat" (
    call "%ProgramFiles%\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64
  ) else if exist "%ProgramFiles%\Microsoft Visual Studio\2022\Community\Common7\Tools\VsDevCmd.bat" (
    call "%ProgramFiles%\Microsoft Visual Studio\2022\Community\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64
  ) else if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\VsDevCmd.bat" (
    call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64
  )
)

cmake -S . -B %BUILD_DIR% -G "NMake Makefiles" -DCMAKE_BUILD_TYPE=Release -DFTO_CUDA_ARCHITECTURES=%CUDA_ARCH% -DFTO_RELEASE_VERSION=%FTO_RELEASE_VERSION%
if errorlevel 1 exit /b %errorlevel%

cmake --build %BUILD_DIR% --config Release
if errorlevel 1 exit /b %errorlevel%

echo.
echo Built FTO client app.
echo Run build\fto_client_app.exe to open the worker UI.
