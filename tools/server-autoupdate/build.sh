#!/bin/sh
# Builds build/autoupdate-server.jar (Java 21 or newer).
set -e
cd "$(dirname "$0")"
out=../../build/autoupdate-classes
mkdir -p "$out"
javac --release 21 -d "$out" AutoUpdateStart.java
printf 'Main-Class: AutoUpdateStart\nClass-Path: server.jar\n' > "$out/manifest.txt"
jar cfm ../../build/autoupdate-server.jar "$out/manifest.txt" -C "$out" AutoUpdateStart.class
echo "built build/autoupdate-server.jar"
