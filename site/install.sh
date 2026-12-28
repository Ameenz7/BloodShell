#!/bin/sh
# Download the newest release of bsh and install it for this user:
#   curl -fsSL https://ameenz7.github.io/BloodShell/install.sh | sh
# The program goes to ~/.local/bin, the guides and examples to ~/.local/share/bloodshell.
set -eu
url=https://github.com/Ameenz7/BloodShell/releases/latest/download
file=bloodshell-linux-x86_64.tar.gz

# Called on the last line, so that a download of this script that was cut off does nothing.
main() {
    if [ "$(uname -sm)" != 'Linux x86_64' ]; then
        echo "bsh has no download for $(uname -sm), only for Linux on 64-bit Intel and AMD" >&2
        exit 1
    fi
    share="${XDG_DATA_HOME:-$HOME/.local/share}"
    mkdir -p "$share"
    tmp=$(mktemp -d "$share/.bloodshell.XXXXXX")
    trap 'rm -rf "$tmp"' EXIT
    echo 'Downloading bsh...'
    curl -fsSL -o "$tmp/$file" "$url/$file"
    curl -fsSL -o "$tmp/$file.sha256" "$url/$file.sha256"
    (cd "$tmp" && sha256sum -c "$file.sha256" >/dev/null)
    tar -xzf "$tmp/$file" -C "$tmp"
    rm -rf "$share/bloodshell"
    mv "$tmp/bloodshell" "$share/bloodshell"
    "$share/bloodshell/install.sh" </dev/null
}
main
