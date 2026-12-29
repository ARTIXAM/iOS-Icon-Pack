#!/usr/bin/env python3
"""Import only the approved iOS 18 icons and fallback mask from the MIT-licensed upstream pack."""
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

upstream = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream-ios-icon-pack")
source_appfilter = upstream / "app/src/main/assets/appfilter.xml"
source_icons = upstream / "app/src/main/res/drawable-xxxhdpi"
source_masks = upstream / "app/src/main/res/drawable-nodpi"
out = Path("app/src/main/res/drawable-nodpi")
out.mkdir(parents=True, exist_ok=True)

# Explicit Google/system equivalents only. No guessed mappings for third-party apps.
approved = {
    "ios18_gmail",
    "ios18_camera",
    "ios18_phone",
    "ios18_photos",
}
root = ET.parse(source_appfilter).getroot()
declared = {node.attrib["drawable"] for node in root.iter("item") if "drawable" in node.attrib}
if not approved.issubset(declared):
    raise SystemExit(f"Upstream appfilter does not declare: {sorted(approved - declared)}")

for name in sorted(approved):
    src = source_icons / f"{name}.webp"
    if not src.is_file():
        raise SystemExit(f"Missing upstream icon asset: {src}")
    shutil.copyfile(src, out / src.name)

# Pixel Launcher Enhanced reads these names from appfilter.xml and applies them
# only when its 'mask unsupported icons' option is enabled.
for name in ("iconmask_squircle", "iconback_tile"):
    src = source_masks / f"{name}.webp"
    if not src.is_file():
        raise SystemExit(f"Missing upstream mask asset: {src}")
    shutil.copyfile(src, out / src.name)

print("Imported 4 approved iOS icons plus the original squircle mask and tile.")
