# 大观园 · UE5 白模

按《红楼梦》大观园五册设计方案搭建的全园白模：550 × 450 m，21 处院落与景点、水系、桥路、围墙、山形和植物占位。几何由 Python 脚本生成，UE 5.9 里一条命令装配成关卡。

![鸟瞰](docs/previews/ue/UE_Cam01.jpg)

| 总平面 | 省亲别墅 |
| :---: | :---: |
| ![总平面](docs/previews/Top.jpg) | ![省亲别墅](docs/previews/Site03.jpg) |
| **出翠嶂石洞见沁芳亭** | **寒塘与凸碧山** |
| ![沁芳亭](docs/previews/Cam02.jpg) | ![凹晶溪馆](docs/previews/Cam12.jpg) |

首图由 UE 5.9 渲染，表格里的 4 张由 Blender Cycles 渲染。12 个机位的 UE 渲染图都在 [docs/previews/ue](docs/previews/ue)。

## 在 UE 里打开

需要 UE 5.9。关卡不入库，先生成一次：

```powershell
git clone https://github.com/lishifu314/daguanyuan-ue5.git
cd daguanyuan-ue5
& "D:\UE5\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\DaGuanYuan.uproject" -run=pythonscript "-script=$PWD\ue\import_blockout.py" -unattended -AllowCommandletRendering
```

然后打开 `DaGuanYuan.uproject`，载入 `/Game/DGY/Maps/DGY_Blockout`。再次运行脚本会更新白模；场景里你自己加的物体会保留。

## 连接 UE 的 MCP

工程已启用 Epic 官方的 Unreal MCP 插件，`.mcp.json` 指向 `http://127.0.0.1:8000/mcp`。启动编辑器时加上参数，再在工程目录里打开 Claude Code：

```powershell
& "D:\UE5\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe" "$PWD\DaGuanYuan.uproject" -ModelContextProtocolStartServer
```

MCP 没有登录验证，且能在编辑器里执行 Python。只在本机使用，不要把端口暴露到网络，云端渲染时也不要开启。

## 云端 GPU 渲染

见 [云端 GPU 渲染对接文档](docs/cloud-gpu-render.md)。

## 修改白模

```bash
pip install bpy==5.3.1 numpy                       # 需要 Python 3.13
python data/gen_config.py                        # 坐标、尺寸、水系、道路、机位
python tools/blockout/build.py --export            # 重新导出 FBX
python tools/blockout/check.py                     # 自检，更新 docs/白模自检报告.md
```

| 目录 | 内容 |
| :--- | :--- |
| `data/` | 全园数据，唯一来源 |
| `Config/`、`DaGuanYuan.uproject` | UE 工程配置 |
| `tools/blockout/` | 白模生成、渲染、自检 |
| `assets/blockout/` | 导出的 FBX 与装配清单 |
| `ue/` | UE 导入脚本 |
| `cloud/` | 云端渲染脚本 |
| `docs/design/` | 五册设计方案原文 |

坐标：米制，+X 东，+Y 南，+Z 上，常水位 −1.0 m。

核对结果见 [白模自检报告](docs/白模自检报告.md)，与方案不一致的地方见 [差异说明](docs/design-deviations.md)。

## 许可

代码用 [MIT](LICENSE)。模型、设计文档和图片用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。
