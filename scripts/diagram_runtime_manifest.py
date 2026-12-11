"""Validate paths in the Project Docs Diagram distribution manifest."""

from pathlib import Path, PurePosixPath


SKILL = PurePosixPath("skills/project-docs-diagram")
RUNTIME_ROOTS = {"scripts", "docs", "references"}


def runtime_path(value, *, directory=False):
    path = PurePosixPath(value)
    if (not path.parts or path.is_absolute() or ".." in path.parts or path.as_posix() != value
            or any(char in value for char in "\\:\x00") or ".bundle" in path.parts):
        raise ValueError(f"invalid diagram runtime path: {value}")
    if directory:
        allowed = path.parts[0] in RUNTIME_ROOTS or path == SKILL or path in SKILL.parents or SKILL in path.parents
    else:
        allowed = (value == "LICENSE" or len(path.parts) > 1 and path.parts[0] in RUNTIME_ROOTS
                   or SKILL in path.parents)
    if not allowed:
        raise ValueError(f"invalid diagram runtime path: {value}")
    return Path(*path.parts)


def read_runtime_manifest(text):
    paths = set()
    for entry in text.splitlines():
        path = runtime_path(entry)
        if path in paths:
            raise ValueError(f"duplicate diagram runtime path: {entry}")
        paths.add(path)
    if not paths:
        raise ValueError("diagram runtime manifest has no files")
    return sorted(paths)


def checkout_path(root, relative):
    path = root
    for part in relative.parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"refusing to use a linked diagram runtime path: {relative}")
    return path
