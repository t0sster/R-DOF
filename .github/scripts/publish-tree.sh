#!/usr/bin/env bash
# Build the public tree without checking out dev or touching the working index.
set -euo pipefail

tmp=$(mktemp -d)
trap 'rm -f -- "$tmp/index" "$tmp/index.lock"; rmdir "$tmp"' EXIT
export GIT_INDEX_FILE="$tmp/index"
git read-tree "$1"
git ls-files -z -- ':(glob,icase)**/*.md' ':(top,exclude,literal)README.md' |
  git update-index --force-remove -z --stdin
git write-tree
