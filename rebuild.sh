#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Pass the path to a Fabric instance AFTER first launch.
inst=$(realpath "$1")
mkdir -p mods
for mode in portrait landscape; do
 tmp=$(mktemp -d)
 cp src/* "$tmp/"
 if [[ $mode == landscape ]];then sed -i 's/720x1280/1280x720/g;s/(0,0,720,1280,/(0,0,1280,720,/' "$tmp/Studio.java"; fi
 unzip -oq "$inst/take/mods/api.jar" 'META-INF/jars/*' -d "$tmp/api"
 (cd "$inst"; java -cp "take/.fabric/remappedJars/minecraft-1.21.1-0.16.14/client-intermediary.jar:$(cat cp):$tmp/api/META-INF/jars/*" com.sun.tools.javac.Main -proc:none -d "$tmp" "$tmp"/*.java)
 (cd "$tmp"; zip -qr studio.jar studio *.json)
 cp "$tmp/studio.jar" "mods/$mode.jar"
done
