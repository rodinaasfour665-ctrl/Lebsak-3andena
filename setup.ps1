[CmdletBinding()]
param([switch]$CheckOnly, [switch]$InstallDependencies, [switch]$SkipArtifacts)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$projectRoot = $PSScriptRoot
$environmentPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$createdEnvironment = $false
function Assert-NativeSuccess([string]$operation) {
    if ($LASTEXITCODE -ne 0) { throw "$operation failed (exit $LASTEXITCODE). See output above." }
}
function Test-PythonCompatibility([string]$executable, [string[]]$prefixArguments = @()) {
    & $executable @prefixArguments -c "import sys,struct; assert sys.version_info[:2]==(3,13), 'Python 3.13 is required'; assert struct.calcsize('P')==8, '64-bit Python is required'; print(sys.version)"
    Assert-NativeSuccess 'Python compatibility check'
}
Push-Location -LiteralPath $projectRoot
try {
    if (-not (Test-Path -LiteralPath $environmentPython)) {
        if ($CheckOnly) { throw 'No local .venv found. Run setup.ps1 without -CheckOnly to create it.' }
        if (Test-Path -LiteralPath (Join-Path $projectRoot '.venv')) { throw 'An existing incomplete .venv was found; it will not be overwritten. Inspect it manually.' }
        if (Get-Command py -ErrorAction SilentlyContinue) {
            Test-PythonCompatibility 'py' @('-3.13')
            & py -3.13 -m venv (Join-Path $projectRoot '.venv')
        } else {
            Test-PythonCompatibility 'python'
            & python -m venv (Join-Path $projectRoot '.venv')
        }
        Assert-NativeSuccess 'Virtual environment creation'
        $createdEnvironment = $true
    }
    Test-PythonCompatibility $environmentPython
    if ($CheckOnly -and $InstallDependencies) { throw '-CheckOnly cannot install dependencies.' }
    if (-not $CheckOnly -and ($createdEnvironment -or $InstallDependencies)) {
        # Install the exact CPU builds from the official CPU index, not CUDA substitutes.
        & $environmentPython -m pip install 'torch==2.11.0+cpu' 'torchvision==0.26.0+cpu' --index-url https://download.pytorch.org/whl/cpu
        Assert-NativeSuccess 'Pinned CPU PyTorch installation'
        & $environmentPython -m pip install -r (Join-Path $projectRoot 'requirements-local-lock.txt') --extra-index-url https://download.pytorch.org/whl/cpu
        Assert-NativeSuccess 'Verified dependency installation'
    } else { Write-Host 'Preserving the existing environment; no dependencies installed or upgraded.' }
    & $environmentPython (Join-Path $projectRoot 'scripts\verify_environment.py')
    Assert-NativeSuccess 'Locked dependency verification'
    & $environmentPython -m pip check
    Assert-NativeSuccess 'pip dependency check'
    if (-not $SkipArtifacts) {
        & $environmentPython (Join-Path $projectRoot 'scripts\check_runtime.py') --profile all --hashes
        Assert-NativeSuccess 'Authorized runtime asset verification (missing files are never downloaded automatically)'
    } else { Write-Warning 'Runtime assets were not checked. This does not establish inference readiness.' }
    Write-Host 'Checks complete. Launch with run_app.bat after authorized runtime assets are installed.'
} finally { Pop-Location }
