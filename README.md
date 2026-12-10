# Project Docs Diagram

独立的绘图 Skill。支持从业务描述、已有图源或代码生成架构图、流程图、时序图和数据图，交付可编辑图源、实际导出文件和渲染回执。支持 draw.io、Mermaid、PlantUML 和 Archify。

## 安装

```bash
npx skills@1.7.6 add ainiaa/skills-project-docs-diagram --skill project-docs-diagram -g -a codex
```

在 Codex 中使用 `$project-docs-diagram`。使用 Claude Code 时把安装参数改为 `-a claude-code`。运行脚本需要 Python 3.11 或更新版本，出图需安装所选官方渲染引擎。可以按[引擎说明](docs/RENDERER_CAPABILITY_AUDIT.md)选择所需引擎。导出中文成图时，渲染环境需要有可用的中文字体，例如 Noto Sans CJK。

从 Project Docs 套件的安装切换到新来源时，先确认同一宿主和作用域中现有 `project-docs-diagram` 的安装方式。已有用户修改先备份，使用原安装方式移除对应入口后再安装。其它套件入口以及图源和成图文件仍可保留。整套工作流请使用 [Project Docs](https://github.com/ainiaa/skills-project-docs)。

## 画图和审图

- [绘图 Skill](skills/project-docs-diagram/SKILL.md)
- [绘图规范](docs/DIAGRAM_STANDARD.md)和[出图检查清单](skills/project-docs-diagram/references/diagram-checklist.md)
- [苹果入库全曲线示例](skills/project-docs-diagram/references/native-diagrams.md#苹果入库全曲线示例)及[可编辑图源](skills/project-docs-diagram/references/examples/apple-inbound-curved.drawio)

## 开发

从 Git 检出维护源码。运行 `python3 scripts/build_skill.py` 刷新安装快照，再用 `python3 scripts/build_skill.py --check` 核对。开发回归从仓库根目录运行 `python3 -m unittest discover -s scripts`。本机默认使用无界面工具，官方 draw.io CLI 的桌面运行只在有明确授权的隔离环境执行。

首版从 [Project Docs v0.13.3](https://github.com/ainiaa/skills-project-docs/releases/tag/v0.13.3) 迁出。原生图源、渲染回执和 CLI 参数沿用该版本的格式。

作者：Jeff.Liu
