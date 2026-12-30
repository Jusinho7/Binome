#!/bin/bash
set -e
dossier="$HOME/.local/share/fonts"
url="https://github.com/notofonts/noto-cjk/raw/main/Sans/OTC"
mkdir -p "$dossier"
for f in NotoSansCJK-Regular.ttc NotoSansCJK-Bold.ttc; do
    wget -O "$dossier/$f" "$url/$f"
done
fc-cache -f "$dossier"
echo "Font installed."