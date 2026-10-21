#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HOME/.platformio/packages/toolchain-gccarmnoneeabi/bin:$PATH"
export PICO_SDK_PATH="${PICO_SDK_PATH:-$HOME/pico-sdk}"

mkdir -p "$SCRIPT_DIR/build"
cd "$SCRIPT_DIR/build"
cmake .. -DPICO_SDK_PATH="$PICO_SDK_PATH"
make -j"$(nproc)"

echo ""
echo "================================================="
echo "Build Succeeded!"
echo "Firmware UF2: $SCRIPT_DIR/build/RP2040_GB.uf2"
echo "================================================="
