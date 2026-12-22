#!/bin/bash
# Double-click to host Zoomberry Rally on this Mac.
cd "$(dirname "$0")" || exit 1
VER="v22.24.0"
good() { [ -x "$1" ] && [ "$("$1" -p 'process.versions.node.split(".")[0] >= 18' 2>/dev/null)" = "true" ]; }
NODE=""
for n in "$(command -v node 2>/dev/null)" /opt/homebrew/bin/node /usr/local/bin/node "$HOME"/.nvm/versions/node/*/bin/node "$HOME"/.volta/bin/node ./runtime/bin/node; do
  if good "$n"; then NODE="$n"; break; fi
done
if [ -z "$NODE" ]; then
  echo
  echo "  The game needs Node.js, a free program that runs the race on this laptop."
  echo "  It can fetch the official copy from nodejs.org (about 50 MB) into this folder only."
  read -r -p "  Press Return to download it, or close this window to stop. "
  case "$(uname -m)" in arm64) A=arm64; SUM=3c50870c74752340f1413be9b5005f1b1d71dbbe8e1a890a9425568614a75b5b ;; *) A=x64; SUM=c31d8e8e0312aa534472f9bbc08745cc00df11ec32038a29a52c34a486478741 ;; esac
  F="node-$VER-darwin-$A"
  curl -fL --progress-bar -o node.tgz "https://nodejs.org/dist/$VER/$F.tar.gz" || { echo "  The download did not work. Check the internet connection and try again."; read -r; exit 1; }
  if [ "$(shasum -a 256 node.tgz | cut -d' ' -f1)" != "$SUM" ]; then echo "  The download was damaged, so it was not used. Please try again."; mv node.tgz node-damaged.tgz; read -r; exit 1; fi
  mkdir -p runtime && tar -xzf node.tgz -C runtime --strip-components 1 && : > node.tgz
  NODE=./runtime/bin/node
fi
# keep the laptop awake while the game is running
if command -v caffeinate >/dev/null; then exec caffeinate -di "$NODE" server.mjs --open; else exec "$NODE" server.mjs --open; fi
