#!/bin/sh
# Make the download, build/bloodshell-linux-x86_64.tar.gz, and its checksum. It is published by hand.
set -eu
cd "$(dirname "$0")"
name=bloodshell-linux-x86_64
out=build/bloodshell
rm -rf "$out"
mkdir -p "$out/licenses"
# Otherwise the program needs a CPU with AVX2, and glibc 2.36.
BLOOD_CPU=generic BLOOD_NO_RELR=1 blood build bsh.main --release -o "$out/bsh"
cp -r install.sh README.md CHANGELOG.md LICENSE docs examples "$out"
# Parts of Blood's library are in the program.
blood_home=$(dirname "$(readlink -f "$(command -v blood)")")
cp "$blood_home/LICENSE" "$blood_home/THIRD-PARTY-NOTICES.md" "$blood_home/UNICODE-LICENSE.txt" "$out/licenses"
tar -C build --owner=0 --group=0 --numeric-owner --sort=name --mode=go-w -czf "build/$name.tar.gz" bloodshell
cd build
sha256sum "$name.tar.gz" | tee "$name.tar.gz.sha256"
