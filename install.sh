#!/bin/bash

set -e

echo "===================================="
echo "Baseball Scanner V2 Installer"
echo "===================================="

# Install Docker
if ! command -v docker >/dev/null 2>&1; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com | sh
fi

# Install Ollama
if ! command -v ollama >/dev/null 2>&1; then
    echo "Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
fi

# Create storage folders
mkdir -p storage/fronts
mkdir -p storage/backs
mkdir -p storage/thumbs

# Start Ollama
sudo systemctl enable ollama || true
sudo systemctl start ollama || true

# Pull AI models
ollama pull llava

# Build and launch containers
docker compose up -d --build

IP=$(hostname -I | awk '{print $1}')

echo ""
echo "===================================="
echo "Installation Complete"
echo ""
echo "Open:"
echo "http://$IP"
echo "===================================="
