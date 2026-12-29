#!/usr/bin/env python3
import json, re, shutil, sys, unicodedata, zipfile
from pathlib import Path

archive = Path(sys.argv[1] if len(sys.argv) > 1 else "ios-icons.zip")
components_file = Path("device-components.txt")
aliases_file = Path("icon-aliases.txt")
out = Path("app/src/main/res/drawable-nodpi")
out.mkdir(parents=True, exist_ok=True)

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "", s.lower())

def safe(s):
    return re.sub(r"[^a-z0-9_]", "_", s.lower()).strip("_")[:65]

if not components_file.exists():
    raise SystemExit("device-components.txt is missing; export launcher components from your phone.")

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
        "\n".join(f"{i.file_size}\t{i.filename}" for i in pngs),
        encoding="utf-8"
    )
    by_stem = {}
    for item in pngs:
        by_stem.setdefault(norm(Path(item.filename).stem), []).append(item)

    for pkg in packages:
        hits, matched_key = [], None
        alias = aliases.get(pkg, "")
        if alias.startswith("@path:"):
            fragment = alias[len("@path:"):].lower()
            hits = [item for item in pngs if fragment in item.filename.lower()]
            matched_key = alias
        else:
            candidates = []
            if alias:
                candidates.append(norm(alias))
            candidates.extend([norm(pkg), norm(pkg.rsplit(".", 1)[-1])])
            candidates = list(dict.fromkeys(k for k in candidates if k))
            for key in candidates:
                exact = by_stem.get(key, [])
                prefix = [item for stem, items in by_stem.items() if stem.startswith(key) for item in items]
                hits = exact or prefix
                if hits:
                    matched_key = key
                    break

        if not hits:
            report.append({"package": pkg, "status": "not-found", "search_key": matched_key})
            continue

        def rank(item):
            name = item.filename.lower()
            score = min(item.file_size, 100_000_000)
            if "uiappearanceany" in name:
                score += 100_000_000
            if "light" in name:
                score += 40_000_000
            if any(x in name for x in ("uiappearancedark", "tintable", "thumbnail", "small")):
                score -= 80_000_000
            return score

        hits.sort(key=rank, reverse=True)
        chosen = hits[0]
        drawable = safe(pkg.replace(".", "_"))
        with z.open(chosen) as src, (out / (drawable + ".png")).open("wb") as dst:
            shutil.copyfileobj(src, dst)
        mapping[pkg] = drawable
        report.append({
            "package": pkg,
            "status": "matched",
            "search_key": matched_key,
            "source": chosen.filename,
            "size": chosen.file_size,
            "other_matches": len(hits) - 1
        })

with open("package_to_drawable.txt", "w", encoding="utf-8") as f:
    for pkg, drawable in mapping.items():
        f.write(pkg + "=" + drawable + "\n")
Path("icon-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Matched {len(mapping)} of {len(packages)} apps; original PNG files copied byte-for-byte.")
