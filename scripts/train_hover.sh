#!/usr/bin/env bash
set -euo pipefail

python -m drone_train.train --config configs/hover.yaml --steps "${1:-1000000}" --out runs/hover_ppo
