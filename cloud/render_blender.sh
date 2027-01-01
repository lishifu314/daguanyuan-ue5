#!/usr/bin/env bash
# Blender Cycles 出图（不需要 UE）。用法：
#   ./cloud/render_blender.sh Cam,Top            # 全部机位 + 总平面，自动选 OPTIX
#   GPU=CUDA RES=3840x2160 SAMPLES=256 ./cloud/render_blender.sh Cam01
#   GPU=cpu ./cloud/render_blender.sh Top        # 无显卡时试跑
# 多机分片：每台机器传不同的机位名即可，输出文件名不冲突。
set -euo pipefail
cd "$(dirname "$0")/.."; CAMS="${1:-Cam}"; GPU="${GPU:-OPTIX}"; RES="${RES:-1920x1080}"; SAMPLES="${SAMPLES:-128}"; OUT="${OUT:-renders}"; PY="${PY:-python3}"
"$PY" -c 'import bpy' 2>/dev/null || { echo "缺 bpy：$PY -m pip install -r cloud/requirements-blender.txt"; exit 1; }
BLEND="$OUT/garden.blend"; mkdir -p "$OUT"; [ -f "$BLEND" ] || "$PY" tools/blockout/build.py --blend "$BLEND"
ARGS=(--blend "$BLEND" --out "$OUT" --cams "$CAMS" --res "$RES" --samples "$SAMPLES" --denoise); [ "$GPU" = cpu ] || ARGS+=(--gpu "$GPU")
"$PY" tools/blockout/render.py "${ARGS[@]}"
