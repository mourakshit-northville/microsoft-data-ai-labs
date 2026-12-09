# Fetch linked community demos for local evaluation.
# The original projects remain on their authors' GitHub repositories.
[CmdletBinding()]
param(
    [ValidateSet('all', 'capacity', 'copilot')]
    [string]$Demo = 'all'
)

$ErrorActionPreference = 'Stop'
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw 'Git is required. Install Git and rerun this command.'
}

$destinationRoot = Join-Path $PSScriptRoot '_upstream'
New-Item -ItemType Directory -Path $destinationRoot -Force | Out-Null

$projects = @(
    @{ Name = 'fabric-iq-capacity-monitor'; Category = 'capacity'; Url = 'https://github.com/liamhowlett/fabric-iq-capacity-monitor.git' },
    @{ Name = 'fabric-iq-copilot-demo'; Category = 'copilot'; Url = 'https://github.com/liamhowlett/fabric-iq-copilot-demo.git' }
)

foreach ($project in $projects) {
    if ($Demo -ne 'all' -and $Demo -ne $project.Category) { continue }

    $target = Join-Path $destinationRoot $project.Name
    if (Test-Path $target) {
        Write-Host "Skipping existing folder: $target"
        Write-Host "To review updates: git -C `"$target`" fetch; then inspect changes before pulling."
        continue
    }

    Write-Host "Cloning external project by original author: $($project.Url)"
    & git clone --depth 1 $project.Url $target
    if ($LASTEXITCODE -ne 0) {
        throw "Git clone failed for $($project.Name)."
    }
}

Write-Host 'No Fabric deployment was performed. Read the source licenses, prerequisites and guides before using these demos.'
