# UE Movie Render Queue on a Windows GPU machine. See docs/cloud-gpu-render.md
# powershell -ExecutionPolicy Bypass -File cloud\render_ue.ps1 -Ue D:\UE5\UE_5.9 -Seq LS_Stills -Cfg MRQ_Preview_1080p
param([Parameter(Mandatory)][string]$Ue, [string]$Seq = 'LS_Stills', [string]$Cfg = 'MRQ_Preview_1080p')
$root = Split-Path $PSScriptRoot -Parent; $proj = Join-Path $root 'DaGuanYuan.uproject'; $ed = Join-Path $Ue 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
foreach ($p in $ed, $proj) { if (-not (Test-Path $p)) { Write-Error "not found: $p"; exit 1 } }
$map = Join-Path $root 'Content\DGY\Maps\DGY_Blockout.umap'
if (-not (Test-Path $map)) {
  & $ed $proj -run=pythonscript "-script=$root\ue\import_blockout.py" -unattended -AllowCommandletRendering -stdout
  if (-not (Test-Path $map)) { Write-Error 'level import failed, see Saved\Logs'; exit 1 }
}
$out = Join-Path $root "Saved\MovieRenders\$Seq"; $t = Get-Date
& $ed $proj /Game/DGY/Maps/DGY_Blockout -game "-LevelSequence=/Game/DGY/Cinematics/$Seq.$Seq" "-MoviePipelineConfig=/Game/DGY/Cinematics/$Cfg.$Cfg" -RenderOffscreen -windowed -resx=1280 -resy=720 -notexturestreaming -unattended -nosplash -log -stdout
$n = @(Get-ChildItem $out -Recurse -Include *.png,*.exr -ErrorAction SilentlyContinue | Where-Object LastWriteTime -ge $t).Count
Write-Host "new files: $n in $out"; if ($n -eq 0) { exit 1 }
