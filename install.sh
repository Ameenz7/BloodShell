#!/bin/sh
# Install bsh for this user, as ~/.local/bin/bsh or in the directory given. A download has it ready; from the source it is built.
set -eu
dir=${1:-$HOME/.local/bin}
mkdir -p "$dir"
dir=$(cd "$dir" && pwd)
cd "$(dirname "$0")"
new="$dir/.bsh.$$"
trap 'rm -f "$new"' EXIT
failed() {
    printf '%s\n' "$1" >&2
    echo 'bsh was not installed; the old version, if any, is unchanged' >&2
    exit 1
}
if [ -f bsh ]; then
    cp bsh "$new"
else
    echo 'Building bsh...'
    # The compiler's report matters only if something is wrong.
    report=$(blood build bsh.main --release -o "$new" 2>&1) || failed "$report"
fi
# It must run before it replaces one that does.
report=$("$new" -c 'echo works' 2>&1) || failed "$report
This system cannot run bsh. It needs Linux on 64-bit Intel or AMD, with glibc 2.34 or newer."
# A shell that is running keeps the old file.
mv -f "$new" "$dir/bsh"

# The welcome page. Colours only on a terminal that wants them.
red='' grey='' bold='' off=''
if [ -t 1 ] && [ -z "${NO_COLOR:-}" ] && [ "${TERM:-dumb}" != dumb ]; then
    esc=$(printf '\033')
    red="$esc[1;38;2;165;32;0m" grey="$esc[38;2;160;158;157m" bold="$esc[1m" off="$esc[0m"
fi
start=bsh
case ":$PATH:" in *":$dir:"*) ;; *) start="$dir/bsh" ;; esac
line() { printf '    %s%-36s%s %s%s%s\n' "$bold" "$1" "$off" "$grey" "$2" "$off"; }

# Each row in its own red, from fresh blood to what has dripped down and dried.
logo() {
    while IFS= read -r row; do
        if [ -n "$red" ]; then printf '  %s[1;38;2;%sm%s%s\n' "$esc" "${1:-165;32;0}" "$row" "$off"; else printf '  %s\n' "$row"; fi
        if [ $# -gt 0 ]; then shift; fi
    done
}
echo
case "${LC_ALL:-${LC_CTYPE:-${LANG:-}}}" in
*[Uu][Tt][Ff]*) logo '225;30;20' '215;30;15' '200;30;10' '185;32;5' '165;32;0' '155;28;0' '145;25;0' '135;22;0' '125;20;0' '115;18;0' <<'LOGO' ;;
 ▄▄▄▄       ██████    ██░ ██
▓█████▄   ▒██    ▒   ▓██░ ██▒
▒██▒ ▄██  ░ ▓██▄     ▒██▀▀██░
▒██░█▀      ▒   ██▒  ░▓█ ░██
░▓█  ▀█▓  ▒██████▒▒  ░▓█▒░██▓
░▒▓███▀▒  ▒ ▒▓▒ ▒ ░   ▒ ░░▒░▒
▒░▒   ░   ░ ░▒  ░ ░   ▒ ░▒░ ░
 ░    ░   ░  ░  ░     ░  ░░ ░
 ░              ░     ░  ░  ░
      ░
LOGO
*) logo '165;32;0' '165;32;0' '165;32;0' '165;32;0' '165;32;0' <<'LOGO' ;;
 _         _
| |__  ___| |__
| '_ \/ __| '_ \
| |_) \__ \ | | |
|_.__/|___/_| |_|
LOGO
esac
printf '\n  Welcome to %sBloodShell%s  %s%s%s\n' "$bold" "$off" "$grey" "$("$dir/bsh" --version)" "$off"
printf '  %sinstalled as %s%s\n' "$grey" "$dir/bsh" "$off"
printf '\n  Start\n'
line "$start" 'open the shell; exit or Ctrl-D leaves it'
printf '\n  Try\n'
line 'ls | where size > 1mb' 'find large files'
line 'ps | sort-by memory desc | first 5' 'see what uses the most memory'
line 'let files = $(ls | where true)' 'keep a table, then type $files'
printf '\n  Keys\n'
line 'Right arrow' 'take the grey suggestion'
line 'Tab' 'complete a command or file'
line 'Ctrl-R' 'search the history'
printf '\n  Settings\n'
config="${XDG_CONFIG_HOME:-$HOME/.config}/bsh/config.bsh"
if [ -e "$config" ]; then line "$config" 'yours'; else line "$config" "copy $PWD/examples/config.bsh there to begin"; fi
printf '\n  Guides\n'
line "$PWD/docs" 'SCRIPTING.md and TABLES.md'
if [ "$start" != bsh ]; then printf '\n  %s is not in PATH; add it to start this as bsh.\n' "$dir"; fi
echo
