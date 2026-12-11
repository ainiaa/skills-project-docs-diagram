# Project Docs Diagram

**把代码仓库、系统描述或已有图源做成可编辑的技术图。**

[English](README.md) · [快速开始](#快速开始) · [选择图型](#选择图型)

Project Docs Diagram 是面向 Codex 和 Claude Code 的独立 Skill。它使用 Mermaid、PlantUML、draw.io 或 Archify 绘制架构图、流程图、时序图、状态图和数据图，交付可编辑图源、成图，以及绑定同版图源和成图的渲染回执。根据代码绘图时，它会为图元和关系引用对应的源码。

## 先看成图

下面是苹果入库核对流程。图中的连接线统一采用曲线，分支条件可以在 draw.io 中直接修改。

[![由 draw.io 导出的苹果入库核对流程](skills/project-docs-diagram/references/examples/apple-inbound-curved.png)](skills/project-docs-diagram/references/native-diagrams.md#苹果入库全曲线示例)

[可编辑 draw.io 图源](skills/project-docs-diagram/references/examples/apple-inbound-curved.drawio) · [渲染回执](skills/project-docs-diagram/references/examples/apple-inbound-curved.render.json)

## 快速开始

### 用 npx 安装

使用 Node.js 22.20 或更新版本及 npm，可以直接从仓库安装 Diagram Skill。

```bash
npx skills add ainiaa/skills-project-docs-diagram -g -a codex
```

Claude Code 使用 `-a claude-code`。省略 `-g` 可安装到当前项目。这条命令会复制仓库默认分支中的 Skill。更新时继续使用原安装方式。迁移 Project Docs 套件的旧副本时，使用下方的官方安装器。

### 安装最新正式版

安装器从最新正式发布安装，需要 Git、Python 3.11 或更新版本，并能通过 HTTPS 访问 GitHub API 和仓库。

```bash
git clone https://github.com/ainiaa/skills-project-docs-diagram.git
cd skills-project-docs-diagram
python3 scripts/install_diagram_skill.py --host codex
python3 scripts/install_diagram_skill.py --host codex --check
```

使用 Claude Code 时，两条命令都改为 `--host claude-code`。重跑安装命令即可更新。已安装最新版时会直接复用，升级时先核验新包再替换旧版。`--check` 检查已安装 Skill 的必需文件和绘图接口。

### 开始画图

出图需要 Python 3.11 或更新版本，以及对应的官方渲染引擎。仓库检出中的引擎安装脚本为 `scripts/install_renderers.py`，已安装 Skill 内的脚本为 `.bundle/scripts/install_renderers.py`。给脚本传入 `--engine drawio` 可安装 draw.io，传入 `--doctor --engine drawio` 可检查环境。中文成图需要渲染引擎能使用中文字体，例如 Noto Sans CJK。[引擎说明](docs/RENDERER_CAPABILITY_AUDIT.md)

在 Codex 中打开要分析的仓库，可以这样提问。

```text
使用 $project-docs-diagram 画出这个项目的主要服务和依赖关系，
交付可编辑的 draw.io 图源和 PNG。为每条关系引用源码，并标注明确属于推断的内容。
```

在 Claude Code 中，用 `/project-docs-diagram` 提出同样的请求。

## 选择图型

| 想弄清的问题 | 常用图型 |
| --- | --- |
| 系统的边界和主要依赖在哪里 | draw.io 架构总览或 C4 图 |
| 流程在哪里分支，不同岗位怎样交接 | Mermaid 流程图或 draw.io 泳道图 |
| 各组件按什么顺序交换消息 | PlantUML 时序图 |
| 哪些事件推动对象切换状态 | Mermaid 状态图 |
| 实体之间怎样关联 | Mermaid 或 draw.io 实体关系图 |
| 读者怎样逐步浏览和点开细节 | 用 Archify 为支持的图型生成交互 HTML |

静态图默认交付可编辑图源和 PNG。各引擎支持的格式有所不同。回执记录实际导出的文件。交付前需检查成图的标签可读性与布局，并用引用的源码复核推断出的关系。[Skill 指南](skills/project-docs-diagram/SKILL.md) · [绘图规范](docs/DIAGRAM_STANDARD.md) · [出图检查清单](skills/project-docs-diagram/references/diagram-checklist.md)

## 与 Project Docs 一起使用

Project Docs 套件和官方安装器共用同一份用户级 Diagram。迁移 Project Docs 套件的旧副本时，在该项目目录内用绝对路径运行本仓库的安装器。安装器会备份能确认来源的旧副本，并报告无法识别或无法安全替换的副本。受管安装仅有文件缺失时，可以重跑安装命令修复。[Project Docs 套件](https://github.com/ainiaa/skills-project-docs)

## 开发

从仓库根目录运行以下命令。新增随 Skill 分发的文件时更新 `diagram-runtime.txt`。安装快照检查也会验证示例回执是否匹配已提交的图源和 PNG。

```bash
python3 scripts/build_skill.py
python3 scripts/build_skill.py --check
python3 -m unittest discover -s scripts
```

本地测试默认跳过桌面版 draw.io。发布校验覆盖套件所用的绘图接口，包括 draw.io 页面和图元读取，以及渲染回执校验。[安装器兼容检查](scripts/install_diagram_skill.py)

[最新发布](https://github.com/ainiaa/skills-project-docs-diagram/releases/latest) · [变更日志](CHANGELOG.md) · [Apache 2.0 许可证](LICENSE)

作者 Jeff.Liu
