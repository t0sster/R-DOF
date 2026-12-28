#!/usr/bin/env bash
set -euo pipefail

version=0.9.16
root=${CARLA_ROOT:-"$HOME/.local/opt/carla-$version"}
archive="$root.tar.gz"
url="https://downloads.carlasim.com/Linux/CARLA_$version.tar.gz"

install_server() {
    if [[ -x "$root/CarlaUE4.sh" ]]; then
        echo "Already installed in $root"
        return
    fi
    if [[ -e "$root" || -L "$root" ]]; then
        echo "Refusing to overwrite $root. Choose an unused CARLA_ROOT." >&2
        exit 1
    fi
    mkdir -p -- "$(dirname "$root")"
    if [[ ! -f "$archive" ]]; then
        curl --fail --location --proto '=https' --retry 4 --continue-at - \
            --output "$archive.part" "$url"
        mv -- "$archive.part" "$archive"
    fi

    # Extract beside the final path so an interrupted install never looks complete.
    stage=$(mktemp -d "$root.tmp.XXXXXXXX")
    trap 'rm -rf -- "$stage"' EXIT
    tar --extract --file "$archive" --directory "$stage" --no-same-owner
    if [[ ! -x "$stage/CarlaUE4.sh" ]]; then
        echo 'Missing executable CarlaUE4.sh in the release archive' >&2
        exit 1
    fi
    mv -T -- "$stage" "$root"
    trap - EXIT
    echo "Installed in $root. Cached archive: $archive"
}

case ${1:-} in
    install) install_server ;;
    start)
        shift
        if [[ ! -x "$root/CarlaUE4.sh" ]]; then
            echo "Missing $root/CarlaUE4.sh. Run the install command first." >&2
            exit 1
        fi
        cd "$root"
        exec ./CarlaUE4.sh -RenderOffScreen -nosound "$@"
        ;;
    check)
        cd "$(dirname "$0")/.."
        exec uv run --no-sync python scripts/check_env.py server
        ;;
    *) echo 'Usage: bash scripts/carla.sh install | start [Unreal options] | check' >&2; exit 2 ;;
esac
