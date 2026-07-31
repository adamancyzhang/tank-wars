#!/usr/bin/env bash
# 一键重生成全部美术与音频资源
cd "$(dirname "$0")/.." || exit 1
python tools/generate_assets.py
