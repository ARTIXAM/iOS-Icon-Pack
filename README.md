# ARTIXAM iOS Icon Pack for Android

A personal Android icon pack assembled from original PNG assets in the selected iOS release.

## Preserve the original artwork
The extractor copies selected PNG files byte-for-byte. It does not crop, mask, resize, redraw, or apply additional rounded corners.

## Launchers
The project includes Nova and ADW-style icon-pack metadata. Lawnchair compatibility must be checked against the installed Lawnchair version after installation.

## Build
1. In Termux, run `bash scripts/export_device_components.sh device-components.txt`.
2. Commit `device-components.txt` to this repository.
3. If a source filename does not exactly match an app package suffix, add an explicit alias to `icon-aliases.txt` using `package.name=ExactIconFilenameStem`.
4. Run **Build ARTIXAM iOS Icon Pack** in GitHub Actions.

The workflow downloads the verified `Icons.zip` release asset and uploads an APK plus a matching report. Unmatched apps are reported rather than assigned guessed icons.

## Source
https://github.com/Anemonastrum/ios-assets/releases/tag/iPhone19-7-iOS-27.3.1-24C101-52278913571-1
