#!/usr/bin/env python3
"""Build or check the self-contained Skills CLI distribution."""

import argparse
import shutil
import tempfile
from pathlib import Path

from publication_files import _exchange_directories


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/project-docs-diagram"
BUNDLE = SKILL / ".bundle"


def bundle_bytes(path, source):
    contents = source.read_bytes()
    if path.suffix == ".md":
        contents = contents.replace(b"](../SKILL.md", b"](../GUIDE.md")
    if path.name == "GUIDE.md":
        contents = contents.replace(b"](.bundle/references/", b"](../../references/")
        contents = contents.replace(b"](.bundle/docs/", b"](../../docs/")
    return contents


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sources = {}
    for entry in (ROOT / "diagram-runtime.txt").read_text(encoding="utf-8").splitlines():
        path = Path(entry)
        if not path.parts or path.is_absolute() or ".." in path.parts or ".bundle" in path.parts:
            parser.error(f"invalid runtime path: {path}")
        source = ROOT / path
        if not source.is_file() or not source.resolve().is_relative_to(ROOT):
            parser.error(f"missing or out-of-tree runtime file: {path}")
        target = path.with_name("GUIDE.md") if source == SKILL / "SKILL.md" else path
        if target in sources:
            parser.error(f"duplicate runtime path: {target}")
        sources[target] = source

    if BUNDLE.is_symlink() or BUNDLE.exists() and not BUNDLE.is_dir():
        parser.error(f"bundle must be an ordinary directory: {BUNDLE}")
    if args.check:
        installed = {path.relative_to(BUNDLE) for path in BUNDLE.rglob("*")
                     if (path.is_file() or path.is_symlink()) and "__pycache__" not in path.parts}
        differences = sorted(installed ^ sources.keys())
        differences += [path for path in sorted(installed & sources.keys())
                        if (BUNDLE / path).is_symlink() or (BUNDLE / path).read_bytes() != bundle_bytes(path, sources[path])]
        for path in differences:
            print(f"missing, changed or extra bundle file: {path}")
        return int(bool(differences))

    with tempfile.TemporaryDirectory(prefix=".build-skill-", dir=SKILL) as temporary:
        stage = Path(temporary) / "bundle"
        for target, source in sources.items():
            path = stage / target
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, path)
            if target.suffix == ".md":
                path.write_bytes(bundle_bytes(target, source))
        if BUNDLE.exists():
            _exchange_directories(stage, BUNDLE)
        else:
            stage.rename(BUNDLE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
