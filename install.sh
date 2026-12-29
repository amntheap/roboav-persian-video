#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PROFILE=standard; MODEL=none; PYTHON="${PYTHON:-python3}"; ARGS=(); ASSETS=0; YES=0
while [[ $# -gt 0 ]]; do case "$1" in
--profile) PROFILE="$2";shift 2;; --whisper-model) MODEL="$2";shift 2;;
--tts|--install-missing) ARGS+=("$1");shift;; --install-assets) ASSETS=1;shift;; --yes) YES=1;ARGS+=("$1");shift;; *) echo "Invalid option '$1'";exit 2;; esac;done
"$PYTHON" scripts/dependencies.py --profile "$PROFILE" --whisper-model "$MODEL" "${ARGS[@]}"
if [[ $ASSETS == 1 ]]; then
  if [[ $YES == 0 ]]; then read -r -p "Download missing official font/language assets? [y/N] " answer;[[ "$answer" == y ]] || exit 1;fi
  "$PYTHON" scripts/install_assets.py
fi
"$PYTHON" doctor.py --profile "$PROFILE"
