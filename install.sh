#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
STATE_DIR="$STATE_HOME/nitro-audio"
DRY_RUN=0
PRESET_SET="standard"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --experimental) PRESET_SET="experimental" ;;
    *)
      echo "Usage: bash install.sh [--dry-run] [--experimental]" >&2
      exit 2
      ;;
  esac
  shift
done

if [[ "$PRESET_SET" == "experimental" ]]; then
  PRESET_DIR="$ROOT/presets/experimental/output"
else
  PRESET_DIR="$ROOT/presets/output"
fi

if [[ ! -d "$PRESET_DIR" ]] || ! compgen -G "$PRESET_DIR/*.json" >/dev/null; then
  echo "No preset JSON files found in $PRESET_DIR" >&2
  exit 1
fi

flatpak_installed=0
if command -v flatpak >/dev/null 2>&1 && flatpak info com.github.wwmm.easyeffects >/dev/null 2>&1; then
  flatpak_installed=1
fi

if command -v easyeffects >/dev/null 2>&1; then
  # Prefer native EasyEffects when both native and Flatpak copies are installed.
  if [[ -d "$HOME/.config/easyeffects/output" && ! -d "${XDG_DATA_HOME:-$HOME/.local/share}/easyeffects/output" ]]; then
    # Older native installs may still use the config directory.
    TARGET="$HOME/.config/easyeffects/output"
  else
    TARGET="${XDG_DATA_HOME:-$HOME/.local/share}/easyeffects/output"
  fi
elif (( flatpak_installed )); then
  flatpak_config="$HOME/.var/app/com.github.wwmm.easyeffects/config/easyeffects/output"
  flatpak_data="$HOME/.var/app/com.github.wwmm.easyeffects/data/easyeffects/output"
  if [[ -d "$flatpak_config" ]]; then
    TARGET="$flatpak_config"
  elif [[ -d "$flatpak_data" ]]; then
    TARGET="$flatpak_data"
  else
    # Flatpak EasyEffects 8.1.x was observed using the config path.
    TARGET="$flatpak_config"
  fi
else
  echo "EasyEffects was not detected (native binary or Flatpak). Install it first." >&2
  exit 1
fi

if (( DRY_RUN )); then
  echo "Dry run: presets would be copied to $TARGET"
  find "$PRESET_DIR" -maxdepth 1 -type f -name '*.json' -printf '  %f\n' | sort
  exit 0
fi

mkdir -p "$TARGET" "$STATE_DIR"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$STATE_DIR/backups/$STAMP"
MANIFEST="$STATE_DIR/install-$STAMP.tsv"
mkdir -p "$BACKUP_DIR"
printf 'TARGET\t%s\nBACKUP\t%s\n' "$TARGET" "$BACKUP_DIR" > "$MANIFEST"

while IFS= read -r -d '' src; do
  name="$(basename "$src")"
  dest="$TARGET/$name"
  if [[ -e "$dest" ]]; then
    cp -a -- "$dest" "$BACKUP_DIR/$name"
    printf 'SAVED\t%s\n' "$name" >> "$MANIFEST"
  else
    printf 'NEW\t%s\n' "$name" >> "$MANIFEST"
  fi
  install -m 0644 -- "$src" "$dest"
  echo "Installed: $dest"
done < <(find "$PRESET_DIR" -maxdepth 1 -type f -name '*.json' -print0 | sort -z)

printf '%s\n' "$MANIFEST" > "$STATE_DIR/latest-install"

echo
echo "Installed $PRESET_SET preset files to: $TARGET"
echo "Previous files (if any) backed up to: $BACKUP_DIR"
echo "No preset was activated and no audio/routing configuration was changed."
echo "Rollback the latest install with: bash '$ROOT/uninstall.sh'"
