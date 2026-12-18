#!/usr/bin/env bash
set -euo pipefail

# Copies only the seven 48 kHz GPEQ files from the user's local Windows install.
# It intentionally does not extract DLLs, drivers, license files, or databases.

WIN_ROOT="${1:-}"
if [[ -z "$WIN_ROOT" ]]; then
  read -r -p "Windows mount root (e.g. /run/media/$USER/Windows): " WIN_ROOT
fi
WIN_ROOT="${WIN_ROOT%/}"
if [[ ! -d "$WIN_ROOT/Windows/System32" ]]; then
  echo "Not a Windows mount root: $WIN_ROOT" >&2
  exit 1
fi

OUT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)/build/oem-assets"
mkdir -p "$OUT"

files=(
  dts_gpeq_mode1_48k_10251888.bin
  dts_gpeq_mode2_48k_10251888.bin
  dts_gpeq_mode3_48k_10251888.bin
  dts_gpeq_mode4_48k_10251888.bin
  dts_gpeq_mode5_48k_10251888.bin
  dts_gpeq_mode6_48k_10251888.bin
  dts_gpeq_mode7_48k_10251888.bin
)

search_roots=(
  "$WIN_ROOT/Windows/System32/DTS/PC/APO4x"
  "$WIN_ROOT/Windows/System32/DriverStore/FileRepository"
)

for name in "${files[@]}"; do
  found=""
  for root in "${search_roots[@]}"; do
    [[ -d "$root" ]] || continue
    found="$(find "$root" -type f -name "$name" -print -quit 2>/dev/null || true)"
    [[ -n "$found" ]] && break
  done
  if [[ -z "$found" ]]; then
    echo "Missing: $name" >&2
    echo "Make sure the Windows volume is unlocked and the Acer DTS package is installed." >&2
    exit 2
  fi
  install -m 0644 "$found" "$OUT/$name"
  echo "Extracted $name"
done

(
  cd "$OUT"
  sha256sum "${files[@]}" > SHA256SUMS
)
echo
echo "OEM GPEQ files copied to: $OUT"
echo "These local assets are ignored by Git. Do not publish the binaries."
