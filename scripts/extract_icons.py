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
            aliases[pkg.strip()] = norm(alias.strip())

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
        candidates = []
        if pkg in aliases:
            candidates.append(aliases[pkg])
        candidates.extend([norm(pkg), norm(pkg.rsplit(".", 1)[-1])])
        candidates = list(dict.fromkeys(k for k in candidates if k))
        hits = []
        matched_key = None
        for key in candidates:
            if by_stem.get(key):
                hits = by_stem[key]
                matched_key = key
                break
        if not hits:
            report.append({"package": pkg, "status": "not-found", "search_keys": candidates})
            continue

        def rank(item):
            name = item.filename.lower()
            score = min(item.file_size, 100_000_000)
            if "light" in name:
                score += 50_000_000
            if any(x in name for x in ("dark", "alternate", "thumbnail", "small")):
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
            "other_exact_matches": len(hits) - 1
        })

with open("package_to_drawable.txt", "w", encoding="utf-8") as f:
    for pkg, drawable in mapping.items():
        f.write(pkg + "=" + drawable + "\n")
Path("icon-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Matched {len(mapping)} of {len(packages)} apps; originals copied unchanged.")
