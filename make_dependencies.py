#!/usr/bin/env python3
"""Write the extra dependencies of a project whose make.ml loads HOL Light
library files before the files of src/, which then rely on them without
loading them.

    python3 make_dependencies.py /path/to/project > dependencies.json

Each file of src/ gets the library files make.ml loads before it; a file of
src/ that make.ml does not load gets all of them. The result is the input of
hol-doc's `extra_dependencies` (hol-language-server's --extra-dependencies):
{file: [files loaded before it]}, workspace-relative, `$/` = HOL Light."""

import json
import os
import re
import subprocess
import sys

NEEDS = re.compile(r'^\s*(?:needs|loads|loadt)\s+"([^"]+)"', re.M)


def main() -> None:
    project = sys.argv[1]
    with open(os.path.join(project, "make.ml")) as f:
        # Comments may mention `needs "..."`; drop them first (not nested).
        text = re.sub(r"\(\*.*?\*\)", "", f.read(), flags=re.S)
    library: list[str] = []
    before: dict[str, list[str]] = {}
    for name in NEEDS.findall(text):
        if os.path.exists(os.path.join(project, name)):
            before.setdefault(name, list(library))
        else:
            library.append("$/" + name)
    tracked = subprocess.run(["git", "-C", project, "ls-files", "src"],
                             capture_output=True, text=True, check=True).stdout.split()
    result = {name: before.get(name, library)
              for name in sorted(tracked) if name.endswith((".ml", ".hl"))}
    json.dump({k: v for k, v in result.items() if v}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
