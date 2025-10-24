param(
  [string] $BindHost = "127.0.0.1",
  [int] $Port = 8000,
  [switch] $NoReload,
  [switch] $LightweightNLP
)

$ErrorActionPreference = "Stop"

# Resolve important paths
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$backendPath = Join-Path $repoRoot "backend"

# Set Python path so `app` package can be imported
$env:PYTHONPATH = $backendPath

# Enable lightweight NLP by default for reliable Windows dev unless explicitly disabled
if ($LightweightNLP -or -not $env:LIGHTWEIGHT_NLP) { $env:LIGHTWEIGHT_NLP = "1" }

# Optional: suppress HF symlink warning on Windows
if (-not $env:HF_HUB_DISABLE_SYMLINKS_WARNING) { $env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1" }

# Compose uvicorn args
$reloadArg = if ($NoReload) { @() } else { @("--reload") }
$uvicornArgs = @(
  "--app-dir", $backendPath,
  "app.main:app",
  "--host", $BindHost,
  "--port", $Port
) + $reloadArg

Write-Host "Starting DPR backend with Uvicorn..." -ForegroundColor Cyan
Write-Host "  Repo:       $repoRoot"
Write-Host "  Backend:    $backendPath"
Write-Host "  Host:Port:  $BindHost`:$Port"
Write-Host "  Reload:     $(-not $NoReload.IsPresent)"

# Ensure we're running from repo root for predictable relative paths
Set-Location $repoRoot

# Launch server
python -m uvicorn @uvicornArgs
