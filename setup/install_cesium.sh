#!/bin/bash
set -e
set -x

echo "Downloading Cesium for Unreal 5.2..."
mkdir -p /home/holetown/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Plugins
cd /home/holetown/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Plugins

if [ ! -d "CesiumForUnreal" ]; then
    wget -q https://github.com/CesiumGS/cesium-unreal/releases/download/v2.11.1/CesiumForUnreal-52-v2.11.1.zip -O cesium.zip
    echo "Extracting Cesium plugin..."
    unzip -q cesium.zip -d CesiumForUnreal
    rm cesium.zip
    echo "Cesium for Unreal installed successfully!"
else
    echo "Cesium for Unreal is already installed."
fi
