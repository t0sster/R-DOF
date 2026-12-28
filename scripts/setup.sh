#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

usage() {
    echo 'Usage: bash scripts/setup.sh [cu128|cpu] [--shared] [--dry-run]'
}
backend=cu128
case ${1:-} in
    cpu|cu128) backend=$1; shift ;;
    -h|--help) usage; exit 0 ;;
esac
args=(--locked --extra "$backend")
dry_run=false
for option in "$@"; do
    case "$option" in
        --shared) args+=(--extra hub --extra tracking) ;;
        --dry-run) args+=(--dry-run); dry_run=true ;;
        *) usage >&2; exit 2 ;;
    esac
done

command -v uv >/dev/null || { echo 'Install uv first: https://docs.astral.sh/uv/' >&2; exit 1; }
uv sync "${args[@]}"
if [[ $dry_run == false ]]; then
    uv run --no-sync python scripts/check_env.py "$backend"
fi
