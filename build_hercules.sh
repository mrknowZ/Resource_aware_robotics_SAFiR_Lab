#!/bin/bash
set -e

WORKSPACE="/home/holetown/hercules_ws"
ZIP_FILE="$WORKSPACE/Linux_Unreal_Engine_5.2.1.zip"
UE_DIR="$WORKSPACE/UE_5.2"

echo "=== Extracting Unreal Engine 5.2.1 ==="
if [ -d "$UE_DIR/Engine" ]; then
    echo "Unreal Engine already extracted."
else
    if [ ! -f "$ZIP_FILE" ]; then
        echo "ERROR: $ZIP_FILE not found."
        echo "Please move the downloaded zip file to $WORKSPACE and run this script again."
        exit 1
    fi
    echo "Extracting UE5 (this will take a few minutes)..."
    mkdir -p "$UE_DIR"
    unzip -q "$ZIP_FILE" -d "$UE_DIR"
    echo "Extraction complete."
fi

echo "=== Running HERCULES setup.sh ==="
cd "$WORKSPACE/HERCULES"
./setup.sh

echo "=== Running HERCULES build.sh ==="
./build.sh

echo "==========================================================="
echo "HERCULES build complete!"
echo "==========================================================="
