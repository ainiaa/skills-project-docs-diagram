# Project Docs Diagram

独立的绘图 Skill。支持从业务描述、已有图源或代码生成架构图、流程图、时序图和数据图，交付可编辑图源、实际导出文件和渲染回执。支持 draw.io、Mermaid、PlantUML 和 Archify。

## 安装

```bash
git clone https://github.com/ainiaa/skills-project-docs-diagram.git
cd skills-project-docs-diagram
python3 scripts/install_diagram_skill.py --host codex
```

在 Codex 中使用 `$project-docs-diagram`。使用 Claude Code 时改为 `--host claude-code`。重跑安装命令会查询最新正式发布，复用已安装的最新版，并在替换旧版前校验新包。运行脚本需要 Python 3.11 或更新版本，出图需安装所选官方渲染引擎。可以按[引擎说明](docs/RENDERER_CAPABILITY_AUDIT.md)选择所需引擎。中文成图需要可用的中文字体，例如 Noto Sans CJK。

项目套件安装器可以调用同一个命令安装依赖。独立入口和套件入口共用用户级 Diagram。安装会检查当前 Git 项目范围内的同名绘图入口，并将已确认的旧副本备份到 Skill 扫描范围外。从某个项目迁移旧入口时，在该项目目录内用绝对路径运行安装器。项目级副本的来源无法确认，或受管副本已有修改时会保留原内容并报告冲突。

安装和更新会检查发布清单及独立 Python 包命名空间中的绘图接口。全局软链接指向待迁移的项目副本时，安装器会先准备独立的用户级副本。共享技能目录的工作区仍按项目清理旧 Diagram 锁记录。备份或切换失败，以及迁移中收到 `SIGINT` 或 `SIGTERM` 时，安装器会恢复本轮移动的入口和修改的锁文件。受管副本若只有文件缺失，可重跑安装命令恢复。和正式包一致的手工复制会登记为受管安装。通过 `--check` 可核对资源、绘图接口及运行时路径。

## 画图和审图

- [绘图 Skill](skills/project-docs-diagram/SKILL.md)
- [绘图规范](docs/DIAGRAM_STANDARD.md)和[出图检查清单](skills/project-docs-diagram/references/diagram-checklist.md)
- [苹果入库全曲线示例](skills/project-docs-diagram/references/native-diagrams.md#苹果入库全曲线示例)及[可编辑图源](skills/project-docs-diagram/references/examples/apple-inbound-curved.drawio)

## 开发

从 Git 检出维护源码。运行 `python3 scripts/build_skill.py` 刷新安装快照，再用 `python3 scripts/build_skill.py --check` 核对。开发回归从仓库根目录运行 `python3 -m unittest discover -s scripts`。本机默认使用无界面工具，官方 draw.io CLI 的桌面运行只在有明确授权的隔离环境执行。

`diagram-runtime.txt` 枚举随 Skill 分发的普通文件。清单使用仓库相对路径，每行一个，允许 `LICENSE` 及 `scripts/`、`docs/`、`references/` 和 `skills/project-docs-diagram/` 下的文件。新增脚本或资料时更新清单和快照。Project Docs 套件通过安装器使用 Diagram 独立发布的安装包。

绘图接口 v1 保留 `drawio_quality.read_drawio_pages()`、`drawio_visible_cells()`、`drawio_material()`，以及 `diagram_render_receipt.validate_render_binding()` 的调用约定。兼容检查覆盖流程图元、隐藏图元、v1 draw.io 回执和带本地 include 的 v2 PlantUML 回执。发布新版时保持这些现有调用可用。

首版从 [Project Docs v0.13.3](https://github.com/ainiaa/skills-project-docs/releases/tag/v0.13.3) 迁出。原生图源、渲染回执和 CLI 参数沿用该版本的格式。

作者：Jeff.Liu
