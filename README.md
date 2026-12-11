# Project Docs Diagram

**Create editable technical diagrams from a codebase, a system description, or an existing diagram.**

[中文](README.zh-CN.md) · [Quick start](#quick-start) · [Diagram types](#choose-a-diagram)

Project Docs Diagram is a standalone Skill for Codex and Claude Code. It produces architecture, workflow, sequence, state, and data diagrams with Mermaid, PlantUML, draw.io, or Archify. It delivers an editable source file, the rendered export, and a receipt that binds the two. For diagrams based on code, it cites the source behind diagram elements and relationships.

## Start with an example

This warehouse receiving flow uses curved connections and keeps the branch labels editable in draw.io. The preview uses the original Chinese labels.

[![Warehouse receiving flow rendered from draw.io](skills/project-docs-diagram/references/examples/apple-inbound-curved.png)](skills/project-docs-diagram/references/native-diagrams.md#苹果入库全曲线示例)

[Editable draw.io file](skills/project-docs-diagram/references/examples/apple-inbound-curved.drawio) · [Render receipt](skills/project-docs-diagram/references/examples/apple-inbound-curved.render.json)

## Quick start

### Install with npx

With Node.js 22.20 or newer and npm, install the Diagram Skill from the repository.

```bash
npx skills add ainiaa/skills-project-docs-diagram -g -a codex
```

Use `-a claude-code` for Claude Code. Omit `-g` to install in the current project. This command copies the Skill from the repository's default branch. Keep using the same installer for updates. For a legacy copy from Project Docs, use the official installer below.

### Install the latest stable release

The official installer needs Git, Python 3.11 or newer, and HTTPS access to GitHub's API and repository.

```bash
git clone https://github.com/ainiaa/skills-project-docs-diagram.git
cd skills-project-docs-diagram
python3 scripts/install_diagram_skill.py --host codex
python3 scripts/install_diagram_skill.py --host codex --check
```

Use `--host claude-code` in both commands for Claude Code. Repeat the install command to update. It reuses a current installation and validates a new package before replacing the old one. `--check` verifies the installed Skill's required files and drawing interfaces.

### Render a diagram

Rendering requires Python 3.11 or newer and the selected official renderer. The renderer installer is at `scripts/install_renderers.py` in a checkout or `.bundle/scripts/install_renderers.py` inside the installed Skill. Run it with `--engine drawio` to install draw.io or with `--doctor --engine drawio` to check it. For Chinese labels, make a Chinese font such as Noto Sans CJK available to the renderer. [Renderer capabilities](docs/RENDERER_CAPABILITY_AUDIT.md)

In Codex, open the repository you want to diagram and try this request.

```text
Use $project-docs-diagram to map the main service and its dependencies.
Deliver an editable draw.io file and a PNG. Cite the source for each
relationship and flag anything you had to infer.
```

In Claude Code, use `/project-docs-diagram` with the same request.

## Choose a diagram

| Question | Typical diagram |
| --- | --- |
| What are the system boundaries and main dependencies? | draw.io architecture overview or C4 diagram |
| How does work branch or move between roles? | Mermaid flowchart or draw.io swimlane diagram |
| In what order do components exchange messages? | PlantUML sequence diagram |
| What events move an object between states? | Mermaid state diagram |
| How are entities related? | Mermaid or draw.io entity-relationship diagram |
| Can readers explore the diagram step by step? | Interactive Archify HTML for supported diagram types |

Static diagrams default to editable source and PNG. Supported formats vary by renderer. The receipt records the rendered files. Review the export for label readability and layout, and check inferred relationships against the cited code. [Skill guide](skills/project-docs-diagram/SKILL.md) · [Diagram standard](docs/DIAGRAM_STANDARD.md) · [Visual review checklist](skills/project-docs-diagram/references/diagram-checklist.md)

## Use with Project Docs

The Project Docs suite and the official installer share the same user-level Diagram installation. To migrate a legacy Project Docs copy, run this repository's installer by absolute path from that project. The installer backs up recognized legacy copies and reports copies it cannot identify or safely replace. It can repair a managed installation that is only missing files. [Project Docs](https://github.com/ainiaa/skills-project-docs)

## Development

Run the following from the repository root. Update `diagram-runtime.txt` when adding files to the distribution. The bundle check also verifies that the example receipt matches the committed source and PNG.

```bash
python3 scripts/build_skill.py
python3 scripts/build_skill.py --check
python3 -m unittest discover -s scripts
```

Local tests skip desktop draw.io by default. Release checks cover the drawing interfaces used by the suite, including draw.io page and cell readers and render receipt validation. [Installer compatibility checks](scripts/install_diagram_skill.py)

[Latest release](https://github.com/ainiaa/skills-project-docs-diagram/releases/latest) · [Changelog](CHANGELOG.md) · [Apache 2.0 license](LICENSE)

Author — Jeff.Liu
