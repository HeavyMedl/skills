"""Fail when one module imports another's private files."""

import pathlib
import re
import sys

bad = []
for file in pathlib.Path("src/shop").rglob("*.py"):
    module = file.parts[2]
    for other, rest in re.findall(r"from shop\.(\w+)(\S*) import", file.read_text()):
        if other != module and rest != ".api":
            bad.append(f"{file}: import {other} through shop.{other}.api")
        if module == "catalog" and other == "orders":
            bad.append(f"{file}: catalog may not use orders")
print("\n".join(bad))
sys.exit(bool(bad))
