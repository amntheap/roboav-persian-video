#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PROFILE=standard; MODEL=none; TTS=0; ASSETS=0; YES=0
while [[ $# -gt 0 ]]; do case "$1" in
--profile) PROFILE="$2";shift 2;; --whisper-model) MODEL="$2";shift 2;;
--tts) TTS=1;shift;; --install-assets) ASSETS=1;shift;; --yes) YES=1;shift;; *) echo "Invalid option '$1'";exit 2;; esac;done
case "$PROFILE" in minimal|standard|full);; *) exit 2;; esac
case "$MODEL" in none|tiny|base|small|medium|large-v3);; *) exit 2;; esac
exec > >(tee -a install.log) 2>&1
uname -sm
for tool in python3 ffmpeg ffprobe git;do command -v "$tool" >/dev/null || { echo "Install $tool with your OS package manager (see README)";exit 1; };done
python3 -c 'import sys; assert sys.version_info >= (3,11)'
[[ -x .venv/bin/python ]] || python3 -m venv .venv
PY=.venv/bin/python
if [[ $YES == 0 ]];then read -r -p "Dependencies may take several GB. Continue? [y/N] " answer;[[ "$answer" == y ]] || exit 1;fi
"$PY" -m pip install --upgrade pip
if [[ "$(uname -s)" == Linux ]];then "$PY" -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu;else "$PY" -m pip install torch torchvision torchaudio;fi
"$PY" -m pip install -r requirements-minimal.txt
[[ "$PROFILE" == minimal ]] || "$PY" -m pip install -r requirements.txt
[[ "$PROFILE" != full ]] || "$PY" -m pip install -r requirements-full.txt
[[ "$TTS" == 0 ]] || "$PY" -m pip install -r requirements-tts.txt
[[ "$ASSETS" == 0 ]] || "$PY" scripts/install_assets.py
if [[ "$MODEL" != none ]];then
echo "Model sizes approx tiny 78MB, base 148MB, small 488MB, medium 1.54GB, large-v3 3.1GB"
if [[ $YES == 0 ]];then read -r -p "Download $MODEL? [y/N] " answer;[[ "$answer" == y ]] || exit 1;fi
"$PY" -c 'import sys,whisper;whisper.load_model(sys.argv[1],device="cpu")' "$MODEL"
fi
"$PY" doctor.py --profile "$PROFILE"
