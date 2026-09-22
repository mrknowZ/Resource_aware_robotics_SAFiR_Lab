#!/bin/bash
set -e

WORKSPACE="/home/holetown/hercules_ws"
UE_EDITOR="$WORKSPACE/UE_5.2/Engine/Binaries/Linux/UnrealEditor"
BLOCKS_PROJECT="$WORKSPACE/HERCULES/Unreal/Environments/Blocks/Blocks.uproject"
SCRIPT_PATH="/home/holetown/resource_aware_exploration/simulation/hercules/forest/build_forest_map.py"

echo "=== Building Procedural Forest Environment in Unreal Engine 5.2 ==="
echo "Project: $BLOCKS_PROJECT"
echo "Script:  $SCRIPT_PATH"

"$UE_EDITOR" "$BLOCKS_PROJECT" /Engine/Maps/Entry \
  -ExecCmds="py $SCRIPT_PATH" \
  -RenderOffScreen -unattended -stdout -FullStdOutLogOutput \
  -log=BuildForestEnvironment.log

echo "=== Build execution complete. Verifying generated map file ==="
MAP_FILE="$WORKSPACE/HERCULES/Unreal/Environments/Blocks/Content/Maps/HerculesForestMap.umap"
if [ -f "$MAP_FILE" ]; then
    echo "SUCCESS: Map generated at $MAP_FILE"
    ls -lh "$MAP_FILE"
else
    echo "ERROR: Map file not found at $MAP_FILE. Check BuildForestEnvironment.log"
    exit 1
fi
