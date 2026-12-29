param([ValidateSet("minimal","standard","full")][string]$Profile="standard")
$ErrorActionPreference="Stop";Set-Location $PSScriptRoot
if((git status --porcelain --untracked-files=no)){throw "Commit or stash tracked changes before updating."}
git pull --ff-only; if($LASTEXITCODE -ne 0){throw "Git update failed"}
& .\install.ps1 -Profile $Profile
