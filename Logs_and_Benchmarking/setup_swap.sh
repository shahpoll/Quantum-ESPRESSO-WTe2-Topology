#!/bin/bash
set -e

echo "1. Turning off existing swap..."
sudo swapoff -a || true

echo "2. Allocating 20GB swapfile..."
sudo fallocate -l 20G /swapfile_qe
sudo chmod 600 /swapfile_qe

echo "3. Activating swap..."
sudo mkswap /swapfile_qe
sudo swapon /swapfile_qe

echo "4. Verification:"
free -h
echo "Swap setup complete."
