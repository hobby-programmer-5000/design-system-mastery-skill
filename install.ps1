$ErrorActionPreference = "Stop"
$src = Join-Path $PSScriptRoot "design-system-mastery"
$dst = Join-Path $HOME ".gemini\config\skills\design-system-mastery"

New-Item -ItemType Directory -Force -Path (Split-Path $dst -Parent) | Out-Null
if (Test-Path $dst) {
    Remove-Item -Recurse -Force $dst
}
Copy-Item -Recurse -Force $src $dst
Write-Host "Installed design-system-mastery skill to: $dst"
