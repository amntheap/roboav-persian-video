[CmdletBinding()]
param([ValidateSet("minimal","standard","full")] [string]$Profile="standard",
 [ValidateSet("none","tiny","base","small","medium","large-v3")] [string]$WhisperModel="none",
 [switch]$TTS,[switch]$InstallSystemTools,[switch]$InstallAssets,[switch]$Yes)
$ErrorActionPreference="Stop"
$Root=$PSScriptRoot; Set-Location $Root
$Log=Join-Path $Root "install.log"
Start-Transcript -Path $Log -Append | Out-Null
function Exec([string]$exe,[string[]]$argv) {
 & $exe @argv; if($LASTEXITCODE -ne 0){throw "$exe failed ($LASTEXITCODE)"}
}
try {
 Write-Host "OS: $([System.Environment]::OSVersion) Architecture: $env:PROCESSOR_ARCHITECTURE"
 foreach($pair in @(@("python","Python.Python.3.11"),@("ffmpeg","Gyan.FFmpeg"),@("git","Git.Git"))) {
  if(!(Get-Command $pair[0] -ErrorAction SilentlyContinue)){
    if(!$InstallSystemTools){throw "Missing $($pair[0]); rerun with -InstallSystemTools or install manually."}
    Exec "winget" @("install","--id",$pair[1],"-e","--accept-source-agreements","--accept-package-agreements")
  }
 }
 if($Profile -ne "minimal" -and !(Get-Command tesseract -ErrorAction SilentlyContinue)){
   if($InstallSystemTools){Exec "winget" @("install","--id","UB-Mannheim.TesseractOCR","-e","--accept-source-agreements","--accept-package-agreements")}
   else{Write-Warning "Install Tesseract separately or use -InstallSystemTools."}
 }
 if(!(Test-Path .venv\Scripts\python.exe)){Exec "python" @("-m","venv",".venv")}
 $Python=Join-Path $Root ".venv\Scripts\python.exe"
 if(! $Yes){Write-Host "Python/Whisper libraries (including CPU PyTorch) may download several GB. Continue? [y/N]";if((Read-Host) -ne "y"){throw "Cancelled"}}
 Exec $Python @("-m","pip","install","--upgrade","pip")
 # Portable reproducible CPU default; existing compatible environment preserved.
 Exec $Python @("-m","pip","install","torch","torchvision","torchaudio","--index-url","https://download.pytorch.org/whl/cpu")
 Exec $Python @("-m","pip","install","-r","requirements-minimal.txt")
 if($Profile -ne "minimal"){Exec $Python @("-m","pip","install","-r","requirements.txt")}
 if($Profile -eq "full"){Exec $Python @("-m","pip","install","-r","requirements-full.txt")}
 if($TTS){Exec $Python @("-m","pip","install","-r","requirements-tts.txt")}
 if($InstallAssets){Exec $Python @("scripts/install_assets.py")}
 if($WhisperModel -ne "none"){
  Write-Host "Model approximate download: tiny 78MB, base 148MB, small 488MB, medium 1.54GB, large-v3 3.1GB."
  if(!$Yes -and (Read-Host "Download $WhisperModel? [y/N]") -ne "y"){throw "Cancelled model download"}
  Exec $Python @("-c","import sys,whisper; whisper.load_model(sys.argv[1],device='cpu')",$WhisperModel)
 }
 Exec $Python @("doctor.py","--profile",$Profile)
} finally { Stop-Transcript | Out-Null }
