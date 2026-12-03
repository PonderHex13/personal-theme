#!/usr/bin/env python3
"""Render every file in templates/ with the colours from palette.toml into build/.

Templates use $name placeholders (e.g. $accent -> #ff8c1a).
Each colour also gets $name_rgb (e.g. 255,140,26) and $name_hex (ff8c1a).
"""
import shutil
import tomllib
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent
palette = tomllib.loads((ROOT / "palette.toml").read_text())

vars = {"name": palette["name"], "slug": palette["name"].lower()}
for key, hexval in palette["colors"].items():
    h = hexval.lstrip("#")
    vars[key] = "#" + h
    vars[f"{key}_hex"] = h
    vars[f"{key}_rgb"] = ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))

src, out = ROOT / "templates", ROOT / "build"
shutil.rmtree(out, ignore_errors=True)
for tpl in src.rglob("*"):
    if tpl.is_dir():
        continue
    rel = Path(Template(str(tpl.relative_to(src))).substitute(vars))
    dest = out / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(Template(tpl.read_text()).substitute(vars))
    print("built", dest.relative_to(ROOT))
