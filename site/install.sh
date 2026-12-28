#!/bin/sh
# Download the newest release of bsh and install it for this user:
#   curl -fsSL https://ameenz7.github.io/BloodShell/install.sh | sh
# The program goes to ~/.local/bin, the guides and examples to ~/.local/share/bloodshell.
set -eu
url=https://github.com/Ameenz7/BloodShell/releases/latest/download
file=bloodshell-linux-x86_64.tar.gz

# Draw how much of the download is there, from 0 to 100. It is fresh blood at the left and dried at the right.
bar() {
    row='' i=0
    while [ $i -lt 30 ]; do
        if [ $((i * 100)) -lt $(($1 * 30)) ]; then
            cell=$full look="38;2;$((225 - i * 110 / 29));$((30 - i * 12 / 29));$((20 - i * 20 / 29))"
        else
            cell=$empty look='38;2;70;66;65'
        fi
        if [ -n "$colour" ]; then row="$row$esc[${look}m$cell"; else row="$row$cell"; fi
        i=$((i + 1))
    done
    if [ -n "$colour" ]; then row="$row$esc[0m"; fi
    printf '\r  %s %3d%%' "$row" "$1"
}

# Download the file named, with the bar if a person is looking.
download() {
    if [ ! -t 1 ] || [ "${TERM:-dumb}" = dumb ]; then
        curl -fsSL -o "$tmp/$1" "$url/$1"
        return
    fi
    esc=$(printf '\033') colour=yes full='#' empty='-'
    if [ -n "${NO_COLOR:-}" ]; then colour=''; fi
    case "${LC_ALL:-${LC_CTYPE:-${LANG:-}}}" in *[Uu][Tt][Ff]*) full='█' empty='░' ;; esac
    : >"$tmp/$1"
    curl -fsSL -D "$tmp/headers" -o "$tmp/$1" "$url/$1" 2>"$tmp/error" &
    curl=$!
    bar 0
    while kill -0 "$curl" 2>/dev/null; do
        sleep 0.1
        # The last answer is the file; those before it only say where it is.
        size=$(tr -d '\r' <"$tmp/headers" 2>/dev/null | awk '/^HTTP/ { n = 0 } tolower($1) == "content-length:" { n = $2 } END { print n + 0 }')
        have=$(wc -c <"$tmp/$1")
        if [ "$size" -gt 0 ] && [ "$have" -le "$size" ]; then bar $((have * 100 / size)); fi
    done
    if ! wait "$curl"; then
        echo
        cat "$tmp/error" >&2
        exit 1
    fi
    curl=''
    bar 100
    echo
}

# Called on the last line, so that a download of this script that was cut off does nothing.
main() {
    if [ "$(uname -sm)" != 'Linux x86_64' ]; then
        echo "bsh has no download for $(uname -sm), only for Linux on 64-bit Intel and AMD" >&2
        exit 1
    fi
    share="${XDG_DATA_HOME:-$HOME/.local/share}"
    mkdir -p "$share"
    tmp=$(mktemp -d "$share/.bloodshell.XXXXXX")
    curl=''
    trap 'if [ -n "$curl" ]; then kill "$curl" 2>/dev/null || :; fi; rm -rf "$tmp"' EXIT
    trap 'echo; exit 130' INT
    trap 'exit 143' TERM HUP
    echo 'Downloading bsh...'
    download "$file"
    curl -fsSL -o "$tmp/$file.sha256" "$url/$file.sha256"
    (cd "$tmp" && sha256sum -c "$file.sha256" >/dev/null)
    tar -xzf "$tmp/$file" -C "$tmp"
    rm -rf "$share/bloodshell"
    mv "$tmp/bloodshell" "$share/bloodshell"
    "$share/bloodshell/install.sh" </dev/null
}
main
