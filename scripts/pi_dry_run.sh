#!/usr/bin/env bash
set -euo pipefail

python -m drone_train.pi.agent --config configs/hover.yaml --dry-run --camera-url "${1:-http://192.168.4.1:81/stream}"
