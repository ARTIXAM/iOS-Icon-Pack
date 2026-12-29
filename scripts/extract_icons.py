#!/usr/bin/env python3
import json, re, shutil, sys, zipfile
from pathlib import Path

archive = Path(sys.argv[1] if len(sys.argv) > 1 else "ios-icons.zip")
components_file = Path("device-components.txt")
aliases_file = Path("icon-aliases.txt")
out = Path("app/src/main/res/drawable-nodpi")
out.mkdir(parents=True, exist_ok=True)

def safe(s):
    return re.sub(r"[^a-z0-9_]", "_", s.lower()).strip("_")[:65]

if not components_file.exists():
    raise SystemExit("device-components.txt is missing.")

packages = []
for line in components_file.read_text(encoding="utf-8").splitlines():
    if "/" in line:
        pkg = line.strip().split("/", 1)[0]
        if pkg and pkg not in packages:
            packages.append(pkg)

aliases = {}
if aliases_file.exists():
    for line in aliases_file.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            pkg, alias = line.split("=", 1)
            aliases[pkg.strip()] = alias.strip()

report, mapping = [], {}
with zipfile.ZipFile(archive) as z:
    pngs = [i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(".png")]
    Path("icon-source-inventory.txt").write_text(
        "\\n".join(f"{i.file_size}\\t{i.filename}" for i in pngs),
        encoding="utf-8"
    )
    for pkg in packages:
        alias = aliases.get(pkg, "")
        hits = []
        if alias.startswith("@path:"):
            fragment = alias[len("@path:"):].lower()
            hits = [item for item in pngs if fragment in item.filename.lower()]
            # Only app-icon assets are eligible; never match generic words from package IDs.
            app_icons = [
                item for item in hits
                if "appicon1024x1024_uiappearanceany" in item.filename.lower()
                or Path(item.filename).name.lower() == "appicon60x60@2x.png"
            ]
            hits = app_icons
        elif alias:
            key = alias.lower()
            hits = [item for item in pngs if Path(item.filename).stem.lower().split("_")[0] == key]

        if not hits:
            report.append({"package": pkg, "status": "not-found", "search_key": alias or None})
            continue

        # Prefer the largest full-resolution Any-appearance original.
        hits.sort(key=lambda item: item.file_size, reverse=True)
        chosen = hits[0]
        drawable = safe(pkg.replace(".", "_"))
        with z.open(chosen) as src, (out / (drawable + ".png")).open("wb") as dst:
            shutil.copyfileobj(src, dst)
        mapping[pkg] = drawable
        report.append({
            "package": pkg,
            "status": "matched",
            "search_key": alias,
            "source": chosen.filename,
            "size": chosen.file_size,
            "other_matches": len(hits) - 1
        })

with open("package_to_drawable.txt", "w", encoding="utf-8") as f:
    for pkg, drawable in mapping.items():
        f.write(pkg + "=" + drawable + "\\n")
Path("icon-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Matched {len(mapping)} of {len(packages)} apps; only explicit app-icon aliases used; source PNG bytes preserved exactly.")
