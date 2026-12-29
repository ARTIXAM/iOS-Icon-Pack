#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
OUT="${1:-device-components.txt}"
: > "$OUT"
while IFS= read -r pkg; do
  [ -n "$pkg" ] || continue
  component="$(cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$pkg" 2>/dev/null | grep -E '^[A-Za-z0-9_.$]+/[A-Za-z0-9_.$]+' | tail -n 1 || true)"
  if [ -n "$component" ]; then printf '%s\n' "$component" >> "$OUT"; fi
done < <(pm list packages -3 | sed 's/^package://')
sort -u "$OUT" -o "$OUT"
echo "Saved $(wc -l < "$OUT" | tr -d ' ') launcher components to $OUT"
