#!/bin/sh
# Build bsh and install it for this user, as ~/.local/bin/bsh or in the directory given.
set -eu
dir=${1:-$HOME/.local/bin}
mkdir -p "$dir"
dir=$(cd "$dir" && pwd)
cd "$(dirname "$0")"
new="$dir/.bsh.$$"
trap 'rm -f "$new"' EXIT
blood build bsh.main --release -o "$new"
# It must run before it replaces one that does.
[ "$("$new" -c 'echo works')" = works ]
# A shell that is running keeps the old file.
mv -f "$new" "$dir/bsh"
echo "installed $dir/bsh"
case ":$PATH:" in *":$dir:"*) ;; *) echo "$dir is not in PATH, so add it to start this as bsh" ;; esac
