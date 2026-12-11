#!/bin/bash
# Recreate the 32G/64G records with jailbreak, reusing the app's Cydia cache.
set -u
cd /j/6209e33a1e2f044f985e059d72c07f8d/LightTouch_nx/upstream || exit 1
export PATH=/opt/devkitpro/msys2/mingw64/bin:$PATH

IPSW="J:/6209e33a1e2f044f985e059d72c07f8d/LightTouch/iPod4,1_6.1.6_10B500_Restore.ipsw"
CAT="Portable/firmware/firmware-catalog.json"
CACHE_ROOT="/c/Users/Administrator/AppData/Local/LightTouch/App/cache/ipsw-cache"

mkdir -p "$CACHE_ROOT"
ls -l /c/Users/Administrator/AppData/Local/LightTouch/App/cache/Jailbreak/ || exit 1

for spec in "32g:records-32g-jb" "64g:records-64g-jb"; do
    storage="${spec%%:*}"
    out="../${spec##*:}"
    rm -rf "$out"
    echo "=== creating $storage -> $out ==="
    ./target/debug/firmwarekit.exe create \
        --catalog "$CAT" --id n81ap-10B500 --ipsw "$IPSW" \
        --out "$out" --storage "$storage" --jailbreak --cache "$CACHE_ROOT" \
        > "../create-${storage}-jb.log" 2>&1
    echo "exit=$? storage=$storage"
done
echo done
