# 云端 GPU 渲染对接文档

本文说明怎样把大观园工程放到云端 GPU 上出图。给负责开机器、跑渲染的人看，照着命令做即可。

## 1. 先选一条路

| | 路线 A：UE Movie Render Queue | 路线 B：Blender Cycles |
| :--- | :--- | :--- |
| 适合 | 最终成片，效果与 UE 编辑器一致 | 白模阶段快速出图，验证云机器和流程 |
| 需要 | UE 5.9 引擎（约上百 GB 磁盘） | 只需 Python 3.13 和 `bpy` |
| 显卡 | 必须支持图形渲染（Vulkan / DX12） | CUDA 或 OptiX 即可，纯计算型实例也行 |
| 入口 | `cloud/render_ue.sh`、`cloud/render_ue.ps1` | `cloud/render_blender.sh` |

建议先用路线 B 在云机器上跑通一张图，再上路线 A。

**验证状态见第 8 节。** 没有实测过的部分都在那里列明。

## 2. 机器规格

Epic 的 [Linux 开发要求](https://dev.epicgames.com/documentation/unreal-engine/linux-development-requirements-for-unreal-engine?lang=en-US)（5.9）写明：推荐 Ubuntu 22.04，NVIDIA 驱动 570 或更新，显存 8 GB 以上，内存 32 GB。下表是在此基础上的建议值，不是官方要求。

| 用途 | 显存 | 内存 | 磁盘 | 示例显卡 |
| :--- | :---: | :---: | :---: | :--- |
| 白模 1080p 预览 | 8 GB | 32 GB | 150 GB | T4、A10、RTX 3060 |
| 白模 4K 成片 | 16 GB | 32 GB | 200 GB | A10、RTX 4080 |
| 换成精模和 4K 贴图以后 | 24 GB 以上 | 64 GB | 300 GB 以上 | RTX 4090、L40S |

租机器前确认三件事：

1. **能跑图形，不只是 CUDA。** 许多 AI 训练平台的容器只开放计算能力，UE 会报 `VK_ERROR_INCOMPATIBLE_DRIVER`。A100、H100 这类计算卡没有 RTX 光追核心，不适合路线 A。
2. **能用普通用户运行。** UE 在 Linux 上拒绝以 root 启动。
3. **能拿到 UE 引擎。** 见 4.1。

## 3. 取代码

```bash
git clone https://github.com/lishifu314/daguanyuan-ue5.git
cd daguanyuan-ue5
```

白模 FBX 已在仓库里，共 41 个，不需要另外下载资产。UE 关卡不入库，第一次渲染时由 `ue/import_blockout.py` 自动生成。

## 4. 路线 A：UE Movie Render Queue

### 4.1 准备引擎

**Linux 容器**：官方镜像在 `ghcr.io/epicgames/unreal-engine`，需要先把 GitHub 账号关联到 Epic 账号（[关联入口](https://www.unrealengine.com/en-US/ue-on-github)），再用带 `read:packages` 权限的令牌登录（[官方步骤](https://dev.epicgames.com/documentation/unreal-engine/quick-start-guide-for-using-container-images-in-unreal-engine?lang=en-US)）：

```bash
echo "$GH_TOKEN" | docker login ghcr.io -u 你的GitHub用户名 --password-stdin
docker pull ghcr.io/epicgames/unreal-engine:dev-5.9    # 标签以镜像仓库页面实际列出的为准
```

令牌只放环境变量，不要写进脚本或提交到仓库。

**Linux 裸机**：从 Epic 官网下载 5.9 的 Linux 预编译包并解压，记下含有 `Engine/` 的目录。

**Windows 云电脑**：用 Epic Launcher 安装 5.9。

### 4.2 检查显卡能否渲染

```bash
nvidia-smi                       # 驱动应为 570 或更新
vulkaninfo --summary             # 应列出 NVIDIA 显卡，只有 llvmpipe 说明图形驱动没进来
```

用容器时，启动参数必须带上图形能力：

```bash
docker run --rm -it --gpus all \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -v "$PWD:/project" -w /project \
  ghcr.io/epicgames/unreal-engine:dev-5.9 bash
```

挂载目录要对容器内的普通用户可写，否则关卡和图片都存不下来。

### 4.3 出图

Linux：

```bash
export UE_ROOT=/home/ue4/UnrealEngine      # 换成实际引擎目录
./cloud/render_ue.sh LS_Stills MRQ_Preview_1080p      # 12 个机位预览
./cloud/render_ue.sh LS_Stills MRQ_Final_4K           # 12 个机位 4K
./cloud/render_ue.sh LS_Walk_RuYuan MRQ_Final_4K_EXR  # 入园漫游序列帧
```

Windows：

```powershell
powershell -ExecutionPolicy Bypass -File cloud\render_ue.ps1 -Ue D:\UE5\UE_5.9 -Seq LS_Stills -Cfg MRQ_Final_4K
```

脚本内部执行的是 Epic 文档里的[命令行渲染方式](https://dev.epicgames.com/documentation/unreal-engine/using-command-line-rendering-with-move-render-queue-in-unreal-engine?lang=en-US)，另加 `-RenderOffscreen`，不需要显示器：

```text
UnrealEditor-Cmd DaGuanYuan.uproject /Game/DGY/Maps/DGY_Blockout -game
  -LevelSequence="/Game/DGY/Cinematics/LS_Stills.LS_Stills"
  -MoviePipelineConfig="/Game/DGY/Cinematics/MRQ_Final_4K.MRQ_Final_4K"
  -RenderOffscreen -windowed -resx=1280 -resy=720 -notexturestreaming -unattended -log
```

`-resx/-resy` 只是窗口大小，成图分辨率由预设决定。

### 4.4 可用的序列和预设

| 序列 | 内容 |
| :--- | :--- |
| `LS_Stills` | 第三册 6.2 的 12 个机位，每个机位一帧、一个独立镜头 |
| `LS_Walk_RuYuan` | 正门、翠嶂石洞、沁芳桥到北岸的步行漫游，24 fps |

| 预设 | 分辨率 | 时间采样 | 格式 | 用途 |
| :--- | :---: | :---: | :---: | :--- |
| `MRQ_Preview_1080p` | 1920×1080 | 4 | PNG | 检查构图 |
| `MRQ_Final_4K` | 3840×2160 | 16 | PNG | 静帧交付 |
| `MRQ_Final_4K_EXR` | 3840×2160 | 16 | EXR | 后期调色 |

每个镜头开始前预热 64 帧引擎和 32 帧渲染，让 Lumen 收敛。要改参数，改 `ue/import_blockout.py` 里的 `presets()`，再重新运行该脚本。

## 5. 路线 B：Blender Cycles

```bash
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r cloud/requirements-blender.txt
./cloud/render_blender.sh Top                                        # 总平面
GPU=OPTIX RES=3840x2160 SAMPLES=256 ./cloud/render_blender.sh Cam    # 12 个机位 4K
GPU=OPTIX ./cloud/render_blender.sh Site05,Site09                    # 单个院落
```

- `bpy 5.3.1` 只支持 Python 3.13。
- Ubuntu 上如果提示缺 `libXrender`、`libxkbcommon`、`libGL` 等库：`sudo apt-get install -y libxrender1 libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libsm6 libgl1 libegl1`。
- `GPU` 可取 `OPTIX`、`CUDA`、`HIP`、`cpu`。找不到指定显卡时脚本会直接报错退出，不会悄悄改用 CPU。

可用的机位名前缀：`Cam01`…`Cam12`、`Top`、`Site01`…`Site21`。

## 6. 多机并行

- **静帧（路线 B）**：每台机器传不同的机位名，输出文件名不会冲突。
- **漫游（路线 A）**：先用 `MRQ_Preview_1080p` 整段过一遍，再拆段。现在的预设没有按帧拆分，需要在 MRQ 的 Output 设置里为每台机器设置自定义起止帧，另存一份预设。

## 7. 交付约定

| 项目 | 约定 |
| :--- | :--- |
| UE 输出目录 | `Saved/MovieRenders/<序列名>/` |
| UE 文件名 | `<机位名>.<四位帧号>.png` 或 `.exr` |
| Blender 输出目录 | `renders/<机位名>.png` |
| 回传 | `rsync -avP 用户@云机器:~/daguanyuan-ue5/Saved/MovieRenders/ ./MovieRenders/` |
| 每批附带 | git 提交号、预设名、`nvidia-smi` 输出 |

渲染图和缓存都已写进 `.gitignore`，不要提交到仓库。关机前先回传，很多云平台释放实例时会清空磁盘。

合成视频：

```bash
ffmpeg -framerate 24 -i 'CamWalk_入园.%04d.png' -c:v libx264 -crf 16 -pix_fmt yuv420p walk.mp4
```

## 8. 验证状态

| 项目 | 状态 |
| :--- | :--- |
| 路线 B，`GPU=cpu` | 已在 Linux 上跑通 |
| 路线 B，OptiX / CUDA | 未实测，手头没有 NVIDIA 显卡的 Linux 机器 |
| 路线 A，Windows 命令行 | 已实测（2027-01-01，UE 5.9.0，`LS_Stills` + `MRQ_Preview_1080p`），数据见下表。漫游序列只用 720p 抽查过，4K 预设未实测 |
| 路线 A，Linux 与官方容器 | 未实测，按 Epic 文档编写 |

路线 A 在 Windows 上的实测数据：

| 项目 | 数值 |
| :--- | :--- |
| 显卡 | NVIDIA GeForce RTX 4050 Laptop，6 GB 显存，驱动 617.14 |
| 内存 | 16 GB |
| 输出 | 12 张 1920×1080 PNG，时间采样 4 |
| 渲染耗时 | 约 40 秒（含引擎启动，着色器已缓存，网格已开 Nanite） |
| 显存峰值 | 约 5.2 GB（整机占用，渲染前已占约 1.6 GB） |
| 漫游序列 | `LS_Walk_RuYuan` 共 1372 帧，1280×720、时间采样 1，约 47 秒，显存峰值约 3.5 GB（开 Nanite 前测得） |
| 生成关卡 | 首次约 4 分 40 秒（含编译着色器），之后约 25 秒；开 Nanite 后重新导入约 95 秒 |

## 9. 常见问题

| 现象 | 处理 |
| :--- | :--- |
| `VK_ERROR_INCOMPATIBLE_DRIVER`，或 `vulkaninfo` 只有 llvmpipe | 容器没有拿到图形驱动。加 `-e NVIDIA_DRIVER_CAPABILITIES=all`；仍不行就换支持图形的实例 |
| `Refusing to run with the root privileges` | 换普通用户运行 |
| 命令正常退出但没有图片 | 引擎里没有 Movie Render Queue 插件。[有人遇到过](https://forums.unrealengine.com/t/mrq-linux/2266110)，且日志不报错。确认 `MovieRenderPipeline` 已启用，再看 `Saved/Logs` |
| 生成关卡时报 `this editor has no renderer, so materials can't be compiled` | UE 5.9 在 `-nullrhi` 下不能编译材质。改用 `-AllowCommandletRendering`，本仓库的命令和脚本已改好 |
| 启动时因 Zen / DDC 崩溃 | 本工程已在 `Config/DefaultEngine.ini` 改用工程内的 `DerivedDataCache` |
| 首次启动很慢 | 在编译着色器。把 `DerivedDataCache` 放到持久盘，下次直接复用 |
| 显存不足 | 先用 1080p 预设；4K 时降低 `temporal_sample_count` 不省显存，应换更大显存的卡或开启 MRQ 的 High Resolution 分块 |
| 机位室内偏暗 | 白模只有日光，没有室内灯。等做灯光脚本时再加 |

## 10. 换成精模以后

机位、序列名和预设名保持不变，渲染命令就不用改。需要重新评估的是显存、磁盘和每帧耗时。商城资产受各自许可约束，不能提交到这个公开仓库，应放在私有存储里，再挂载到 `Content/` 下。
