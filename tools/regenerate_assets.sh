#!/usr/bin/env bash
# 一键重生成全部美术与音频资源(优先 uv,回退系统 python)
cd "$(dirname "$0")/.." || exit 1
if command -v uv >/dev/null 2>&1; then
    uv run python tools/generate_assets.py
else
    python tools/generate_assets.py
fi
