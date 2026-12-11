#!/usr/bin/env python3
"""Build or check the self-contained Skills CLI distribution."""

import argparse
import hashlib
import shutil
import tempfile
from pathlib import Path

from diagram_runtime_manifest import checkout_path, read_runtime_manifest
from publication_files import _exchange_directories


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/project-docs-diagram"
BUNDLE = SKILL / ".bundle"
CURVED_EXAMPLE = SKILL.relative_to(ROOT) / "references/examples/apple-inbound-curved"


def verify_curved_example(sources):
    source, image, receipt = (CURVED_EXAMPLE.with_suffix(suffix) for suffix in (".drawio", ".png", ".render.json"))
    paths = (source, image, receipt)
    if not any(path in sources for path in paths):
        return
    if not all(path in sources for path in paths):
        raise ValueError("the Apple draw.io example requires its source, image and receipt")
    from diagram_render_receipt import validate_render_binding

    def ref(path):
        return {"path": path.as_posix(), "sha256": hashlib.sha256(sources[path].read_bytes()).hexdigest()}
    validate_render_binding(sources[receipt].read_bytes(), {"renderReceipt": {"path": receipt.as_posix()},
                            "source": ref(source), "exports": [ref(image)]}, drawio_source=sources[source].read_bytes())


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
    try:
        manifest = (ROOT / "diagram-runtime.txt").read_text(encoding="utf-8")
        for path in read_runtime_manifest(manifest):
            source = checkout_path(ROOT, path)
            if not source.is_file():
                raise ValueError(f"missing runtime file: {path}")
            target = path.with_name("GUIDE.md") if source == SKILL / "SKILL.md" else path
            if target in sources:
                raise ValueError(f"duplicate bundle path: {target}")
            sources[target] = source
        verify_curved_example(sources)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if BUNDLE.is_symlink() or BUNDLE.exists() and not BUNDLE.is_dir():
        parser.error(f"bundle must be an ordinary directory: {BUNDLE}")
    if args.check:
        installed = {path.relative_to(BUNDLE) for path in BUNDLE.rglob("*")
                     if (path.is_file() or path.is_symlink()) and "__pycache__" not in path.parts}
        differences = sorted(installed ^ sources.keys())
        differences += [path for path in sorted(installed & sources.keys())
                        if (BUNDLE / path).is_symlink() or (BUNDLE / path).read_bytes() != bundle_bytes(path, sources[path])
                        or ((BUNDLE / path).stat().st_mode ^ sources[path].stat().st_mode) & 0o111]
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
