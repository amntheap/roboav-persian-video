[CmdletBinding()]
param([ValidateSet("minimal","standard","full")] [string]$Profile="standard",
 [ValidateSet("none","tiny","base","small","medium","large-v3","turbo")] [string]$WhisperModel="none",
 [string]$Python="python",[switch]$TTS,[switch]$InstallMissing,[switch]$InstallAssets,[switch]$Yes)
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$argv=@("scripts/dependencies.py","--profile",$Profile,"--whisper-model",$WhisperModel)
if($TTS){$argv+="--tts"};if($InstallMissing){$argv+="--install-missing"};if($Yes){$argv+="--yes"}
& $Python @argv
if($LASTEXITCODE -ne 0){throw "Check inventory; no changes to existing packages were authorized."}
if($InstallAssets){
 if(!$Yes -and (Read-Host "Download missing official font/language assets? [y/N]") -ne "y"){throw "Cancelled"}
 & $Python scripts/install_assets.py; if($LASTEXITCODE -ne 0){throw "Asset setup failed"}
}
& $Python doctor.py --profile $Profile
exit $LASTEXITCODE
