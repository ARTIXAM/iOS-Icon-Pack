#!/usr/bin/env python3
import json
import xml.etree.ElementTree as ET
from pathlib import Path

res = Path("app/src/main/res")
components_file = Path("device-components.txt")
aliases_file = Path("icon-aliases.txt")
out_dir = res / "drawable-nodpi"

aliases = {}
for line in aliases_file.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        pkg, drawable = line.split("=", 1)
        aliases[pkg.strip()] = drawable.strip()

components = []
for line in components_file.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if "/" not in line:
        continue
    pkg, cls = line.split("/", 1)
    cls = pkg + cls if cls.startswith(".") else cls
    if pkg and cls:
        components.append((pkg, cls))

app = ET.Element("resources")
ET.SubElement(app, "iconback", {"img1": "iconback_tile"})
ET.SubElement(app, "iconmask", {"img1": "iconmask_squircle"})
ET.SubElement(app, "scale", {"factor": "0.75"})

draw = ET.Element("resources")
category = ET.SubElement(draw, "category", {"title": "iOS 18"})
seen = set()
report = []
for pkg, cls in components:
    drawable = aliases.get(pkg)
    if drawable:
        if not (out_dir / f"{drawable}.webp").is_file():
            raise SystemExit(f"Missing drawable for {pkg}: {drawable}")
        key = (pkg, cls, drawable)
        if key not in seen:
            ET.SubElement(app, "item", {
                "component": f"ComponentInfo{{{pkg}/{cls}}}",
                "drawable": drawable
            })
            seen.add(key)
        if drawable not in {node.attrib.get("drawable") for node in category}:
            ET.SubElement(category, "item", {"drawable": drawable})
        report.append({"package": pkg, "component": cls, "status": "ios-icon", "drawable": drawable})
    else:
        report.append({"package": pkg, "component": cls, "status": "original-icon-mask-fallback"})

# Validate the exact features that Pixel Launcher Enhanced's IconPack parser reads.
assert len(seen) == 4, f"Expected 4 unique mapped components, got {len(seen)}"
assert (out_dir / "iconmask_squircle.webp").is_file()
assert (out_dir / "iconback_tile.webp").is_file()

ET.indent(app)
ET.indent(draw)
(res / "xml").mkdir(parents=True, exist_ok=True)
ET.ElementTree(app).write(res / "xml/appfilter.xml", encoding="utf-8", xml_declaration=True)
ET.ElementTree(draw).write(res / "xml/drawable.xml", encoding="utf-8", xml_declaration=True)
Path("icon-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Generated {len(seen)} exact iOS mappings; {len(components) - len(seen)} entries retain their original icon and use PLE mask fallback.")
