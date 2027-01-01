# Run from the project root on Windows with Python 3.12.
$ErrorActionPreference = "Stop"
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
function Invoke-ProjectPython {
    & $python -X utf8 -m pip @args
    if ($LASTEXITCODE -ne 0) { throw "Python dependency installation failed." }
}
if (-not (Test-Path -LiteralPath $python)) {
    py -3.12 -m venv (Join-Path $PSScriptRoot ".venv")
    if ($LASTEXITCODE -ne 0) { throw "Install Python 3.12 first." }
}
Invoke-ProjectPython install "setuptools==80.9.0" wheel
# WebRTC VAD ships as C source. Use MinGW if already available, otherwise MSVC.
if (Get-Command gcc.exe -ErrorAction SilentlyContinue) {
    $config = [System.IO.Path]::GetTempFileName()
    $previous = $env:DIST_EXTRA_CONFIG
    try {
        "[build]`ncompiler=mingw32`n[build_ext]`ncompiler=mingw32" | Set-Content -LiteralPath $config -Encoding ascii
        $env:DIST_EXTRA_CONFIG = $config
        Invoke-ProjectPython install --no-build-isolation "webrtcvad==2.0.10"
    } finally {
        $env:DIST_EXTRA_CONFIG = $previous
        Remove-Item -LiteralPath $config
    }
}
Invoke-ProjectPython install -r (Join-Path $PSScriptRoot "requirements.txt")
Invoke-ProjectPython check
