#!/usr/bin/env bash
set -euo pipefail

if ! command -v java >/dev/null 2>&1; then
  echo "Java 17 is required. Install it first: sudo apt install openjdk-17-jdk"
  exit 1
fi

sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-venv \
  build-essential autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
  libncursesw5-dev libtinfo6 cmake libffi-dev libssl-dev

python3 -m venv .buildozer-venv
source .buildozer-venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install buildozer cython
buildozer android debug

echo
echo "Build finished. APK files:"
find bin -maxdepth 1 -type f -name '*.apk' -print
