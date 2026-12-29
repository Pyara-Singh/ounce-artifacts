#!/usr/bin/env bash
# The three reproduction checks against the ounce-core v1.3.0 download. Needs bash, git, curl, tar and python3 with venv;
# Linux x86-64 or arm64, or macOS on Apple Silicon. Each check ends MATCH, DIFFERENT or COULD NOT RUN.
set -eu
d=$(mktemp -d)
git clone -q https://github.com/hffgzktbcc-blip/ounce-core.git "$d/ounce-core"
cd "$d/ounce-core"
git checkout -q 3368938b5a8776ae31f6ba7b77ed4680545a56ba
for c in paper sgp4 tcc; do bash scripts/reproduce.sh "$c"; done
