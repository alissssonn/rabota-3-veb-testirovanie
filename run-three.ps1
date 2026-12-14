$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $projectPython = '.\.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $projectPython -PathType Leaf)) {
        throw 'Create .venv and install requirements.txt first. See README.md.'
    }
    foreach ($run in 1..3) {
        & $projectPython -m pytest -v "--html=artifacts/run-$run.html" --self-contained-html
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }
    }
} finally {
    Pop-Location
}
