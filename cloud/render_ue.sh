#!/usr/bin/env bash
# UE Movie Render Queue 离屏渲染（Linux GPU 机）。用法：
#   UE_ROOT=/home/ue4/UnrealEngine ./cloud/render_ue.sh LS_Stills MRQ_Final_4K
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; SEQ="${1:-LS_Stills}"; CFG="${2:-MRQ_Preview_1080p}"
UE_ROOT="${UE_ROOT:?请先设置 UE_ROOT（引擎根目录，里面有 Engine/）}"; PROJ="$HERE/DaGuanYuan.uproject"; ED="$UE_ROOT/Engine/Binaries/Linux/UnrealEditor-Cmd"
[ -x "$ED" ] || { echo "找不到 $ED"; exit 1; }; [ -f "$PROJ" ] || { echo "找不到 $PROJ"; exit 1; }
command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv || { echo "没有 NVIDIA GPU"; exit 1; }
if [ "$(id -u)" = 0 ]; then echo "UE 不允许以 root 运行，请换普通用户（官方镜像内是 ue4）"; exit 1; fi
mkdir -p "$HERE/Saved/Logs"
if [ ! -f "$HERE/Content/DGY/Maps/DGY_Blockout.umap" ]; then
  echo "== 首次运行：由 FBX 生成关卡"; "$ED" "$PROJ" -run=pythonscript -script="$HERE/ue/import_blockout.py" -unattended -AllowCommandletRendering -stdout || true
  [ -f "$HERE/Content/DGY/Maps/DGY_Blockout.umap" ] || { echo "关卡生成失败，见 Saved/Logs"; exit 1; }
fi
OUT="$HERE/Saved/MovieRenders/$SEQ"; MARK="$(mktemp)"; echo "== 渲染 $SEQ / $CFG"
"$ED" "$PROJ" /Game/DGY/Maps/DGY_Blockout -game -LevelSequence="/Game/DGY/Cinematics/$SEQ.$SEQ" -MoviePipelineConfig="/Game/DGY/Cinematics/$CFG.$CFG" \
  -RenderOffscreen -windowed -resx=1280 -resy=720 -notexturestreaming -unattended -nosplash -log -stdout || echo "引擎退出码 $?，以输出文件为准"
N=$(find "$OUT" -newer "$MARK" \( -name '*.png' -o -name '*.exr' \) 2>/dev/null | wc -l); rm -f "$MARK"; echo "== 新输出 $N 张：$OUT"; [ "$N" -gt 0 ]
