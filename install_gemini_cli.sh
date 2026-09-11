#!/bin/bash
set -e
set -x

echo "Removing conflicting libnode-dev package..."
sudo DEBIAN_FRONTEND=noninteractive apt-get remove -y libnode-dev

echo "Fixing broken apt dependencies..."
sudo DEBIAN_FRONTEND=noninteractive apt-get --fix-broken install -y

echo "Installing Node.js 20..."
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y nodejs

echo "Installing Gemini CLI..."
sudo npm install -g @google/gemini-cli

echo "Done! You can now run 'gemini' in your terminal."
