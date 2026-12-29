import xml.etree.ElementTree as ET
from pathlib import Path

res = Path("app/src/main/res")
mapping = {}
map_file = Path("package_to_drawable.txt")
if map_file.exists():
    for line in map_file.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            pkg, drawable = line.strip().split("=", 1)
            mapping[pkg] = drawable

app = ET.Element("resources")
draw = ET.Element("resources")
count = 0
for line in Path("device-components.txt").read_text(encoding="utf-8").splitlines():
    if "/" not in line: continue
    pkg, cls = line.strip().split("/", 1)
    cls = pkg + cls if cls.startswith(".") else cls
    drawable = mapping.get(pkg)
    if drawable and (res / "drawable-nodpi" / f"{drawable}.png").is_file():
        ET.SubElement(app, "item", {"component": f"ComponentInfo{{{pkg}/{cls}}}", "drawable": drawable})
        ET.SubElement(draw, "item", {"drawable": drawable})
        count += 1

ET.indent(app); ET.indent(draw)
(res / "xml").mkdir(parents=True, exist_ok=True)
ET.ElementTree(app).write(res / "xml/appfilter.xml", encoding="utf-8", xml_declaration=True)
ET.ElementTree(draw).write(res / "xml/drawable.xml", encoding="utf-8", xml_declaration=True)
print(f"Mapped launcher components: {count}")
